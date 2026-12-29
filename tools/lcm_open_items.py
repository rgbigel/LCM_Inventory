"""Find open items left behind in proposal bundles (BUG-393).

Module: LCM_Inventory/tools/lcm_open_items.py
Purpose: Sweep the bundles of closed ledger items for open items without a carry-over pointer, and check one item
    before verified / COMPLETE (completion gate: open items must be passed on).
Path: LCM_Inventory/tools/lcm_open_items.py
Authors: Rolf, Claude
Version: 10.8.5
Date: 2026-12-22 00:00:00

Implementation Choices (BUG-393):
    - An open item is (a) every list entry below a heading whose name (after its numbering) begins with "Open Item(s)"
      in any bundle document (a title such as "... - Open Items Left Behind" is no such heading), or
      (b) a line that starts with "Not done", "Follow-up", "Still open", "TODO" or "Open item", or that contains
      "can follow" outside double quotes. Line-start anchoring and the quote exclusion keep problem descriptions that
      merely quote such words out.
    - An open item is passed on when its entry (the line and its indented continuation lines) names another item
      with an explicit carry phrase ('carried into CRP-nnn', 'moved to BUG-nnn', '-> CRP-nnn') or carries the marker
      DONE or DROPPED (upper case). A bare ID mention ('found in CRP-394') is provenance, not a pointer; a pointer stays
      valid after its owner completes, because the owner's own completion gate passes the item on again.
    - The ledger is read read-only (proposals.db, table proposals: id, crp_id, state, bundle_dir); bundles are read
      from disk (RULE-LCM-020 Mode 1); pushed bundles that are no longer on disk are skipped.

    Implementation Choices (CRP-434): a subsystem keeps its own proposal store (RULE-SUB-008, e.g.
    SystemConfiguration/docs/Proposals); the bundle of an item is looked up in LCM_Inventory/docs/Proposals first,
    then in every <repository>/docs/Proposals below the git root (ledger IDs are unique across repositories).

Caveats:
    - A wording outside the patterns is not recognized; the sweep is a safety net, the rule (open items only in
      Specification / Implementation Plan "Open Items" sections) stays the primary practice.
"""

from __future__ import annotations

import argparse
import re
import sqlite3
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY = Path(__file__).resolve().parent.parent
DB_PATH = INVENTORY / 'data' / 'proposals' / 'proposals.db'
CLOSED_STATES = ('completed', 'pushed', 'superseded', 'withdrawn', 'rejected')

HEADING = re.compile(r'^(#{1,6})\s+(.*)$')
OPEN_HEADING = re.compile(r'^(?:\d+(?:\.\d+)*\.?\s+)?open\s+items?\b', re.IGNORECASE)
LIST_ENTRY = re.compile(r'^(\s*)(?:[-*+]|\d+[.)])\s+(.*)$')
LINE_START = re.compile(r'^\s*(?:[-*+]|\d+[.)]|\|)?\s*(?:\*\*)?(not done|follow-up|still open|todo|open item)\b', re.IGNORECASE)
CAN_FOLLOW = re.compile(r'\bcan follow\b', re.IGNORECASE)
QUOTED = re.compile(r'"[^"]*"')
MARKER = re.compile(r'\b(?:DONE|DROPPED)\b')
CARRY = re.compile(r'(?:carried|moved|passed on|->)\D{0,40}\b((?:CRP|BUG|COH)-\d{3})\b', re.IGNORECASE)


def load_items(db_path: Path) -> list[dict]:
    """Return the ledger rows needed for the sweep."""
    con = sqlite3.connect('file:{0}?mode=ro'.format(db_path.as_posix()), uri=True)
    try:
        rows = con.execute('select id, crp_id, state, bundle_dir from proposals').fetchall()
    finally:
        con.close()
    return [{'id': r[0], 'crp_id': r[1] or '', 'state': (r[2] or '').lower(), 'bundle_dir': r[3] or ''} for r in rows]


def entry_text(lines: list[str], index: int) -> str:
    """Return the entry starting at index plus its indented continuation lines."""
    first = lines[index]
    indent = len(first) - len(first.lstrip())
    parts = [first]
    for nxt in lines[index + 1:]:
        if not nxt.strip() or HEADING.match(nxt) or LIST_ENTRY.match(nxt) and (len(nxt) - len(nxt.lstrip())) <= indent:
            break
        if (len(nxt) - len(nxt.lstrip())) <= indent:
            break
        parts.append(nxt)
    return ' '.join(p.strip() for p in parts)


def is_passed_on(text: str, own_id: str) -> bool:
    """True when the entry carries DONE / DROPPED or an explicit carry pointer to another item."""
    if MARKER.search(text):
        return True
    return any(found != own_id for found in CARRY.findall(text))


def scan_document(path: Path, own_id: str) -> list[tuple[int, str]]:
    """Return (line number, text) of every open item in a document that is not passed on."""
    lines = path.read_text(encoding='utf-8', errors='replace').splitlines()
    findings: list[tuple[int, str]] = []
    open_level = 0
    in_fence = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith('```'):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        heading = HEADING.match(line)
        if heading:
            level = len(heading.group(1))
            if open_level and level <= open_level:
                open_level = 0
            if OPEN_HEADING.search(heading.group(2)):
                open_level = level
            continue
        entry = LIST_ENTRY.match(line)
        candidate = False
        if open_level and entry and (len(line) - len(line.lstrip())) == 0:
            candidate = True
        elif LINE_START.match(line) or CAN_FOLLOW.search(QUOTED.sub('', line)):
            candidate = True
        if not candidate:
            continue
        text = entry_text(lines, index)
        if not is_passed_on(text, own_id):
            findings.append((index + 1, text))
    return findings


def scan_item(item: dict) -> list[tuple[str, int, str]]:
    """Return the unpointed open items of one ledger item (document name, line, text)."""
    bundle = INVENTORY / item['bundle_dir'] if item['bundle_dir'] else None
    if bundle is not None and not bundle.is_dir():  # CRP-434: subsystem proposal stores
        found = [d for d in sorted(INVENTORY.parent.glob('*/' + item['bundle_dir'])) if d.is_dir()]
        bundle = found[0] if found else None
    if bundle is None or not bundle.is_dir():
        return []
    results = []
    for doc in sorted(bundle.glob('*.md')):
        for number, text in scan_document(doc, item['crp_id']):
            results.append((doc.name, number, text))
    return results


def cmd_sweep(items: list[dict]) -> int:
    """Report unpointed open items in the bundles of closed items."""
    total = 0
    for item in sorted(items, key=lambda i: int(i['id'])):
        if item['state'] not in CLOSED_STATES:
            continue
        for doc, number, text in scan_item(item):
            total += 1
            print('{0} ({1}) {2}:{3}: {4}'.format(item['crp_id'], item['state'], doc, number, text[:160]))
    print('[SUMMARY] {0} open item(s) without pointer in closed bundles.'.format(total))
    return 1 if total else 0


def cmd_check(items: list[dict], target: str) -> int:
    """Completion gate for one item: exit 1 while an open item is not passed on."""
    wanted = target.upper()
    match = [i for i in items if i['crp_id'].upper() == wanted or str(i['id']) == target.lstrip('#')]
    if len(match) != 1:
        print('[ERROR] {0} does not resolve to exactly one ledger item.'.format(target))
        return 2
    item = match[0]
    findings = scan_item(item)
    for doc, number, text in findings:
        print('[OPEN ITEM] {0} {1}:{2}: {3}'.format(item['crp_id'], doc, number, text[:200]))
    if findings:
        print('{0}: {1} open item(s) not passed on. Carry each into a live item (name its ID), or mark it DONE '
              'or DROPPED (operator decision).'.format(item['crp_id'], len(findings)))
        return 1
    print('{0}: every open item is passed on.'.format(item['crp_id']))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description='Open items left behind in proposal bundles (BUG-393).')
    sub = parser.add_subparsers(dest='command', required=True)
    sub.add_parser('sweep', help='list unpointed open items in the bundles of closed items (exit 1 when any)')
    check = sub.add_parser('check', help='completion gate for one item (exit 1 while an open item is not passed on)')
    check.add_argument('item', help='CRP-nnn, BUG-nnn or the number')
    parser.add_argument('--db-path', type=Path, default=DB_PATH)
    args = parser.parse_args()
    items = load_items(args.db_path)
    if args.command == 'sweep':
        return cmd_sweep(items)
    return cmd_check(items, args.item)


if __name__ == '__main__':
    sys.exit(main())
