#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""English Plan A launcher.

Prompts, alias questions, and results are emitted here. The batch files request
administrator rights, call this module, and wait for a key. Batch files remain
ASCII-safe so cmd.exe does not misread UTF-8 text as commands.

Usage
  python plan_a_launcher.py --stage menu
  python plan_a_launcher.py --stage envcheck
  python plan_a_launcher.py --stage inspect | auto | initial | add-ultra | strip-base | recover
  python plan_a_launcher.py --stage selftest
  python plan_a_launcher.py --stage cleanup
  python plan_a_launcher.py --stage docs
"""

import argparse
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

BASE = Path(__file__).resolve().parent
REPORT = BASE / "multiline-ultra-report"
MAIN = BASE / "multiline_ultra.py"
MENU = BASE / "plan_a_menu.py"
ENVCHECK = BASE / "plan_a_envcheck.py"
MODULE_APK = BASE / "modules" / "module_910.apk"
if not MODULE_APK.is_file():
    MODULE_APK = BASE / "modules" / "billing_module_910.apk"
GUIDE = BASE / "CUSTOMER_GUIDE.md"

ALIAS_RULE = r"[A-Za-z0-9_-]+"
DEFAULT_ALIAS = "acc1"


def console():
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def rule(char="=", width=64):
    print(char * width)


def banner(title, lines=()):
    rule()
    print("  " + title)
    if lines:
        rule("-", 64)
        for line in lines:
            print("  " + line)
    rule()


def existing_states():
    if not REPORT.is_dir():
        return []
    return sorted(path.name for path in REPORT.glob("*.json"))


def run_py(args):
    # The child writes directly to stdout; flush first so output remains ordered.
    try:
        sys.stdout.flush()
        sys.stderr.flush()
    except (AttributeError, ValueError):
        pass
    rc = subprocess.call([sys.executable] + [str(item) for item in args], cwd=str(BASE))
    try:
        sys.stdout.flush()
    except (AttributeError, ValueError):
        pass
    return rc


def ask_alias(require_existing=False):
    """Ask for the short alias used to separate account state files."""
    print("  An alias is a short name for this Google account's state file.")
    print("    Examples: acc1, acc2, work-01. Use letters, numbers, underscore, or hyphen.")
    print("    Reuse the same alias when continuing this account. Use a new alias for another account.")
    print("    Press Enter to use the default alias %s." % DEFAULT_ALIAS)
    names = existing_states()
    if names:
        print("  Existing state files: %s" % ", ".join(names))
    else:
        print("  No state files exist in this directory.")
    print()

    for _ in range(3):
        try:
            answer = input("Enter alias > ").strip()
        except EOFError:
            answer = ""
        if not answer:
            answer = DEFAULT_ALIAS
            print("  (Enter -> using default alias %s)" % answer)
        if re.fullmatch(ALIAS_RULE, answer):
            state = REPORT / (answer + ".json")
            if require_existing and not state.is_file():
                print("  [X] %s was not found. This alias may be wrong or the previous stage is incomplete." % state.name)
                print("      Complete the previous stage or reuse its alias.")
                return ""
            return answer
        print("  [!] Enter at least one alias character: a letter, number, underscore, or hyphen.")
    print("  [X] Too many invalid attempts; exiting.")
    return ""


# --------------------------------------------------------------------------- Stages

def stage_envcheck():
    banner("01 Environment check and repair", [
        "Check Python / Frida / adb / device / ROOT / Google Play / Google One / Billing module",
        "Repair Frida, ADB_PATH, frida-server prefetch, and the state directory when possible",
    ])
    rc = run_py([ENVCHECK, "--fix", "--prefetch-frida-server"])
    print()
    if rc == 0:
        print("  [OK] Environment ready. Run read-only step 02 to inspect offers and subscriptions.")
    else:
        print("  [!] Some checks failed. Fix each [X] item above and run this launcher again.")
    return rc


def stage_selftest():
    banner("07 Offline self-test (host only)", [
        "Unit tests + syntax compilation + Billing module APK integrity",
        "Run this after changing computers, editing Python files, or suspecting a bad download",
    ])
    print("[1/3] Unit tests")
    rc = run_py(["-m", "unittest", "discover", "-s", "tests", "-v"])
    if rc != 0:
        print("\n  [X] Unit tests failed; the source may be modified or damaged.")
        return rc

    print("\n[2/3] Syntax compilation")
    rc = run_py(["-m", "py_compile", "multiline_ultra.py", "plan_a_device.py",
                 "plan_a_menu.py", "plan_a_envcheck.py", "plan_a_launcher.py"])
    if rc != 0:
        print("\n  [X] Syntax compilation failed. Check the file and line number above.")
        return rc
    print("      [OK] All five Python files compiled successfully")

    print("\n[3/3] Billing module APK integrity")
    if not MODULE_APK.is_file():
        print("  [X] Missing %s" % MODULE_APK)
        return 1
    try:
        with zipfile.ZipFile(MODULE_APK) as archive:
            broken = archive.testzip()
    except Exception as exc:  # noqa: BLE001
        print("  [X] Could not read APK: %s" % exc)
        return 1
    if broken:
        print("  [X] Corrupt APK entry: %s" % broken)
        return 1
    print("      [OK] modules/module_910.apk is intact (%d bytes)" % MODULE_APK.stat().st_size)

    print()
    print("  [OK] All offline checks passed. For device issues, run 01_ENV_CHECK_AND_REPAIR.bat.")
    return 0


def stage_cleanup():
    banner("99 Cleanup and exit", [
        "Stop Frida on the device, remove the temporary library.db in /data/local/tmp, and clean host caches",
        "Keep multiline-ultra-report\\*.json state files",
        "Use this after an interrupted run, a frida-server failure, or when starting from a clean environment",
    ])
    import plan_a_envcheck as env

    adb = env.find_adb()
    if adb:
        env.ADB = adb
        env.SERIAL = None
        code, out, _err = env.run([adb, "devices"], timeout=30)
        serials = []
        if code == 0:
            for line in out.splitlines()[1:]:
                parts = line.split()
                if len(parts) >= 2 and parts[1] == "device":
                    serials.append(parts[0])
        if not serials:
            print("  [!] No online device found; skipping device cleanup.")
        for serial in serials:
            print("  Device %s" % serial)
            env.run([adb, "-s", serial, "shell",
                     "ps -A | grep frida | awk '{print $2}' | xargs -r kill -9"], timeout=30)
            env.run([adb, "-s", serial, "shell",
                     "rm -f /data/local/tmp/plan_a_library_live.db"], timeout=30)
            print("      [OK] Stopped Frida and removed the temporary library.db")
    else:
        print("  [!] adb was not found; cleaning host caches only.")

    print()
    print("  Cleaning host caches")
    import shutil as _shutil
    for path in (BASE / "__pycache__", BASE / "tests" / "__pycache__"):
        _shutil.rmtree(path, ignore_errors=True)
    for name in ("library-live.db",):
        target = REPORT / name
        if target.exists():
            target.unlink()
    print("      [OK] Removed __pycache__ and local library-live.db (kept the .runtime cache)")
    print()
    names = existing_states()
    print("  State files kept: %s" % (", ".join(names) if names else "(none)"))
    print()
    print("  [OK] Cleanup complete.")
    return 0


def stage_docs():
    if not GUIDE.is_file():
        print("  [X] CUSTOMER_GUIDE.md was not found. Check that the repository was extracted completely.")
        return 1
    try:
        os.startfile(str(GUIDE))  # type: ignore[attr-defined]
    except Exception as exc:  # noqa: BLE001
        print("  [!] Could not open the guide automatically (%s). Open %s manually" % (exc, GUIDE))
        return 1
    print("  Opened CUSTOMER_GUIDE.md with the default application")
    return 0


def stage_menu():
    banner("Plan A - Main menu", [
        "30GB + Gmail -> 30GB + AI Ultra -> AI Ultra",
        "The script opens Google Play checkout for you to confirm manually",
    ])
    return run_py([MENU])


def stage_inspect():
    banner("02 Read-only inspection - Offers and current subscriptions", [
        "Read offers and subscription information only",
        "Listed offers confirm that the device, ROOT, Frida, and Billing module are connected",
    ])
    rc = run_py([MAIN, "--stage", "inspect", "--state", REPORT / "_inspect.json"])
    print()
    if rc == 0:
        print("  [OK] Inspection complete. For a new account, run 04 -> 08 -> 05 -> 08 -> 06 or use 03 to start.")
    else:
        print("  [!] Inspection failed. Common causes:")
        print("      - Google One is not installed or the target account is not signed in")
        print("      - ROOT is disabled in MuMu or antivirus software blocks frida-server")
        print("      - Google Play is too old to provide Billing 9.1.0 offers")
        print("      Run 01_ENV_CHECK_AND_REPAIR.bat to see which check failed.")
    return rc


STAGE_TEXT = {
    "initial": {
        "title": "04 Stage 1 - Subscribe to 30GB + Gmail Add On",
        "lines": [
            "Checkout contains g1.30gb + g1.workspace_addon",
            "Check today's charge, item offers, and future renewal totals for 30GB and Gmail Add On",
            "After confirming the purchase, return here and enter y to verify and save the state",
            "Use this stage for a new account without an existing Google One subscription",
        ],
        "prompt": "Enter this account's alias (first use, for example acc1) > ",
    },
    "add-ultra": {
        "title": "05 Stage 2 - Keep 30GB and replace Gmail with AI Ultra",
        "lines": [
            "Checkout keeps g1.30gb and uses g1.ai.pro to replace g1.workspace_addon",
            "WITHOUT_PRORATION replacement mode (replace the item without proration)",
            "Check that 30GB remains, Gmail is replaced, the Ultra effective date, today's charge, and future renewal price",
            "The same alias must have completed 04 and contain the 30GB + Gmail purchaseToken",
        ],
        "prompt": "Enter the exact alias used in 04 > ",
    },
    "strip-base": {
        "title": "06 Stage 3 - Remove 30GB and keep AI Ultra only",
        "lines": [
            "Checkout contains only g1.ai.pro (remove 30GB with WITHOUT_PRORATION)",
            "Check that 30GB is removed, today's charge, future renewal price, and the effective date",
            "After completion, check the Play subscription page to confirm the next payment contains Ultra only",
            "The same alias must have completed 05 and contain the 30GB + Ultra state",
        ],
        "prompt": "Enter the exact alias used in 05 > ",
    },
    "recover": {
        "title": "Recover state from existing purchases",
        "lines": [
            "Read Google One purchases and detect the highest completed stage",
            "Do not open checkout or create a new purchase",
            "Use this after a purchase when the terminal closed before you entered y",
        ],
        "prompt": "Enter the alias to recover > ",
    },
    "auto": {
        "title": "03 Automated flow - 04 -> 08 -> 05 -> 08 -> 06",
        "lines": [
            "Run Stage 1 -> recover -> Stage 2 -> recover -> Stage 3",
            "Stages 1 and 2 close after y; recovery re-reads Google Play in a fresh process before the next checkout",
            "Each purchase still requires manual review and confirmation with y",
            "Stage 3 keeps normal verification because removing 30GB may be deferred until expiry",
            "You press Subscribe yourself. The account must not have Google One at the start",
        ],
        "prompt": "Enter the account alias, for example acc1 > ",
    },
}


def run_stage(stage):
    text = STAGE_TEXT[stage]
    banner(text["title"], text["lines"])
    print()
    print(text["prompt"])

    need_exist = stage in ("add-ultra", "strip-base")
    alias = ask_alias(require_existing=need_exist)
    if not alias:
        return 1
    state = REPORT / (alias + ".json")
    if stage == "initial" and state.is_file():
        print("  [!] This alias already has state. Running initial again will replace the latest token in %s" % state.name)
    print("  State file: multiline-ultra-report\\%s.json" % alias)
    print()

    rc = run_py([MAIN, "--stage", stage, "--state", state])
    print()
    if rc == 0:
        if stage == "auto":
            print("  [OK] Automated flow 04 -> 08 -> 05 -> 08 -> 06 completed.")
            print("       Finally, check the Play subscription page to confirm that the next payment contains Ultra only.")
        elif stage == "initial":
            print("  [OK] Stage 1 complete. Run 05_STAGE_2_REPLACE_GMAIL_WITH_ULTRA.bat with alias %s." % alias)
        elif stage == "add-ultra":
            print("  [OK] Stage 2 complete. Run 06_STAGE_3_REMOVE_30GB_KEEP_ULTRA.bat with alias %s." % alias)
        elif stage == "strip-base":
            print("  [OK] Stage 3 complete. This account's Plan A workflow is finished.")
        elif stage == "recover":
            print("  [OK] State recovered. Continue with the next stage using alias %s." % alias)
    elif rc == 2:
        print("  [!] You stopped before confirming purchase verification with y.")
        print("      Verified and saved stages can continue through 05 / 06 with alias %s." % alias)
    else:
        print("  [!] Exit code %d. No new purchase matching this stage was verified; stopping." % rc)
        if stage == "strip-base":
            print("      Removing 30GB may take effect at expiry. Save the Play subscription page and run this stage again after it takes effect.")
        else:
            print("      A stage mismatch usually means the previous stage is incomplete or the alias changed. Reuse the same alias to continue.")
    return rc


STAGES = {
    "menu": stage_menu,
    "envcheck": stage_envcheck,
    "inspect": stage_inspect,
    "auto": lambda: run_stage("auto"),
    "initial": lambda: run_stage("initial"),
    "add-ultra": lambda: run_stage("add-ultra"),
    "strip-base": lambda: run_stage("strip-base"),
    "recover": lambda: run_stage("recover"),
    "selftest": stage_selftest,
    "cleanup": stage_cleanup,
    "docs": stage_docs,
}


def main(argv=None):
    console()
    parser = argparse.ArgumentParser(description="English Plan A launcher")
    parser.add_argument("--stage", required=True, choices=sorted(STAGES))
    args = parser.parse_args(argv)
    try:
        return STAGES[args.stage]()
    except KeyboardInterrupt:
        print("\n  Interrupted.")
        return 130


if __name__ == "__main__":
    sys.exit(main())
