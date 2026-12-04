# Plan A - Windows Quick Start

This repository changes a Google One subscription through three stages:

```text
30GB + Gmail -> 30GB + Google AI Ultra -> Google AI Ultra only
```

The script opens Google Play checkout. It never presses `Subscribe` for you. Always review the price, dates, products, and payment method before confirming a purchase.

## Before you start

- Windows with MuMu (or a rooted Android device).
- ROOT and ADB debugging enabled.
- The target Google account signed in to Google Play and Google One.
- A payment method linked to the account.
- The account should not already have a Google One subscription when starting Stage 1.

Start MuMu, sign in to the correct account, and keep the emulator connected during the whole process.

## Recommended: run the automatic flow

1. Double-click `01_ENV_CHECK_AND_REPAIR.bat` and let it check/fix the environment.
2. Optional but recommended: double-click `07_OFFLINE_SELF_TEST.bat`.
3. Double-click `03_FULL_THREE_STAGE_AUTO.bat`.
4. Enter one account alias, such as `account-1`, and reuse it for this account.
5. For each checkout, review the screen and tap `Subscribe` yourself. Enter `y` only after the purchase finishes.

The automatic flow is:

```text
04 -> 08 -> 05 -> 08 -> 06
```

Stages 1 and 2 close immediately after `y`; recovery then runs in a fresh process before the next checkout. Stage 3 uses normal verification because removing 30GB may be deferred until expiry.

## Manual files

Use these only when you want to run one step at a time:

| File | Action |
| --- | --- |
| `02_READ_ONLY_OFFERS_AND_SUBSCRIPTIONS.bat` | Read offers and current subscriptions; no purchase |
| `04_STAGE_1_30GB_PLUS_GMAIL.bat` | Buy 30GB + Gmail Add On |
| `08_RECOVER.bat` | Read Play purchases and update the state file |
| `05_STAGE_2_REPLACE_GMAIL_WITH_ULTRA.bat` | Replace Gmail Add On with Ultra while keeping 30GB |
| `08_RECOVER.bat` | Recover again before the next stage |
| `06_STAGE_3_REMOVE_30GB_KEEP_ULTRA.bat` | Remove 30GB and keep Ultra |
| `09_OPEN_CUSTOMER_GUIDE.bat` | Open the detailed customer guide |
| `99_CLEANUP_STOP_FRIDA.bat` | Clean up after an interrupted run |

If a manual stage stops after `y`, press `Ctrl+C` once, then run `08_RECOVER.bat` with the same alias. Do not buy the same stage again just because verification was slow.

## Account aliases and state files

Use the same alias for one Google account and a different alias for another account. State files are stored locally as:

```text
multiline-ultra-report\<alias>.json
```

They contain purchase tokens. Never upload or share them.

## Final check

After Stage 3, verify in Google Play and Google One:

- The subscription is active.
- The next scheduled payment contains Ultra only.
- 30GB is not scheduled to renew.
- Google One shows Ultra benefits and the expected storage quota.

## Common problems

- **ADB/device not found:** restart MuMu, enable ADB debugging and ROOT, then run `01_ENV_CHECK_AND_REPAIR.bat` again.
- **The automatic flow stops at recovery:** wait for its timeout message, then run `08_RECOVER.bat` manually with the same alias.
- **Google One still shows Lite:** finish Stage 3, refresh Google One, and check the same account on the web.

For the full operator notes, see [`OPERATIONS_GUIDE.md`](OPERATIONS_GUIDE.md). For detailed step-by-step instructions, see [`STEP_BY_STEP_GUIDE.md`](STEP_BY_STEP_GUIDE.md).
