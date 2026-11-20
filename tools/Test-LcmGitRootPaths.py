#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Test-LcmGitRootPaths.py
Purpose: CRP-371 T3: reports absolute paths into the git root (drive letter plus root folder name) in governed code and docs;
         references inside the root must be relative to it (CRP-253 sandboxing). Paths outside the root stay allowed.
Path: LCM_Inventory/tools/Test-LcmGitRootPaths.py
Authors: Rolf, Claude
Version: 10.8.4
Status: Production Engine
Date: 2026-11-20 23:00:00
Implementation Choices (CRP-371): the root is resolved from this file's location (two levels up), so the check itself
holds no absolute root path; the pattern matches the root's own drive and name in either slash style, case-insensitive;
scope = the five LCM repositories plus HaSSD06 and HaSSD06_Inventory (operator 2026-11-19); excluded: data/, logs/,
scratch/, docs/Proposals/ (generated or historical), .git, binary files. Exit 0 = no finding (or --warn), 1 = findings.
Usage: Test-LcmGitRootPaths.py [--repo NAME ...] [--warn] [--list]
"""

import argparse
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

GIT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REPOS = ("LCM_AI", "LCM_Inventory", "LCM_Shared", "LCM_Supervision", "LCM_Tools", "HaSSD06", "HaSSD06_Inventory")
EXCLUDED_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
EXCLUDED_PREFIXES = ("data/", "logs/", "scratch/", "docs/proposals/")
TEXT_EXT = {".ps1", ".psm1", ".psd1", ".py", ".go", ".cmd", ".bat", ".json", ".md", ".js", ".html", ".css",
            ".yaml", ".yml", ".txt", ".ahk", ".sh", ".toml", ".ini", ".xml"}


def root_pattern():
    drive, rest = os.path.splitdrive(GIT_ROOT)
    name = re.escape(rest.strip("\\/"))
    return re.compile(re.escape(drive) + r"[\\/]{1,2}" + name + r"(?=[\\/'\"\s]|$)", re.IGNORECASE)


def scan(repos):
    pat = root_pattern()
    findings = []
    for repo in repos:
        base = os.path.join(GIT_ROOT, repo)
        if not os.path.isdir(base):
            continue
        for dirpath, dirnames, filenames in os.walk(base):
            rel_dir = os.path.relpath(dirpath, base).replace("\\", "/").lower()
            rel_dir = "" if rel_dir == "." else rel_dir + "/"
            dirnames[:] = [d for d in dirnames if d not in EXCLUDED_DIRS
                           and not (rel_dir + d.lower() + "/").startswith(EXCLUDED_PREFIXES)
                           and not os.path.islink(os.path.join(dirpath, d))]
            for fn in filenames:
                if os.path.splitext(fn)[1].lower() not in TEXT_EXT:
                    continue
                path = os.path.join(dirpath, fn)
                try:
                    with open(path, "r", encoding="utf-8", errors="strict") as f:
                        for no, line in enumerate(f, 1):
                            if pat.search(line):
                                findings.append((repo, os.path.relpath(path, GIT_ROOT).replace("\\", "/"), no))
                except (UnicodeDecodeError, OSError):
                    continue
    return findings


def main():
    ap = argparse.ArgumentParser(description="Absolute git-root paths in governed files (CRP-371)")
    ap.add_argument("--repo", action="append", help="limit to these repositories")
    ap.add_argument("--warn", action="store_true", help="report only, exit 0")
    ap.add_argument("--list", action="store_true", help="list every finding (file:line)")
    args = ap.parse_args()
    findings = scan(args.repo or REPOS)
    files = {}
    for repo, rel, no in findings:
        files.setdefault((repo, rel), []).append(no)
    per_repo = {}
    for repo, rel in files:
        per_repo[repo] = per_repo.get(repo, 0) + 1
    if args.list:
        for (repo, rel), lines in sorted(files.items()):
            print(f"{rel}:{','.join(map(str, lines[:10]))}{' ...' if len(lines) > 10 else ''}")
    for repo in sorted(per_repo):
        print(f"[FINDING] {repo}: {per_repo[repo]} file(s)")
    state = "PASS" if not files else ("WARN" if args.warn else "FAIL")
    print(f"[{state}] absolute git-root paths: {len(files)} file(s), {len(findings)} line(s) (root {GIT_ROOT})")
    sys.exit(0 if (not files or args.warn) else 1)


if __name__ == "__main__":
    main()
