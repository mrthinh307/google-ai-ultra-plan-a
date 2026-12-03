"""English multi-account Plan A menu called by the ASCII batch launcher."""

import os
import re
import subprocess
import sys
from pathlib import Path

from multiline_ultra import configure_console

STAGES = {
    "1": "inspect",
    "2": "auto",
    "3": "initial",
    "4": "add-ultra",
    "5": "strip-base",
    "6": "recover",
}


def main():
    configure_console()
    if os.name == "nt":
        os.system("title Plan A - Multiple accounts")
    base = Path(__file__).resolve().parent
    print("=" * 60)
    print("  30GB + Gmail -> 30GB + AI Ultra -> AI Ultra")
    print("  You confirm each transaction; the script never presses Subscribe")
    print("=" * 60)
    print("\n  1. Inspect offers and the current subscription (read-only)")
    print("  2. Run automated flow (04 -> 08 -> 05 -> 08 -> 06)")
    print("  3. Continue from Stage 1")
    print("  4. Continue from Stage 2")
    print("  5. Continue from Stage 3")
    print("  6. Recover the highest completed stage")
    print("  0. Exit\n")
    try:
        alias = input("Enter the current account alias (letters/numbers/_/-) > ").strip()
        if not re.fullmatch(r"[A-Za-z0-9_-]+", alias):
            print("The alias must contain at least one letter, number, underscore, or hyphen.")
            return 1
        choice = input("Choose [0-6] > ").strip()
        if choice == "0":
            print("Cancelled.")
            return 0
        if choice not in STAGES:
            print("Invalid choice. Enter a number from 0 to 6.")
            return 1
        state = Path("multiline-ultra-report") / (alias + ".json")
        print("State file: %s" % state)
        command = [
            sys.executable,
            str(base / "multiline_ultra.py"),
            "--stage", STAGES[choice],
            "--state", str(state),
        ]
        return subprocess.call(command, cwd=str(base))
    except (EOFError, KeyboardInterrupt):
        print("\nCancelled.")
        return 130
    finally:
        if sys.stdin.isatty():
            try:
                input("\nPress Enter to exit...")
            except (EOFError, KeyboardInterrupt):
                pass


if __name__ == "__main__":
    sys.exit(main())
