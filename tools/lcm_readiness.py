#!/usr/bin/env python3
"""
Module: tools/lcm_readiness.py
Purpose: Readiness of an item for a forward state transition (BUG-467): bundle documents, documentation gate and rule
         checks. One check for every entry point (lifecycle module, Complete-Review, Status Control).
Path: LCM_Inventory/tools/lcm_readiness.py
Authors: Rolf, Claude
Version: 11.0.1
Date: 2026-12-29 18:45:17
Implementation Choices (BUG-467, operator 2026-12-27: all forward transitions require the rules checked, including
docs): documentation gate and rule checks run over the governed repositories with uncommitted changes, for every
forward transition; the Specification must exist; Implementation Plan and Walkthrough must be written from verified on
(at the start of the work they cannot be).
Usage: lcm_readiness.py --to <state> --item <ID>=<bundle folder> [--item ...] [-h]; exit 1 = not ready
"""

import argparse
import contextlib
import glob
import io
import os
import re
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
TOOLS = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, TOOLS)  # RULE-PY-007: sibling helpers also under -I
import lcm_doc_check  # noqa: E402

WORKSPACE = os.path.dirname(os.path.dirname(TOOLS))
FORWARD = ('in_progress', 'verified', 'in_review', 'completed')
PLACEHOLDER = re.compile(r'(?m)^Not written yet:')
GATE0_TEMPLATE = 'Define the observable completed state this proposal will achieve.'


def bundle_problems(item, bundle, to_state):
    names = [os.path.basename(p) for p in glob.glob(os.path.join(glob.escape(bundle), '*.md'))]
    found = []
    if not any(n.startswith('Specification') for n in names):
        found.append(item + ': no Specification')
    if to_state == 'in_progress':
        for name in [n for n in names if n.startswith('Specification')]:  # CRP-511 G11: no work on an empty Gate 0
            with open(os.path.join(bundle, name), encoding='utf-8', errors='replace') as handle:
                if GATE0_TEMPLATE in handle.read():
                    found.append(item + ': the Gate 0 Contract still holds the template text')
        return found
    for name in names:
        if re.match(r'(Implementation[ _]Plan|Walkthrough)', name):
            with open(os.path.join(bundle, name), encoding='utf-8', errors='replace') as handle:
                if PLACEHOLDER.search(handle.read()):
                    found.append(item + ': ' + name + ' is not written')
    return found


def changed_repositories():
    repos = []
    for name in lcm_doc_check.GOVERNED:
        path = lcm_doc_check.repo_path(name)
        if (path / '.git').exists() and lcm_doc_check.changed_paths(name):
            repos.append(name)
    return repos


def documentation_problems(repos, items):
    output = io.StringIO()
    with contextlib.redirect_stdout(output):
        code = lcm_doc_check.gate(repos, items)
    return [line for line in output.getvalue().splitlines() if line.startswith('[DOC-GATE]')] if code else []


def rule_problems(repos):
    found = []
    for name in repos:
        done = subprocess.run([sys.executable, '-I', os.path.join(TOOLS, 'lcm_rule_checks.py'), '--repo',
                               str(lcm_doc_check.repo_path(name))], capture_output=True, encoding='utf-8',
                              errors='replace', stdin=subprocess.DEVNULL)
        if done.returncode:
            fails = [line.strip() for line in done.stdout.splitlines() if 'FAIL' in line]
            found.append('{0}: rule checks failed: {1}'.format(name, '; '.join(fails[:5]) or done.stderr.strip()[-300:]))
    return found


def problems(items, to_state, rules=True, repos=None):
    """Reasons why the items ({ID: bundle folder}) are not ready for to_state; empty = ready."""
    if to_state not in FORWARD:
        return []
    found = [p for item, bundle in items.items() for p in bundle_problems(item, bundle, to_state)]
    repos = changed_repositories() if repos is None else repos
    found += documentation_problems(repos, list(items)) if repos else []
    return found + (rule_problems(repos) if rules else [])


def main(argv):
    parser = argparse.ArgumentParser(description='Readiness for a forward state transition (BUG-467).')
    parser.add_argument('--to', required=True, choices=FORWARD)
    parser.add_argument('--item', action='append', required=True, help='<ID>=<bundle folder>')
    args = parser.parse_args(argv)
    found = problems(dict(i.split('=', 1) for i in args.item), args.to)
    print('\n'.join(found))
    return 1 if found else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
