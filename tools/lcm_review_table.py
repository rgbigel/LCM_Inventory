"""Stepper for review tables (CRP-518).

Module: tools/lcm_review_table.py
Purpose: The tool behind "step <ID>" in the chat: show the next undecided row of a Markdown table with a "Decision"
    column, check and record an answer, and show what closing hands over. It records decisions; it carries nothing out.
Path: LCM_Inventory/tools/lcm_review_table.py
Authors: Rolf, Claude
Version: 11.0.1
Date: 2027-01-01 09:48:10
Usage: lcm_review_table.py start|next|status|show --item <CRP-nnn> | --file <table.md>
       lcm_review_table.py answer "<answer>" --item <CRP-nnn>
Answers: y (suggestion) | yes (the choice Y) | a letter | y 3-7 | d 4 note | w | n <row> | list | close | close yes
"""

import argparse
import ctypes
import datetime
import re
import sqlite3
import subprocess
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
        legend = next((line for line in self.lines if line.startswith('Dispositions:')), '')
        for source in (self.row(number).get('Choices', ''), legend):  # the row first, then the table's legend
            found = re.findall(r'\*\*([A-Z])\*\*\s*([^*]*?)(?=\s+-\s+|$)', source)
            if found:
                return {letter: text.strip().rstrip('.') for letter, text in found}
        return DEFAULT_CHOICES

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
        self.set_decision(number, letter if not note else '{0}: {1}'.format(letter, note.replace('|', '/')))

    def set_decision(self, number, text):
        values = cells(self.lines[self.rows[number]])
        values += [''] * (len(self.header) - len(values))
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
            if decision[:1] not in ('D', 'C', 'H', 'X', 'U', 'A', 'L'):
                continue
            text = ' '.join(row.get(c, '') for c in ('Open point', 'What', 'Question', 'Suggestion', 'Name'))
            mark = '  <- deletes or removes' if DESTRUCTIVE.search(text + ' ' + decision) else ''
            found.append('{0}  row {1}: {2}{3}'.format(decision[:1], number, text.strip()[:100], mark))
        return found

    def is_closed(self):
        return any(line.startswith('Closed by the operator:') for line in self.lines)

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


def completed_items(root=WORKSPACE_ROOT):
    """{item number: completion day} of completed and pushed items, from the ledger; empty when it cannot be read."""
    ledger = root / 'LCM_Inventory' / 'data' / 'proposals' / 'proposals.db'
    if not ledger.is_file():
        return {}
    connection = sqlite3.connect('file:{0}?mode=ro'.format(ledger.as_posix()), uri=True)
    try:
        return {row[0]: str(row[1] or '')[:10] for row in connection.execute(
            "SELECT id, completed_at FROM proposals WHERE state IN ('completed', 'pushed')")}
    finally:
        connection.close()


def item_states(root=WORKSPACE_ROOT):
    """{item number: ledger state} of all items; empty when the ledger cannot be read."""
    ledger = root / 'LCM_Inventory' / 'data' / 'proposals' / 'proposals.db'
    if not ledger.is_file():
        return {}
    connection = sqlite3.connect('file:{0}?mode=ro'.format(ledger.as_posix()), uri=True)
    try:
        return {row[0]: str(row[1]) for row in connection.execute('SELECT id, state FROM proposals')}
    finally:
        connection.close()


def state_of(row, states):
    match = re.search(r'(\d{3,})', row.get('Item') or '')
    return states.get(int(match.group(1)), '') if match else ''


def refresh_states(path, states):
    """Write the current ledger state into the table's "State" column, where it has one (CRP-529)."""
    table = Table(path)
    if 'State' not in table.header:
        return
    changed = False
    for number in sorted(table.rows):
        row = table.row(number)
        state = state_of(row, states)
        if state and row['State'] != state:
            values = cells(table.lines[table.rows[number]])
            values += [''] * (len(table.header) - len(values))
            values[table.header.index('State')] = state
            table.lines[table.rows[number]] = '| ' + ' | '.join(values) + ' |'
            changed = True
    if changed:
        table.save()


def mark_done(path, finished):
    """A row decided D whose item is completed says so, and closing no longer hands it over."""
    marked = []
    table = Table(path)
    for number in sorted(table.rows):
        row = table.row(number)
        match = re.search(r'(\d{3,})', row.get('Item') or '')
        if row['Decision'][:1] == 'D' and not row['Decision'].startswith('done') and match and int(match.group(1)) in finished:
            day = finished[int(match.group(1))]
            table.set_decision(number, 'done: completed {0}'.format(day).strip())
            marked.append(number)
    return marked


def describe(table, number):
    row = table.row(number)
    lines = ['Row {0} of {1} ({2} undecided)'.format(number, len(table.rows), len(table.undecided()))]
    lines += ['  {0}: {1}'.format(name, value) for name, value in row.items()
              if value and name not in ('#', 'Decision', 'Sugg.', 'Sugg', 'Choices', 'State')]
    state = state_of(row, item_states()) or row.get('State', '')
    lines += ['  State: ' + state] if state else []
    lines += ['    {0}  {1}{2}'.format(letter, text, '   (suggested)' if letter == table.suggestion(number) else '')
              for letter, text in table.choices(number).items()]
    return lines


def following(path):
    """The next undecided row, or what can be done when none is left."""
    table = Table(path)
    open_rows = table.undecided()
    if open_rows:
        return describe(table, open_rows[0])
    return ['All rows have a decision. "close" shows what is handed over; "n <row>" shows one again.']


def respond(path, text):
    """One answer given in the chat: record it and return the lines to show. The file is read anew."""
    table = Table(path)
    word = text.strip().lower()
    open_rows = table.undecided()
    now = re.match(r'^do\s+(?:crp-|bug-)?(\d{3,})$', word)
    if now:  # work on this one item at once: decided D, the stepping waits until it is completed
        for number in sorted(table.rows):
            row = table.row(number)
            if re.search(r'(?<!\d)0*{0}(?!\d)'.format(int(now.group(1))), row.get('Item') or row.get('From') or ''):
                table.decide(number, 'D')
                return ['Row {0}: D, worked on now; "next" continues after it is completed.'.format(number)]
        return ['No row is about item {0}.'.format(now.group(1))]
    if word == 'list':
        states = item_states()
        return ['{0:>3} {1:<10} {2:<12} {3}'.format(n, table.row(n)['Decision'] or '-', state_of(table.row(n), states),
                                            ' | '.join(list(table.row(n).values())[1:3])[:110]) for n in sorted(table.rows)]
    if re.match(r'^n\s+\d+$', word):
        number = int(word.split()[1])
        return describe(table, number) if number in table.rows else ['No row {0}.'.format(number)]
    if word in ('close', 'close yes'):
        if open_rows:
            return ['Not closed: rows {0} have no decision.'.format(', '.join(map(str, open_rows)))]
        if word == 'close':
            return ['Closing hands over:'] + (['  ' + line for line in table.plan()] or ['  nothing to do']) + [
                '"close yes" closes the table.']
        table.close(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        return ['Closed: {0}'.format(path)]
    parsed = parse_answer(text, open_rows[0] if open_rows else None)
    if not parsed or parsed[1][0] is None:
        return ['Not understood: ' + text] + following(path)
    letter, numbers, note = parsed
    said = []
    for number in [n for n in numbers if n in table.rows]:
        try:
            current = Table(path)
            current.decide(number, letter, note)
            said.append('Row {0}: {1}'.format(number, current.row(number)['Decision']))
        except ValueError as error:
            return said + [str(error)] + describe(Table(path), number)
    return said + following(path)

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


def row_documents(table, number, root=WORKSPACE_ROOT):
    """The documents of the item a row is about (column Item, else From), in the order they are read."""
    row = table.row(number)
    named = root / row['File'] if row.get('File') else None  # CRP-529: a reference row
    if named and named.is_file():
        return [named]
    match = re.search(r'(\d{3,})', row.get('Item') or row.get('From') or '')
    if not match:
        return []
    for bundle in sorted(root.glob('*/[dD]ocs/Proposals/{0:03d}_*'.format(int(match.group(1))))):
        found = [p for kind in ('Specification', 'Implementation', 'Walkthrough') for p in sorted(bundle.glob(kind + '*.md'))]
        if found:
            return found
    return []


def open_preview(paths, by_folder=False):
    """Show files in the preview window; a failure is said, the stepping goes on."""
    opener = WORKSPACE_ROOT / 'SystemConfiguration' / 'tools' / 'Open-InIdePreview.ps1'
    command = ['pwsh', '-NoProfile', '-File', str(opener)] + (['-ByFolder'] if by_folder else []) + [str(p) for p in paths]
    return subprocess.run(command, check=False).returncode


def is_preview_of(title, folders):
    """A preview window of one of these folders (title: "LCM Preview - <folder> - <file>")."""
    return any(title.startswith('LCM Preview - {0} - '.format(folder)) for folder in folders)


def close_previews(folders):
    """Ask the preview windows of these folders to close (operator 2026-12-31: close what stepping opened)."""
    user32 = ctypes.windll.user32
    found = []

    def visit(handle, _):
        title = ctypes.create_unicode_buffer(400)
        user32.GetWindowTextW(handle, title, 400)
        if user32.IsWindowVisible(handle) and is_preview_of(title.value, folders):
            found.append(handle)
        return True

    user32.EnumWindows(ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)(visit), 0)
    for handle in found:
        user32.PostMessageW(ctypes.c_void_p(handle), 0x0010, 0, 0)  # WM_CLOSE
    return len(found)


def item_folder(table, number):
    documents = row_documents(table, number)
    return documents[0].parent.name if documents else None


def open_row(path):
    """Open the item of the next undecided row."""
    table = Table(path)
    for number in table.undecided()[:1]:
        documents = row_documents(table, number)
        if documents and open_preview(documents, True) == 0:
            print('(opened the documents of row {0})'.format(number))
        else:
            print('(row {0} has no documents to open)'.format(number))


def main(argv):
    parser = argparse.ArgumentParser(description='Review tables stepped through in the chat (CRP-518, CRP-525).')
    parser.add_argument('action', choices=['start', 'next', 'answer', 'status', 'show'])
    parser.add_argument('text', nargs='?', default='', help='for answer: y, "k 5-9", "d 3 note", list, "n 7", close')
    parser.add_argument('--item', default='')
    parser.add_argument('--file', default='')
    args = parser.parse_args(argv)
    try:
        path = Path(args.file) if args.file else find_table(args.item)
        table = Table(path)
    except (ValueError, OSError) as error:
        print('[REVIEW TABLE] {0}'.format(error))
        return 1
    for number in mark_done(path, completed_items()):  # work done since the last step
        print('Row {0}: done, its item is completed.'.format(number))
    refresh_states(path, item_states())
    table = Table(path)
    if args.action == 'status':
        print('{0}\nrows {1}, undecided {2}'.format(path, len(table.rows), len(table.undecided())))
    elif args.action == 'show':  # the ShowCM button: the table in the preview window
        return open_preview([path])
    else:
        before = table.undecided()[:1]
        if args.action == 'start':  # the table first, then the item of the row in question
            open_preview([path])
        item = item_folder(table, before[0]) if before else None
        print('\n'.join(respond(path, args.text) if args.action == 'answer' else following(path)))
        immediate = bool(re.match(r'(?i)^\s*do\s+(crp-|bug-)?\d', args.text))  # its window stays
        moved = args.action == 'answer' and not immediate and Table(path).undecided()[:1] != before
        if moved and item and item != path.parent.name:
            close_previews([item])  # the decided row's item
        if args.text.strip().lower() == 'close yes' and Table(path).is_closed():
            close_previews([path.parent.name] + ([item] if item else []))
        elif args.action in ('start', 'next') or moved:
            open_row(path)
    return 0

if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
