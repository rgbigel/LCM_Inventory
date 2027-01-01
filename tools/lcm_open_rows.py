"""Module: tools/lcm_open_rows.py
Purpose: Open points of a completed item become rows of the running review table (CRP-536).
Path: LCM_Inventory/tools/lcm_open_rows.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 14:30:00

Implementation Choices (CRP-536): the open points are the "Open points:" text of the item's Walkthrough closing,
one row per part separated by ";"; "none" gives no row. The running table is the review table with a line
"Running table: yes" that is not closed. The column "From" names the item, so its documents open and the row stays
unfinished until it is decided. A point already in the table is not added again. Standard library only.

Usage: python -I lcm_open_rows.py --item CRP-n [CRP-m ...] [--root <git root>]
Exit codes: 0 = done (rows added or none), 1 = open points but no single running table.
"""

import argparse
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lcm_review_table as stepper  # noqa: E402

MARK = 'Running table: yes'


def bundles(item, root):
    number = int(re.sub(r'^(CRP|BUG)-', '', item.upper()))
    return sorted(root.glob('*/[dD]ocs/Proposals/{0:03d}_*'.format(number)))


def open_points(item, root):
    found = []
    for bundle in bundles(item, root):
        for walkthrough in bundle.glob('Walkthrough*.md'):
            text = walkthrough.read_text(encoding='utf-8-sig')
            closing = text[text.find('## Closing'):] if '## Closing' in text else ''
            match = re.search(r'Open points:\s*(.*?)(?:\n\s*\n|\n#|\Z)', closing, re.S)
            if match:
                for part in ' '.join(match.group(1).split()).split(';'):
                    part = part.strip().rstrip('.')
                    if part and not part.lower().startswith('none'):
                        found.append(part.replace('|', '/'))
    return found


def running_tables(root):
    found = []
    for path in root.glob('*/[dD]ocs/Proposals/*/Review Table*.md'):
        text = path.read_text(encoding='utf-8-sig')
        if re.search('(?m)^' + MARK, text) and 'Closed by the operator:' not in text:
            found.append(path)
    return found


def add_rows(path, rows):
    """Append (item, point) rows to the table; return how many were new."""
    table = stepper.Table(path)
    if 'From' not in table.header:
        table.header.insert(table.header.index('Decision'), 'From')
        for index, line in enumerate(table.lines):
            if line.startswith('|'):
                cells = stepper.cells(line)
                value = 'From' if 'Decision' in cells else ':--' if cells and cells[0].startswith(':') else ''
                cells.insert(len(table.header) - 2, value)
                table.lines[index] = '| ' + ' | '.join(cells) + ' |'
    known = {(table.row(n).get('From'), table.row(n).get('What')) for n in table.rows}
    last = max(table.rows.values())
    number = max(table.rows)
    added = 0
    for item, point in rows:
        if (item, point) in known:
            continue
        number, last, added = number + 1, last + 1, added + 1
        values = {'#': str(number), 'What': point, 'From': item}
        table.lines.insert(last, '| ' + ' | '.join(values.get(name, '') for name in table.header) + ' |')
    if added:
        table.save()
    return added


def main(argv=None):
    parser = argparse.ArgumentParser(description='Open points become rows of the running table (CRP-536).')
    parser.add_argument('--item', nargs='+', required=True)
    parser.add_argument('--root', default=str(stepper.WORKSPACE_ROOT))
    args = parser.parse_args(argv)
    root = Path(args.root)
    rows = [(item.upper(), point) for item in args.item for point in open_points(item, root)]
    if not rows:
        print('[OPEN ROWS] no open points')
        return 0
    tables = running_tables(root)
    if len(tables) != 1:
        print('[OPEN ROWS] {0} open point(s) not added: {1} running tables'.format(len(rows), len(tables)))
        return 1
    print('[OPEN ROWS] {0} row(s) added to {1}'.format(add_rows(tables[0], rows), tables[0].name))
    return 0


if __name__ == '__main__':
    sys.exit(main())
