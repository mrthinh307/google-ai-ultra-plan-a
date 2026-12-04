# Plan A Customer Guide

This guide is for customers running the repository on their own Windows computer. The repository does not include Google accounts, payment details, purchase tokens, or anyone's state files.

## 1. Requirements

- Windows with Python 3.9 or newer.
- A rooted Android phone or a MuMu emulator with ROOT and ADB debugging enabled.
- The target Google account signed in to Google Play and Google One.
- A payment method linked to the account.
- `adb.exe` available on `PATH`, or discoverable by the environment checker.

Extract the repository into a folder where your Windows account has write permission. Open PowerShell or Command Prompt in the repository folder.

## 2. Install and check the environment

Install the dependencies:

```powershell
python -m pip install -r requirements.txt
```

Run the environment checker and apply supported fixes:

```bat
01_ENV_CHECK_AND_REPAIR.bat
```

Run the offline self-test:

```bat
07_OFFLINE_SELF_TEST.bat
```

Equivalent command:

```powershell
python plan_a_launcher.py --stage selftest
```

Before continuing, run `adb devices`. The emulator or phone must have the status `device`.

## 3. Read-only inspection

This command reads offers and subscriptions without opening checkout:

```powershell
python multiline_ultra.py --stage inspect --state multiline-ultra-report\<account>.json
```

Replace `<account>` with the account alias, for example `account-1`.

| Product ID | Product |
| --- | --- |
| `g1.30gb` | 30GB storage |
| `g1.workspace_addon` | Gmail Professional Add On |
| `g1.ai.pro` | Google AI Ultra |

## 4. Three-stage workflow

### Stage 1 - 30GB + Gmail

Use this stage only for an account without an existing Google One subscription:

```powershell
python multiline_ultra.py --stage initial --state multiline-ultra-report\<account>.json
```

In Google Play, verify 30GB, Gmail Add On, today's charge, renewal date, and payment method. Tap `Subscribe` yourself. When the transaction completes, return to the terminal and enter `y`.

### Stage 2 - 30GB + Ultra

```powershell
python multiline_ultra.py --stage add-ultra --state multiline-ultra-report\<account>.json
```

Verify that checkout keeps 30GB and replaces Gmail Add On with Ultra. Review the price and effective date, tap `Subscribe`, and enter `y`.

### Stage 3 - Keep Ultra only

The repository uses the `keep-ultra` construction inside `strip-base`. It keeps the existing Ultra item and removes 30GB.

```powershell
python multiline_ultra.py --stage strip-base --state multiline-ultra-report\<account>.json
```

Confirm the purchase only when checkout clearly says that 30GB will be removed and the displayed price is correct. After the purchase completes, enter `y`.

## 5. Recover after closing the terminal

If a transaction completed but you did not enter `y`, run recovery with the same state file:

```powershell
python multiline_ultra.py --stage recover --state multiline-ultra-report\<account>.json
```

The `recover` stage reads active purchases, detects the highest completed stage, and updates the local state. It does not open checkout or create a new purchase.

## 6. State files and aliases

Use a separate state file for each account and keep the same alias across all stages.

```text
multiline-ultra-report\account-1.json
multiline-ultra-report\account-2.json
```

Do not upload JSON files from `multiline-ultra-report` to GitHub. They contain purchase tokens.

Use the menu if preferred:

```bat
00_MAIN_MENU_MULTI_ACCOUNT.bat
```

You can also double-click `08_RECOVER.bat` to recover state. It asks only for the alias and does not open checkout.

Menu choices are `1` inspect, `2` run the automated `04 -> 08 -> 05 -> 08 -> 06` flow, `3` Stage 1, `4` Stage 2, `5` Stage 3, `6` recover, and `0` exit. In the automated flow, Stages 1 and 2 hand off to a fresh recovery process after `y`; Stage 3 keeps normal verification because removal may be deferred until expiry.

## 7. Verify completion

After Stage 3, check the same Google account in Google Play:

- The subscription is active.
- The next payment contains Ultra only.
- 30GB is no longer scheduled to renew.
- Google One or `one.google.com` shows Ultra benefits and the associated storage quota.

The current billing period may still show a combined plan. Use the next payment amount and effective date to confirm the change.

## 8. Troubleshooting

### `State does not match add-ultra`

Verify that you used the correct alias and the Stage 1 state file. If the state already has `last_stage: add-ultra`, run Stage 3.

### The script waits after entering `y`

The script prints `[verify]` progress while reading `library.db` and looking for the order. If no progress appears for a long time, press `Ctrl+C`, check Google Play, and run `inspect`. Do not purchase again only because verification is slow.

### `adb devices` shows `offline`

Restart MuMu, enable ADB debugging, check `adb devices`, and run `01_ENV_CHECK_AND_REPAIR.bat` again.

### Google One still shows Lite

Check the account, network connection, Google One cache, and Google One on the web. If Play already shows 30GB + Ultra, complete Stage 3 before concluding that Ultra access is missing.

## 9. Security and local data

The following files are local-only and must not be shared publicly:

- `multiline-ultra-report\*.json`
- `multiline-ultra-report\*.db`
- `_env.local.bat`
- Account details, tokens, and purchase receipts

The public repository contains only source code, documentation, the Billing module, and generic launchers.
