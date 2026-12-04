# Plan A Step-by-Step Guide

This guide is for the `Google_AI_Ultra` repository. The workflow has three stages.

```text
30GB + Gmail Add On
        v
30GB + Google AI Ultra
        v
Google AI Ultra only
```

The script only opens the Google Play checkout screen. You must review the price, effective date, and payment method, then tap `Subscribe` yourself. After the transaction is complete, return to the terminal and enter `y` so the script can verify the new order.

## 1. Prepare the environment

Start MuMu, sign in to the target Google account, enable ROOT, and enable ADB debugging. Open PowerShell in the repository folder.

```powershell
# Replace <repo-folder> with the extracted repository folder on the client machine.
Set-Location -LiteralPath 'C:\path\to\Google_AI_Ultra'
```

Check Python and the connected device.

```powershell
python --version
adb devices
```

The device must appear with the status `device`. If it does not, restart MuMu, enable ADB, and run:

```bat
01_ENV_CHECK_AND_REPAIR.bat
```

Install the Python dependencies on the first run.

```powershell
python -m pip install -r requirements.txt
```

Run the offline self-test.

```powershell
python plan_a_launcher.py --stage selftest
```

The result should show passing unit tests, successful compilation of the five Python files, and an intact Billing APK.

## 2. Inspect the account without changing anything

This command does not open checkout and does not change the subscription.

```powershell
python multiline_ultra.py --stage inspect --state multiline-ultra-report\plan-a-state.json
```

Review the `Offers` and `Purchases` sections.

| Product ID | Meaning |
| --- | --- |
| `g1.30gb` | 30GB storage plan |
| `g1.workspace_addon` | Gmail Professional Add On |
| `g1.ai.pro` | Google AI Ultra |

## 3. Stage 1 - Subscribe to 30GB + Gmail

Use this stage for an account that does not already have a Google One subscription.

```powershell
python multiline_ultra.py --stage initial --state multiline-ultra-report\plan-a-state.json
```

The checkout screen must include `30 GB` and `Gmail Professional Add On`. Review today's charge, discounts, renewal price, and payment method.

After tapping `Subscribe` and waiting for Google Play to complete the transaction, return to the terminal and enter:

```text
y
```

Wait for the script to report that the stage was verified and saved. If the purchase completed but the terminal was closed before `y`, use the recovery stage in section 6.

## 4. Stage 2 - Replace Gmail with Ultra

```powershell
python multiline_ultra.py --stage add-ultra --state multiline-ultra-report\plan-a-state.json
```

The checkout screen must show that 30GB is retained and Gmail Add On is replaced with Google AI Ultra. Review today's charge, the Ultra effective date, and the renewal price.

Complete the transaction manually, enter `y`, and wait for the script to verify a new order containing:

```text
g1.30gb + g1.ai.pro
```

After this stage, Google Play may show a combined plan while Google One still has not displayed the Ultra benefits. Continue to Stage 3.

## 5. Stage 3 - Keep Ultra and remove 30GB

The repository now uses the `keep-ultra` construction inside `strip-base`. Ultra is kept as an existing item and 30GB is removed.

```powershell
python multiline_ultra.py --stage strip-base --state multiline-ultra-report\plan-a-state.json
```

Before tapping `Subscribe`, verify all of the following.

- The new plan keeps Google AI Ultra.
- The checkout explicitly says that 30GB will be removed.
- The price and next payment date match the account's checkout screen.
- The displayed payment method is correct.

If the checkout does not explicitly mention removing 30GB or shows an unexpected charge, go back and stop the workflow.

After completing the purchase, return to the terminal and enter `y`.

## 6. Recover after purchasing without entering `y`

The `recover` stage reads active purchases, detects the highest completed Plan A stage, and updates the state file. It does not open checkout or create a new purchase.

```powershell
python multiline_ultra.py --stage recover --state multiline-ultra-report\plan-a-state.json
```

After recovery succeeds, continue with `add-ultra`.

If the state file already contains a completed stage, `recover` will refuse to overwrite it.

## 7. Verify the completed workflow

Check Google Play using the same Google account that made the purchase.

- The subscription is active.
- The next payment contains Ultra only.
- 30GB is no longer scheduled to renew.

Check Google One or `one.google.com`.

- The current plan shows Google AI Ultra.
- Storage shows the quota associated with the Ultra offer, commonly 30TB for this offer.

If Play shows `30GB + Ultra` while Google One still shows Lite, review Stage 3. The repository uses the `keep-ultra` construction for that stage. Clear the Google One app cache and check the same account on the web before trying again.

## 8. Use the menu instead of the command line

You can double-click:

```text
00_MAIN_MENU_MULTI_ACCOUNT.bat
```

You can double-click `08_RECOVER.bat` to recover the state. It only asks for the alias and does not open checkout.

Use the same alias for every stage, for example `acc1`. The automated menu option follows `04 -> 08 -> 05 -> 08 -> 06`; after `y`, Stages 1 and 2 hand off to a fresh recovery process before the next checkout.

| Choice | Function |
| --- | --- |
| `1` | Inspect offers and the current subscription |
| `2` | Run automated flow `04 -> 08 -> 05 -> 08 -> 06` |
| `3` | Run Stage 1 |
| `4` | Run Stage 2 |
| `5` | Run Stage 3 |
| `6` | Recover the highest completed stage |
| `0` | Exit |

The menu stores state as `multiline-ultra-report\<alias>.json`. The commands in this guide use `plan-a-state.json`, so continue with the same execution style to avoid reading a different state file.

## 9. Common errors

### `State does not match add-ultra`

You are running Stage 2 while the state file does not contain `last_stage: initial`, or the state has already advanced past Stage 2. Check it with:

```powershell
python -c "import json; s=json.load(open('multiline-ultra-report/plan-a-state.json', encoding='utf-8')); print(s.get('last_stage')); print(s.get('products'))"
```

If the result is `add-ultra` with `g1.30gb, g1.ai.pro`, run Stage 3.

### The script waits after entering `y`

The script prints `[verify]` progress lines while reading Play's `library.db` and retrying the order lookup. If no new line appears for a long time, press `Ctrl+C`, check the transaction in Google Play, and run `inspect`. Do not purchase again only because verification has not finished.

### `adb devices` shows `offline`

Restart MuMu, check ADB debugging, and run `01_ENV_CHECK_AND_REPAIR.bat` again.

### Google One still shows Lite

Check the Google account, the emulator's network connection, and Google One on the web. After Stage 2 creates the combined plan, Stage 3 must complete the keep-Ultra and remove-30GB change.

## 10. Checklist

- [ ] MuMu has ROOT and ADB debugging enabled.
- [ ] The device appears with status `device`.
- [ ] The self-test passes.
- [ ] `inspect` can read offers and the current subscription.
- [ ] Stage 1 was purchased and verified with `y`.
- [ ] Stage 2 was purchased and verified with `y`.
- [ ] Stage 3 checkout explicitly says that 30GB will be removed.
- [ ] The next Google Play payment contains Ultra only.
- [ ] Google One shows Ultra benefits and the associated storage quota.
