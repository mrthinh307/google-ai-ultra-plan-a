# Plan A - 30GB + Gmail Add On -> AI Ultra

This tool implements a three-stage Google Play Billing 9.1.0 subscription workflow:

1. `initial` - create `g1.30gb + g1.workspace_addon`.
2. `add-ultra` - keep 30GB and replace Gmail Add On with `g1.ai.pro` using `WITHOUT_PRORATION` at item level.
3. `strip-base` - remove 30GB and keep only `g1.ai.pro`.

The script only opens the Google Play checkout screen. You must review and confirm each purchase yourself, then enter `y`. The script continues only after it verifies a new purchase with the exact expected product list.

## Requirements

- Python 3.9 or newer.
- A rooted Android phone or a rooted MuMu emulator with ADB debugging enabled.
- The target Google account signed in to Google Play and Google One.
- A payment method linked to the account. The account should not have an existing Google One subscription before `initial`.
- `adb.exe` installed and available on `PATH`, or configured through `ADB_PATH`.

Install the Python dependencies:

```bash
python -m pip install -r requirements.txt
```

The script connects to the device, checks root, restarts Google One, starts a matching `frida-server`, and pushes `modules/module_910.apk`. Frida processes are cleaned up when the script exits. Run only one copy of the workflow at a time.

Order verification reads Google Play's `library.db` directly instead of relying on Frida purchase callbacks, which can time out or conflict during class loading.

## Usage

On Windows, run the main menu:

```text
PlanA_30GB_Gmail_to_Ultra.bat
```

The numbered launchers are also available:

```text
01_ENV_CHECK_AND_REPAIR.bat
02_READ_ONLY_OFFERS_AND_SUBSCRIPTIONS.bat
03_FULL_THREE_STAGE_AUTO.bat
04_STAGE_1_30GB_PLUS_GMAIL.bat
05_STAGE_2_REPLACE_GMAIL_WITH_ULTRA.bat
06_STAGE_3_REMOVE_30GB_KEEP_ULTRA.bat
07_OFFLINE_SELF_TEST.bat
08_RECOVER.bat
09_OPEN_CUSTOMER_GUIDE.bat
99_CLEANUP_STOP_FRIDA.bat
```

You can also run the Python entry point directly.

Inspect offers and the current subscription without changing anything:

```bash
python multiline_ultra.py --stage inspect
```

Run the automated flow (`04 -> 08 -> 05 -> 08 -> 06`). Stages 1 and 2 close after `y`; recovery re-reads Google Play in a fresh process before the next checkout:

```bash
python multiline_ultra.py --stage auto
```

Stage 3 keeps its normal verification because removing 30GB may be deferred until the current billing period ends.

Run one stage:

```bash
python multiline_ultra.py --stage initial
python multiline_ultra.py --stage add-ultra
python multiline_ultra.py --stage strip-base
```

Recover the highest completed stage from an existing Google Play purchase without opening checkout:

```bash
python multiline_ultra.py --stage recover
```

Every launcher asks for an account alias containing letters, numbers, `_`, or `-`, for example `account-1`. Use a different alias for each Google account and reuse the same alias when continuing that account. Each alias maps to its own state file.

The default state path is `multiline-ultra-report/plan-a-state.json`. To select a different file:

```bash
python multiline_ultra.py --stage auto --state multiline-ultra-report/account-a.json
```

If the saved state does not match the requested stage, the script stops before opening checkout. Never combine tokens from different accounts or workflows.

## Stage verification

- Stage 1: confirm 30GB, Gmail Add On, today's charge, item discounts, and future renewal totals.
- Stage 2: confirm that 30GB remains, Gmail is replaced, the Ultra effective date, today's charge, the first combined renewal date, and future renewal totals.
- Stage 3: confirm that the existing Ultra item is kept, 30GB is removed, today's charge, future renewal price, and the effective date. The checkout must clearly state that 30GB is being removed.

After Stage 3, Google Play may still show a combined plan for the current billing period. Confirm that the next scheduled payment contains Ultra only and that 30GB will not renew.

Prices and dates come from the Google Play checkout for the current account. The script does not hard-code currency values.

## Offline checks

```bash
python -m unittest discover -s tests -v
python -m py_compile multiline_ultra.py plan_a_device.py plan_a_launcher.py plan_a_menu.py plan_a_envcheck.py
python -m zipfile -t modules/module_910.apk
```

For customer-facing instructions, see [`CUSTOMER_GUIDE.md`](CUSTOMER_GUIDE.md). For the detailed operator workflow, see [`OPERATIONS_GUIDE.md`](OPERATIONS_GUIDE.md) and [`STEP_BY_STEP_GUIDE.md`](STEP_BY_STEP_GUIDE.md).
