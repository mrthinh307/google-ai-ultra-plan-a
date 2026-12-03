# English Repository Localization Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make the public repository consistently English, including filenames, command-line output, source comments/docstrings, README files, guides, batch files, and test expectations.

**Architecture:** Keep the existing workflow, stage names, product IDs, state-file format, and Billing logic unchanged. Rename only user-facing files to ASCII/English names, translate user-facing text and documentation, then update every code and documentation reference to the new names.

**Tech Stack:** Python 3.9+, Windows batch files, Markdown, unittest, Git.

**Spec:** Make every repository filename, log message, README, and user-facing artifact English.

## Global Constraints

- Do not change Google Play product IDs, stage identifiers, state JSON keys, purchase-token handling, Billing behavior, or APK contents.
- Batch files must remain ASCII-safe for `cmd.exe`.
- State files, local database files, credentials, and purchase tokens remain ignored and must not be committed.
- All public filenames and user-visible text must be English.

## Review Focus

- Renamed batch files and guides must be referenced consistently by launcher code and documentation.
- The recovery path must still open the English customer guide and preserve alias/state behavior.
- Python and batch command output must not contain Vietnamese, Chinese, or accidental mixed-language labels.
- Tests must assert the translated messages without changing the underlying stage semantics.
- Existing state files and ignored local configuration must remain compatible.

### Task 1: Rename public files and update path references

**Files:**
- Rename the numbered Chinese batch files to English ASCII names.
- Rename the legacy customer guide to `CUSTOMER_GUIDE.md`.
- Rename the legacy operations guide to `OPERATIONS_GUIDE.md`.
- Modify `plan_a_launcher.py`, all Markdown guides, and batch references.

- [ ] Rename files with `git mv` and update all references.
- [ ] Verify no tracked reference points to an old filename.

### Task 2: Translate Python runtime text

**Files:**
- Modify `multiline_ultra.py`, `plan_a_device.py`, `plan_a_envcheck.py`, `plan_a_launcher.py`, and `plan_a_menu.py`.

- [ ] Translate docstrings, comments, argparse help, prompts, status labels, errors, and Frida messages.
- [ ] Keep stage IDs, product IDs, JSON keys, and protocol fields unchanged.
- [ ] Update guide path and success messages to the renamed English files.

### Task 3: Translate batch scripts and documentation

**Files:**
- Modify all `.bat` files and `_env.local.bat` comments.
- Rewrite `README.md`, `STEP_BY_STEP_GUIDE.md`, `OPERATIONS_GUIDE.md`, and `CUSTOMER_GUIDE.md` in English.
- Remove the obsolete non-English README variant.

- [ ] Translate titles, comments, prompts, and error messages in every batch file.
- [ ] Translate all guides while preserving commands, warnings, and workflow order.
- [ ] Ensure all examples use the new English filenames.

### Task 4: Update tests and verify the repository

**Files:**
- Modify `tests/test_multiline_ultra.py` expected user-facing messages.

- [ ] Run `python -B -m unittest discover -s tests -v`.
- [ ] Run `python -B -m py_compile` for all Python modules.
- [ ] Scan tracked text and filenames for non-English characters or old names.
- [ ] Run `git diff --check` and confirm ignored state/token files are untouched.
