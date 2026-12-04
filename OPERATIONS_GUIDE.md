# Plan A Operations Guide

This runbook covers the complete `30GB + Gmail -> 30GB + Ultra -> Ultra only` workflow on a rooted MuMu emulator or rooted Android device.

The script opens Google Play checkout but never presses `Subscribe` for you. Review every price, date, product, and payment method before confirming a purchase.

## 1. Prepare the device

1. Start MuMu and sign in to the target Google account.
2. Enable ROOT and ADB debugging.
3. Open PowerShell in the repository folder.
4. Run the environment checker:

```bat
01_ENV_CHECK_AND_REPAIR.bat
```

5. Run the offline checks:

```bat
07_OFFLINE_SELF_TEST.bat
```

The device must appear as `device` in `adb devices`.

## 2. Inspect the account

Run the read-only inspection before making a purchase:

```bat
02_READ_ONLY_OFFERS_AND_SUBSCRIPTIONS.bat
```

Confirm that the required offers are available and that the account is ready for the requested stage.

## 3. Run the stages

Use the same alias for every stage of one Google account. The alias selects `multiline-ultra-report\<alias>.json`.

### Stage 1

Run:

```bat
04_STAGE_1_30GB_PLUS_GMAIL.bat
```

The checkout must show `30 GB` and `Gmail Professional Add On`. Complete the purchase manually, then enter `y` in the terminal. The state must end with `last_stage: initial` and products `g1.30gb` plus `g1.workspace_addon`.

### Stage 2

Run:

```bat
05_STAGE_2_REPLACE_GMAIL_WITH_ULTRA.bat
```

The checkout must retain 30GB and replace Gmail Add On with Google AI Ultra. Complete the purchase manually, then enter `y`. The state must end with `last_stage: add-ultra` and products `g1.30gb` plus `g1.ai.pro`.

### Stage 3

Run:

```bat
06_STAGE_3_REMOVE_30GB_KEEP_ULTRA.bat
```

The checkout must keep the existing Ultra item and explicitly remove 30GB. Complete the purchase manually, then enter `y`. Verify in Google Play that the next scheduled payment contains Ultra only.

## 4. Recover an interrupted confirmation

If a purchase completed but the terminal was closed before `y`, run:

```bat
08_RECOVER.bat
```

Enter the same alias. Recovery reads active Google Play purchases, detects the highest completed Plan A stage, and updates the state file. It does not open checkout and does not create a purchase.

After recovery, run the next stage reported by the script with the same alias.

## 5. Menu and direct commands

Use `PlanA_30GB_Gmail_to_Ultra.bat` or `00_MAIN_MENU_MULTI_ACCOUNT.bat` for the interactive menu. The automated option follows `04 -> 08 -> 05 -> 08 -> 06`: Stages 1 and 2 close after `y`, then a fresh process recovers state before opening the next checkout. Direct commands are equivalent:

Stage 3 keeps normal verification because removing 30GB may be deferred until expiry.

```powershell
python multiline_ultra.py --stage inspect --state multiline-ultra-report\account-1.json
python multiline_ultra.py --stage initial --state multiline-ultra-report\account-1.json
python multiline_ultra.py --stage add-ultra --state multiline-ultra-report\account-1.json
python multiline_ultra.py --stage strip-base --state multiline-ultra-report\account-1.json
python multiline_ultra.py --stage recover --state multiline-ultra-report\account-1.json
```

## 6. Completion checks

- Google Play shows an active subscription.
- The next payment contains Ultra only.
- 30GB is not scheduled to renew.
- Google One shows Ultra benefits and the expected storage quota.

If Google Play shows `30GB + Ultra` while Google One still shows Lite, finish Stage 3 and then refresh Google One or verify the account on the web.

## 7. Cleanup

If a run is interrupted or Frida is left behind, run:

```bat
99_CLEANUP_STOP_FRIDA.bat
```

Do not delete state files unless you have backed them up. They contain purchase tokens required to continue the workflow.
