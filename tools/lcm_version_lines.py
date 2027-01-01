"""Module: tools/lcm_version_lines.py
Purpose: Check and correct the LCM method version stated in the session continuity files (BUG-526).
Path: LCM_Inventory/tools/lcm_version_lines.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 08:40:00

Implementation Choices (BUG-526): LCM_AI/.agents/version.json is the authority. Only the known statements of the
current version are matched, so dated history keeps the version it names. Standard library only.

Usage: python -I lcm_version_lines.py [--apply] [--root <git root>]
Exit codes: 0 = consistent or corrected, 1 = stale lines found without --apply, 2 = input missing.
"""

import argparse
import json
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

# Per file: patterns whose group 1 is the text before the version and group 2 the stated version.
STATEMENTS = {
    "ACTIVE_SESSION.md": (
        r"(\*\*LCM Version\*\*: )(\d+\.\d+)",
    ),
    "ACTIVE_CONTEXT.md": (
        r"(\*\*Governance Framework:\*\*[^\r\n]*?\(LCM V)(\d+\.\d+)",
        r"(\"LCM Release Baseline \(V)(\d+\.\d+)",
        r"(authoritative LCM standard \(currently `V)(\d+\.\d+)",
    ),
}


def correct(text, patterns, version):
    """Return (corrected text, list of (line number, stated version)) for stale statements."""
    stale = []

    def replace(match):
        if match.group(2) != version:
            stale.append((match.string.count("\n", 0, match.start()) + 1, match.group(2)))
        return match.group(1) + version

    for pattern in patterns:
        text = re.sub(pattern, replace, text)
    return text, stale


def run(root, apply):
    """Check (and with apply correct) the session files below root; return the exit code."""
    agents = Path(root) / "LCM_AI" / ".agents"
    try:
        version = str(json.loads((agents / "version.json").read_text(encoding="utf-8-sig"))["version"])
    except (OSError, ValueError, KeyError) as error:
        print(f"[FAIL] LCM version unresolved: {error}")
        return 2
    found = 0
    for name, patterns in STATEMENTS.items():
        path = agents / name
        if not path.is_file():
            print(f"[FAIL] Missing session file: {name}")
            return 2
        text = path.read_bytes().decode("utf-8")
        corrected, stale = correct(text, patterns, version)
        for line, stated in stale:
            action = "corrected" if apply else "stale"
            print(f"  {action}: {name}:{line} states {stated}, version.json states {version}")
        found += len(stale)
        if apply and stale:
            path.write_bytes(corrected.encode("utf-8"))
    if not found:
        print(f"[OK] Session files state LCM {version}.")
    return 1 if found and not apply else 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Check the LCM version lines of the session files.")
    parser.add_argument("--apply", action="store_true", help="correct stale lines")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]), help="git root")
    args = parser.parse_args(argv)
    return run(args.root, args.apply)


if __name__ == "__main__":
    sys.exit(main())
