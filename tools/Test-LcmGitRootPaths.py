#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Test-LcmGitRootPaths.py
Purpose: CRP-371 T3: reports absolute paths into the git root (drive letter plus root folder name) in governed code and docs;
         references inside the root must be relative to it (CRP-253 sandboxing). Paths outside the root stay allowed.
Path: LCM_Inventory/tools/Test-LcmGitRootPaths.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-371): the root is resolved from this file's location (two levels up), so the check itself
holds no absolute root path; the pattern matches the root's own drive and name in either slash style, case-insensitive;
scope = the five LCM repositories plus HaSSD06 and HaSSD06_Inventory (operator 2026-11-19); excluded: data/, logs/,
scratch/, docs/Proposals/ (generated or historical), .git, binary files. Exit 0 = no finding (or --warn), 1 = findings.
Implementation Choices (CRP-371 final, operator 2026-12-14): scope = every repository below the git root (a folder
holding .git) plus the files directly in the root container; further exclusions: generated test output
(testResults.xml) and documented exceptions (EXCEPTIONS: a file:line-free list of root-relative files whose
host program offers no root variable; each entry names its reason).
Usage: Test-LcmGitRootPaths.py [--repo NAME ...] [--warn] [--list]
"""

import argparse
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

GIT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
EXCLUDED_FILES = {"testresults.xml"}
# root-relative files whose host program resolves paths from its own working folder without a root variable
EXCEPTIONS = {
    # Claude Code hook commands: the project folder is not always the git root (an IDE may open a repository folder)
    "LCM_AI/.claude/settings.json": "hook commands of Claude Code",
    # Antigravity MCP configuration: no documented variable expansion
    "LCM_AI/.agents/mcp_config.json": "Antigravity MCP server path",
    # The sandbox rewrites and refuses exactly the live root; its tool and the tests of it and of bcr name that path
    "LCM_Inventory/tools/lcm_sandbox.py": "live root written in the workspace file of an image",
    "LCM_Inventory/tests/test_lcm_sandbox.py": "fixtures of the live root",
    "LCM_Inventory/tests/LcmMacriumAtoms.Tests.ps1": "fixtures of the live root",
}


def all_repos():
    """Return every repository folder name directly below the git root (a folder holding .git)."""
    names = []
    for name in sorted(os.listdir(GIT_ROOT), key=str.lower):
        full = os.path.join(GIT_ROOT, name)
        if os.path.isdir(full) and not os.path.islink(full) and os.path.exists(os.path.join(full, ".git")):
            names.append(name)
    return names
EXCLUDED_DIRS = {".git", "node_modules", "__pycache__", ".venv"}
EXCLUDED_PREFIXES = ("data/", "logs/", "scratch/", "docs/proposals/", "out/", ".copilot/history/")
TEXT_EXT = {".ps1", ".psm1", ".psd1", ".py", ".go", ".cmd", ".bat", ".json", ".md", ".js", ".html", ".css",
            ".yaml", ".yml", ".txt", ".ahk", ".sh", ".toml", ".ini", ".xml"}


def root_pattern():
    drive, rest = os.path.splitdrive(GIT_ROOT)
    name = re.escape(rest.strip("\\/"))
    return re.compile(re.escape(drive) + r"[\\/]{1,2}" + name + r"(?=[\\/'\"\s]|$)", re.IGNORECASE)


def scan_file(pat, path, repo, findings):
    """Append the finding lines of one text file."""
    rel = os.path.relpath(path, GIT_ROOT).replace("\\", "/")
    if os.path.basename(path).lower() in EXCLUDED_FILES or rel in EXCEPTIONS:
        return
    try:
        with open(path, "r", encoding="utf-8", errors="strict") as f:
            for no, line in enumerate(f, 1):
                if pat.search(line):
                    findings.append((repo, rel, no))
    except (UnicodeDecodeError, OSError):
        return


def scan(repos):
    pat = root_pattern()
    findings = []
    if "(root)" in repos:
        for fn in sorted(os.listdir(GIT_ROOT)):
            full = os.path.join(GIT_ROOT, fn)
            if os.path.isfile(full) and os.path.splitext(fn)[1].lower() in TEXT_EXT:
                scan_file(pat, full, "(root)", findings)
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
                scan_file(pat, os.path.join(dirpath, fn), repo, findings)
    return findings


def main():
    ap = argparse.ArgumentParser(description="Absolute git-root paths in governed files (CRP-371)")
    ap.add_argument("--repo", action="append", help="limit to these repositories")
    ap.add_argument("--warn", action="store_true", help="report only, exit 0")
    ap.add_argument("--list", action="store_true", help="list every finding (file:line)")
    args = ap.parse_args()
    findings = scan(args.repo or (["(root)"] + all_repos()))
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
