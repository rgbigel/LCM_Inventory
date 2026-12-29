#!/usr/bin/env python3
"""Module: tools/lcm_resume_host.py
Purpose: Read, check and switch the AI host in which the next GoodMorning resumes (section 1 "Resume Host" of
         ACTIVE_SESSION.md, RULE-LCM-030 (7)).
Path: LCM_Inventory/tools/lcm_resume_host.py
Authors: Rolf, Claude (Anthropic)
Version: 10.8.0
Date: 2026-12-26 00:00:00

Usage:
  lcm_resume_host.py get
  lcm_resume_host.py check [HOST]   exit 0 = HOST may resume, 4 = another host is recorded
  lcm_resume_host.py set [HOST]     record HOST; this is the host switch and the GoodNight / host close record
HOST: claude, copilot or antigravity; omitted = detected (Claude Code only, from CLAUDECODE).
--root: git root (default: from this file).
"""

import argparse
import os
import re
import sys
from pathlib import Path

HOSTS = {"claude": "Claude Code", "copilot": "Copilot (VS Code)", "antigravity": "Antigravity (Gemini)"}
ALIASES = {"claude code": "claude", "copilot (vs code)": "copilot", "gemini": "antigravity",
           "antigravity (gemini)": "antigravity"}
FIELD = re.compile(r"^- \*\*Resume Host\*\*:[ \t]*([^\r\n]*)", re.MULTILINE)
ANCHORS = ("GoodNight Timestamp", "Status", "Last Updated")


def resolve_host(value, environ=os.environ):
    """Canonical host name for an alias; None when nothing is given and nothing can be detected."""
    if not value:
        return HOSTS["claude"] if environ.get("CLAUDECODE") else None
    key = value.strip().lower()
    key = ALIASES.get(key, key)
    if key not in HOSTS:
        raise ValueError(f"unknown host '{value}' (use: {', '.join(HOSTS)})")
    return HOSTS[key]


def read_host(text):
    match = FIELD.search(text)
    return match.group(1).strip() if match and match.group(1).strip() else None


def write_host(text, host):
    """Set the field, keeping the line endings; insert it below the first anchor field of section 1."""
    line = f"- **Resume Host**: {host}"
    if FIELD.search(text):
        return FIELD.sub(line, text, count=1)
    newline = "\r\n" if "\r\n" in text else "\n"
    for anchor in ANCHORS:
        match = re.search(rf"^- \*\*{anchor}\*\*:[^\r\n]*", text, re.MULTILINE)
        if match:
            return text[:match.end()] + newline + line + text[match.end():]
    raise ValueError("ACTIVE_SESSION.md has no section 1 field to anchor 'Resume Host' to")


def block_status(text, host):
    match = re.search(rf"^### Host: {re.escape(host)}\s*?\n- \*\*Status\*\*:[ \t]*([^\r\n]*)", text, re.MULTILINE)
    return match.group(1).strip() if match else None


def main(argv=None):
    parser = argparse.ArgumentParser(description="Host in which the next GoodMorning resumes.")
    parser.add_argument("action", choices=("get", "check", "set"))
    parser.add_argument("host", nargs="?")
    parser.add_argument("--root", default=str(Path(__file__).resolve().parents[2]))
    args = parser.parse_args(argv)
    path = Path(args.root) / "LCM_AI" / ".agents" / "ACTIVE_SESSION.md"
    try:
        text = path.read_bytes().decode("utf-8")
        host = resolve_host(args.host)
        recorded = read_host(text)
        if args.action == "get":
            print(recorded or "none recorded")
            return 0
        if host is None:
            print("Host not detected; name it: claude, copilot or antigravity.", file=sys.stderr)
            return 2
        if args.action == "check":
            if recorded is None or recorded == host:
                print(f"Resume Host: {recorded or 'none recorded'}; {host} may resume.")
                return 0
            key = next(k for k, v in HOSTS.items() if v == host)
            print(f"The last GoodNight was in {recorded}; continue there. To move to {host} on purpose: "
                  f"python LCM_Inventory/tools/lcm_resume_host.py set {key}")
            return 4
        path.write_bytes(write_host(text, host).encode("utf-8"))
        print(f"Resume Host: {recorded or 'none recorded'} -> {host}")
        if recorded and recorded != host and block_status(text, recorded) == "Active":
            print(f"Warning: the {recorded} block is still Active; close or leave that chat before working "
                  f"(no concurrent host work).")
        return 0
    except (OSError, ValueError) as error:
        print(f"Resume Host failed: {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
