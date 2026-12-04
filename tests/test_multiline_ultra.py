import io
import json
import subprocess
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import multiline_ultra as mu

BASE = "g1.30gb"
GMAIL = "g1.workspace_addon"
ULTRA = "g1.ai.pro"


def phase(micros, period="P1M"):
    return {"micros": str(micros), "period": period, "cycles": 1, "formatted": str(micros)}


def offer(product, offer_id, token, phases):
    return {"product": product, "id": offer_id, "token": token, "phases": phases}


def purchase(products, token, when=100):
    return {
        "products": list(products),
        "purchaseToken": token,
        "purchaseTime": when,
        "purchaseState": 1,
    }


def state_for(stage, products, token):
    state = mu.StateStore.empty()
    state.update({
        "last_stage": stage,
        "products": list(products),
        "latest_token": token,
        "offer_tokens": {BASE: "base-offer", GMAIL: "gmail-offer", ULTRA: "ultra-offer"},
    })
    return state


def build_message(stage, offers, state):
    try:
        return mu.build_launch_message(stage, offers, state)
    except (TypeError, mu.OfferSelectionError) as exc:
        raise AssertionError("build_launch_message rejected the fixed Plan A input: %s" % exc) from exc


class FakeBridge:
    def __init__(self, offers):
        self.offers = list(offers)
        self.stages = []
        self.queries = []

    def query(self, products):
        self.queries.append(list(products))
        return list(self.offers)

    def launch(self, message):
        self.stages.append(message["stage"])
        return {"code": 0, "message": ""}

    def verify(self):
        if not self.stages:
            return []
        shapes = {
            mu.STAGE_INITIAL: ([BASE, GMAIL], "p0"),
            mu.STAGE_ADD_ULTRA: ([BASE, ULTRA], "p1"),
            mu.STAGE_STRIP_BASE: ([ULTRA], "p2"),
        }
        products, token = shapes[self.stages[-1]]
        return [purchase(products, token, 100 + len(self.stages))]


class VerifyOnceFailsBridge(FakeBridge):
    def __init__(self, offers):
        super().__init__(offers)
        self.failed = False

    def verify(self):
        if self.stages and self.stages[-1] == mu.STAGE_INITIAL and not self.failed:
            self.failed = True
            raise mu.StateError("verification unavailable")
        return super().verify()


class FakeDevice:
    MODULE_REMOTE = "/data/local/tmp/module_910.apk"

    def __init__(self):
        self.default_installs = 0
        self.pushes = []

    def ensure_module_apk(self):
        self.default_installs += 1

    def sh(self, *args, **kwargs):
        self.pushes.append((args, kwargs))
        return ""


class PlanATests(unittest.TestCase):
    def setUp(self):
        self.offers = [
            offer(BASE, "regular", "base-regular", [phase(13000)]),
            offer(GMAIL, "regular", "gmail-regular", [phase(29000)]),
            offer(ULTRA, "regular", "ultra-regular", [phase(3200000)]),
        ]

    def test_initial_builds_30gb_and_gmail_order(self):
        message = build_message(mu.STAGE_INITIAL, self.offers, mu.StateStore.empty())
        self.assertEqual(message["oldToken"], "")
        self.assertEqual(message["items"], [
            {"product": BASE, "offerToken": "base-regular", "keep": False},
            {"product": GMAIL, "offerToken": "gmail-regular", "keep": False},
        ])
        self.assertEqual(message["expectedProducts"], [BASE, GMAIL])

    def test_add_ultra_keeps_30gb_and_replaces_gmail(self):
        state = state_for(mu.STAGE_INITIAL, [BASE, GMAIL], "p0")
        message = build_message(mu.STAGE_ADD_ULTRA, self.offers, state)
        self.assertEqual(message["oldToken"], "p0")
        self.assertEqual(message["items"], [
            {"product": BASE, "offerToken": "base-offer", "keep": True},
            {"product": ULTRA, "offerToken": "ultra-regular", "keep": False,
             "replaceFrom": GMAIL, "replacementMode": 3},
        ])
        self.assertNotIn("replacementMode", message)

    def test_strip_base_and_auto_leave_only_ultra(self):
        state = state_for(mu.STAGE_ADD_ULTRA, [BASE, ULTRA], "p1")
        message = build_message(mu.STAGE_STRIP_BASE, self.offers, state)
        self.assertEqual(message["oldToken"], "p1")
        self.assertEqual(message["items"], [
            {"product": ULTRA, "offerToken": "", "keep": True},
        ])
        self.assertNotIn("replacementMode", message)
        self.assertEqual(message["expectedProducts"], [ULTRA])
        self.assertEqual(
            mu.auto_stages(),
            [
                mu.STAGE_INITIAL,
                mu.STAGE_RECOVER,
                mu.STAGE_ADD_ULTRA,
                mu.STAGE_RECOVER,
                mu.STAGE_STRIP_BASE,
            ],
        )
        self.assertEqual(
            mu.auto_stage_plan(),
            [
                (mu.STAGE_INITIAL, True),
                (mu.STAGE_RECOVER, False),
                (mu.STAGE_ADD_ULTRA, True),
                (mu.STAGE_RECOVER, False),
                (mu.STAGE_STRIP_BASE, False),
            ],
        )

    def test_auto_flow_recovers_between_purchase_stages(self):
        bridge = FakeBridge(self.offers)
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            controller = mu.StageController(bridge, store, confirm=lambda _message: True)
            controller.run_auto()
        self.assertEqual(
            bridge.stages,
            [mu.STAGE_INITIAL, mu.STAGE_ADD_ULTRA, mu.STAGE_STRIP_BASE],
        )
        self.assertEqual(
            bridge.queries,
            [
                [BASE, GMAIL],
                [BASE, GMAIL, ULTRA],
                [BASE, ULTRA],
                [BASE, GMAIL, ULTRA],
                [ULTRA],
            ],
        )

    def test_auto_flow_falls_back_to_recovery_after_verification_error(self):
        bridge = VerifyOnceFailsBridge(self.offers)
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            controller = mu.StageController(
                bridge, store, confirm=lambda _message: True, verify_retries=1,
            )
            controller.run_auto()
            state = store.load()
        self.assertEqual(state["last_stage"], mu.STAGE_STRIP_BASE)
        self.assertEqual(state["products"], [ULTRA])

    def test_deferred_confirmation_skips_same_process_verification(self):
        bridge = FakeBridge(self.offers)
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            controller = mu.StageController(
                bridge, store, confirm=lambda _message: True,
                verify_after_confirm=False,
            )
            result = controller.run(mu.STAGE_INITIAL)
            state = store.load()
        self.assertIsNone(result)
        self.assertEqual(bridge.stages, [mu.STAGE_INITIAL])
        self.assertEqual(state["last_stage"], "")

    def test_isolated_auto_spawns_the_requested_stage_sequence(self):
        args = SimpleNamespace(
            state="state.json",
            timeout=90,
            frida_port=27042,
            billing_module="/data/local/tmp/module_910.apk",
            billing_module_source="module_910.apk",
        )
        calls = []

        def fake_run(command, cwd, timeout):
            calls.append((command, timeout))
            return SimpleNamespace(returncode=0)

        with patch("multiline_ultra.subprocess.run", side_effect=fake_run):
            self.assertEqual(mu.run_isolated_auto(args), 0)

        stages = [call[0][call[0].index("--stage") + 1] for call in calls]
        self.assertEqual(stages, [
            mu.STAGE_INITIAL,
            mu.STAGE_RECOVER,
            mu.STAGE_ADD_ULTRA,
            mu.STAGE_RECOVER,
            mu.STAGE_STRIP_BASE,
        ])
        self.assertIn("--defer-verification", calls[0][0])
        self.assertIn("--defer-verification", calls[2][0])
        self.assertNotIn("--defer-verification", calls[4][0])
        self.assertEqual(calls[1][1], 300)

    def test_recover_initial_records_existing_purchase_without_launching(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            recovered = mu.recover_initial_state(
                store,
                self.offers,
                [purchase([BASE, GMAIL], "recovered", 321)],
            )
            self.assertEqual(recovered["last_stage"], mu.STAGE_INITIAL)
            self.assertEqual(recovered["products"], [BASE, GMAIL])
            self.assertEqual(recovered["latest_token"], "recovered")
            self.assertEqual(recovered["offer_tokens"], {
                BASE: "base-regular",
                GMAIL: "gmail-regular",
            })

    def test_recover_initial_requires_exact_existing_purchase(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            with self.assertRaises(mu.StateError):
                mu.recover_initial_state(
                    store,
                    self.offers,
                    [purchase([BASE, ULTRA], "wrong-shape", 321)],
                )

    def test_recover_advances_initial_state_when_add_ultra_purchase_exists(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            store.save(state_for(mu.STAGE_INITIAL, [BASE, GMAIL], "initial-token"))
            recovered = mu.recover_state(
                store,
                self.offers,
                [purchase([BASE, ULTRA], "add-ultra-token", 500)],
            )
            self.assertEqual(recovered["last_stage"], mu.STAGE_ADD_ULTRA)
            self.assertEqual(recovered["products"], [BASE, ULTRA])
            self.assertEqual(recovered["latest_token"], "add-ultra-token")
            self.assertEqual(recovered["offer_tokens"][ULTRA], "ultra-regular")

    def test_invalid_resume_state_stops_before_query(self):
        bridge = FakeBridge(self.offers)
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            store.save(state_for(mu.STAGE_INITIAL, [BASE, GMAIL], "p0"))
            try:
                controller = mu.StageController(bridge, store, confirm=lambda _message: True)
            except TypeError as exc:
                self.fail("StageController must use the fixed Plan A signature: %s" % exc)
            with self.assertRaises(mu.StateError):
                controller.run(mu.STAGE_STRIP_BASE)
            self.assertEqual(bridge.queries, [])
            self.assertEqual(bridge.stages, [])

    def test_purchase_must_be_new_and_exact_shape(self):
        combined = purchase([BASE, ULTRA], "p1", 200)
        ultra_only = purchase([ULTRA], "p2", 300)
        existing_initial = purchase([BASE, GMAIL], "existing", 100)
        self.assertIsNone(mu.select_stage_purchase([combined], {ULTRA}, "p0"))
        self.assertIsNone(mu.select_stage_purchase(
            [existing_initial], {BASE, GMAIL}, {"existing"},
        ))
        self.assertEqual(
            mu.select_stage_purchase([combined, ultra_only], {ULTRA}, "p1")["purchaseToken"],
            "p2",
        )
        deferred = getattr(mu, "select_deferred_strip_purchase", None)
        self.assertIsNotNone(deferred, "deferred strip-base must accept a confirmed plan change")
        self.assertEqual(deferred([combined], "p1")["purchaseToken"], "p1")
        self.assertEqual(deferred([ultra_only], "p1")["purchaseToken"], "p2")

    def test_controller_reports_verification_progress(self):
        bridge = FakeBridge(self.offers)
        output = io.StringIO()
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            with redirect_stdout(output):
                mu.StageController(bridge, store, confirm=lambda _message: True).run(mu.STAGE_INITIAL)
        self.assertIn("verify", output.getvalue())

    def test_library_read_timeout_becomes_state_error(self):
        class TimeoutDevice:
            def sh(self, *args, **kwargs):
                raise subprocess.TimeoutExpired(args, kwargs.get("timeout", 0))

        with self.assertRaises(mu.StateError) as caught:
            mu.query_library_purchases(TimeoutDevice())
        self.assertIn("timed out", str(caught.exception))

    def test_library_json_maps_products_and_purchased_state(self):
        parser = getattr(mu, "library_row_to_purchase", None)
        self.assertIsNotNone(parser, "library JSON parser must exist")
        raw = json.dumps({
            "productIds": [BASE, ULTRA],
            "purchaseToken": "db-token",
            "purchaseTime": 123456,
            "purchaseState": 0,
            "orderId": "SOP.test",
        })
        self.assertEqual(parser(raw), {
            "products": [BASE, ULTRA],
            "purchaseToken": "db-token",
            "purchaseTime": 123456,
            "purchaseState": 1,
            "orderId": "SOP.test",
        })

    def test_frida_event_arriving_before_wait_is_not_lost(self):
        bridge = mu.FridaBridge(timeout=0)
        bridge._on_message({"type": "send", "payload": {"ev": "ready"}}, None)
        try:
            payload = bridge._wait("ready")
        except mu.StateError as exc:
            self.fail("an event received before _wait must not time out: %s" % exc)
        self.assertEqual(payload["ev"], "ready")

    def test_controller_runs_three_stages_and_saves_latest_token(self):
        bridge = FakeBridge(self.offers)
        with tempfile.TemporaryDirectory() as tmp:
            store = mu.StateStore(Path(tmp) / "state.json")
            try:
                controller = mu.StageController(bridge, store, confirm=lambda _message: True)
            except TypeError as exc:
                self.fail("StageController must use the fixed Plan A signature: %s" % exc)
            controller.run_auto()
            self.assertEqual(
                bridge.stages,
                [mu.STAGE_INITIAL, mu.STAGE_ADD_ULTRA, mu.STAGE_STRIP_BASE],
            )
            state = store.load()
            self.assertEqual(state["latest_token"], "p2")
            self.assertEqual(state["products"], [ULTRA])
            self.assertEqual(len(state["history"]), 3)

    def test_billing_module_requires_local_apk_and_pushes_it(self):
        device = FakeDevice()
        with self.assertRaises(mu.StateError):
            mu.ensure_billing_module(device, device.MODULE_REMOTE, "")
        self.assertEqual(device.default_installs, 0)
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "module_910.apk"
            source.write_bytes(b"apk")
            mu.ensure_billing_module(device, device.MODULE_REMOTE, str(source))
            self.assertEqual(device.pushes, [
                (("push", str(source), device.MODULE_REMOTE), {"timeout": 120, "check": True}),
            ])
        with self.assertRaises(mu.StateError):
            mu.ensure_billing_module(device, device.MODULE_REMOTE, "missing.apk")

    def test_manual_confirm_covers_all_plan_a_stages(self):
        expected = {
            mu.STAGE_INITIAL: ("today's charge", "future renewal totals"),
            mu.STAGE_ADD_ULTRA: ("30GB remains", "Gmail Add On is replaced", "Ultra effective date", "first combined renewal date"),
            mu.STAGE_STRIP_BASE: ("30GB is removed", "only Ultra remains"),
        }
        for stage, phrases in expected.items():
            with self.subTest(stage=stage):
                message = {"stage": stage, "items": []}
                output = io.StringIO()
                with patch("builtins.input", return_value="n"):
                    with redirect_stdout(output):
                        confirmed = mu.manual_confirm(message)
                self.assertFalse(confirmed)
                for phrase in phrases:
                    self.assertIn(phrase, output.getvalue())
                self.assertNotIn("each item is a $0 trial", output.getvalue())


if __name__ == "__main__":
    unittest.main()
