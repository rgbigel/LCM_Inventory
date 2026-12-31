"""Stepper for review tables (CRP-518).

Module: tools/lcm_review_table.py
Purpose: Step through the undecided rows of a Markdown table with a "Decision" column, record one disposition per
    row (ranges, free text, waiting on a test), and close the table after showing what the decisions will do. The tool
    records decisions; it carries nothing out.
Path: LCM_Inventory/tools/lcm_review_table.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-31 22:30:00
Usage: lcm_review_table.py run|status --item <CRP-nnn> [-h]; lcm_review_table.py run|status --file <table.md>
Answers in run: y (suggestion) | yes (the choice Y) | a letter | y 3-7 | d 4 repoint the task | w (waits on a test) | n <row> | list | close | q
"""

import argparse
import datetime
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_CHOICES = {'D': 'do it', 'T': 'you test or act', 'C': 'carry into its own item', 'K': 'keep open', 'X': 'drop'}
WAITING = 'W'
DESTRUCTIVE = re.compile(r'(?i)\b(delete|remove|drop|withdraw|format|overwrite)')


def cells(line):
    return [c.strip() for c in line.strip().strip('|').split('|')]


class Table:
    """The first table of a file whose header has a "Decision" column; read anew for every step."""

    def __init__(self, path):
        self.path = Path(path)
        self.raw = self.path.read_bytes().decode('utf-8-sig')
        self.newline = '\r\n' if '\r\n' in self.raw else '\n'
        self.lines = self.raw.replace('\r\n', '\n').split('\n')
        self.header, self.rows = [], {}
        for index, line in enumerate(self.lines):
            if not line.startswith('|'):
                if self.header:
                    break
                continue
            row = cells(line)
            if not self.header:
                if 'Decision' in row:
                    self.header = row
                continue
            if row and row[0].isdigit():
                self.rows[int(row[0])] = index
        if not self.header:
            raise ValueError('no table with a Decision column: {0}'.format(path))

    def row(self, number):
        values = cells(self.lines[self.rows[number]])
        return dict(zip(self.header, values + [''] * (len(self.header) - len(values))))

    def choices(self, number):
        own = re.findall(r'\*\*([A-Z])\*\*\s*([^*]*?)(?:\s+-\s+|$)', self.row(number).get('Choices', ''))
        return {letter: text.strip() for letter, text in own} or DEFAULT_CHOICES

    def suggestion(self, number):
        row = self.row(number)
        return (row.get('Sugg.') or row.get('Sugg') or '').strip().upper()[:1]

    def undecided(self):
        return [n for n in sorted(self.rows) if not self.row(n)['Decision']]

    def decide(self, number, letter, note=''):
        allowed = self.choices(number)
        if letter == 'Y':  # y always takes the suggestion; "yes" picks a choice Y
            letter = self.suggestion(number)
        elif letter == 'YES':
            letter = 'Y'
        if letter != WAITING and letter not in allowed:
            raise ValueError('row {0}: {1} is not one of {2}'.format(number, letter or '(none)', ', '.join(allowed)))
        values = cells(self.lines[self.rows[number]])
        values += [''] * (len(self.header) - len(values))
        text = letter if not note else '{0}: {1}'.format(letter, note.replace('|', '/'))
        values[self.header.index('Decision')] = text
        self.lines[self.rows[number]] = '| ' + ' | '.join(values) + ' |'
        self.save()

    def save(self):
        self.path.write_bytes(self.newline.join(self.lines).encode('utf-8'))

    def plan(self):
        """What closing will hand over, by decision; rows that delete something are marked."""
        found = []
        for number in sorted(self.rows):
            row = self.row(number)
            decision = row['Decision']
            if decision[:1] not in ('D', 'C', 'H', 'X'):
                continue
            text = ' '.join(row.get(c, '') for c in ('Open point', 'What', 'Question', 'Suggestion', 'Name'))
            mark = '  <- deletes or removes' if DESTRUCTIVE.search(text + ' ' + decision) else ''
            found.append('{0}  row {1}: {2}{3}'.format(decision[:1], number, text.strip()[:100], mark))
        return found

    def close(self, stamp):
        if not any(line.startswith('Closed by the operator:') for line in self.lines):
            while self.lines and not self.lines[-1].strip():
                self.lines.pop()
            self.lines += ['', 'Closed by the operator: ' + stamp, '']
            self.save()


def parse_answer(text, current):
    """(letter, rows, note) of an answer such as "y", "k 3-7" or "d 4 repoint the task"."""
    match = re.match(r'^\s*(yes\b|[a-zA-Z])(?:\s+(\d+)(?:\s*-\s*(\d+))?)?\s*(.*)$', text)
    if not match:
        return None
    first = int(match.group(2)) if match.group(2) else current
    last = int(match.group(3)) if match.group(3) else first
    return match.group(1).upper(), list(range(first, last + 1)), match.group(4).strip()


def show(table, number):
    row = table.row(number)
    print('\nRow {0} of {1}  ({2} undecided)'.format(number, len(table.rows), len(table.undecided())))
    for name, value in row.items():
        if value and name not in ('#', 'Decision', 'Sugg.', 'Sugg', 'Choices'):
            print('  {0}: {1}'.format(name, value))
    for letter, text in table.choices(number).items():
        print('    {0}  {1}{2}'.format(letter, text, '   (suggested)' if letter == table.suggestion(number) else ''))


def run(path, ask=input):
    jump = None
    while True:
        table = Table(path)  # re-read: the operator may edit the file meanwhile
        open_rows = table.undecided()
        current = jump if jump in table.rows else (open_rows[0] if open_rows else None)
        if current is None:
            print('\nAll rows have a decision. "close" closes the table, "n <row>" changes one, "q" leaves.')
        else:
            show(table, current)
        answer = ask('> ').strip()
        word = answer.lower()
        jump = None
        if word == 'q':
            return 0
        if word == 'list':
            for number in sorted(table.rows):
                print('  {0:>3} {1:<10} {2}'.format(number, table.row(number)['Decision'] or '-',
                                                    ' | '.join(list(table.row(number).values())[1:3])[:110]))
            jump = current
        elif re.match(r'^n\s+\d+$', word):
            jump = int(word.split()[1])
        elif word == 'close':
            if open_rows:
                print('Not closed: rows {0} have no decision.'.format(', '.join(map(str, open_rows))))
                continue
            print('\nClosing hands over:')
            print('\n'.join('  ' + line for line in table.plan()) or '  nothing to do')
            if ask('Close? (yes) > ').strip().lower() == 'yes':
                table.close(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
                print('Closed. Ask your AI host to carry out the closed table: {0}'.format(path))
                return 0
        else:
            parsed = parse_answer(answer, current)
            if not parsed or parsed[1][0] is None:
                print('Not understood.')
                continue
            letter, numbers, note = parsed
            for number in [n for n in numbers if n in table.rows]:
                try:
                    Table(path).decide(number, letter, note)
                except ValueError as error:
                    print(error)
                    jump = number
                    break


def find_table(item, root=WORKSPACE_ROOT):
    """The review table of an item: the newest file with a Decision column in its bundle."""
    number = int(re.sub(r'^(CRP|BUG)-', '', item.strip(), flags=re.IGNORECASE))
    found = []
    for bundle in root.glob('*/[dD]ocs/Proposals/{0:03d}_*'.format(number)):
        for document in bundle.glob('*.md'):
            if re.search(r'(?m)^\|.*\|\s*Decision\s*\|', document.read_text(encoding='utf-8-sig', errors='replace')):
                found.append(document)
    if not found:
        raise ValueError('{0} has no review table (a table with a Decision column)'.format(item))
    return max(found, key=lambda p: p.stat().st_mtime)


def main(argv):
    parser = argparse.ArgumentParser(description='Stepper for review tables (CRP-518).')
    parser.add_argument('action', choices=['run', 'status'])
    parser.add_argument('--item', default='')
    parser.add_argument('--file', default='')
    args = parser.parse_args(argv)
    try:
        path = Path(args.file) if args.file else find_table(args.item)
        table = Table(path)
    except (ValueError, OSError) as error:
        print('[REVIEW TABLE] {0}'.format(error))
        return 1
    print('Review table: {0}'.format(path))
    if args.action == 'status':
        print('rows {0}, undecided {1}'.format(len(table.rows), len(table.undecided())))
        return 0
    return run(path)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
