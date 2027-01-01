"""Module: tools/lcm_review_page.py
Purpose: The data of the review table display and its three actions: mark rows, open documents, ask the AI (CRP-532).
Path: LCM_Inventory/tools/lcm_review_page.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 12:30:00

Implementation Choices (CRP-532 prototype): the Markdown table stays the only record and is read anew for every call,
written through lcm_review_table.Table. "do" records D on the row and leaves a request file that the waiting command
of the AI (lcm_review_wait.py) takes; without a listening AI it is refused. There is no accept, publish or delete.
"""

import datetime
import importlib.util
import json
import subprocess
import re
import sqlite3
import subprocess
from pathlib import Path

import lcm_review_table as stepper
from lcm_review_wait import folder_of

ITEM_RE = re.compile(r'^(CRP|BUG)-\d{1,6}$')
BEAT_LIMIT = 10  # seconds without a look of the waiting command: no AI listens


class Refused(Exception):
    """Nothing was changed."""


def table_of(item, root):
    if not ITEM_RE.match(str(item or '').upper()):
        raise Refused('name the item of the table, such as CRP-516')
    try:
        return stepper.Table(stepper.find_table(str(item).upper(), root))
    except (ValueError, OSError) as error:
        raise Refused(str(error))


def listening(root, now=None):
    try:
        beat = json.loads((folder_of(root) / 'listening.json').read_text(encoding='utf-8'))
        seen = datetime.datetime.strptime(beat['seen'], '%Y-%m-%d %H:%M:%S')
    except (OSError, ValueError, KeyError):
        return False
    return ((now or datetime.datetime.now()) - seen).total_seconds() <= BEAT_LIMIT


def requests_of(item, root):
    """The requests of one item with their state: waiting, taken or done with the AI's answer."""
    found = []
    folder = folder_of(root)
    for path in sorted(folder.glob('page-*')) if folder.is_dir() else []:
        if path.suffix not in ('.json', '.taken'):
            continue
        try:
            request = json.loads(path.read_text(encoding='utf-8'))
        except (OSError, ValueError):
            continue
        if request.get('item') != item:
            continue
        result = path.with_suffix('.result')
        request['status'] = 'waiting' if path.suffix == '.json' else 'taken'
        if result.is_file():
            request.update(status='answered', answer=result.read_text(encoding='utf-8').strip())
        found.append(request)
    return found[-10:]


def raise_window(title):
    """Bring the window to the front through the DO daemon: a background service may not do that itself."""
    spec = importlib.util.spec_from_file_location('window_zone', Path(__file__).with_name('Set-LcmWindowZone.py'))
    zone = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(zone)
    return zone.activate(title)


def own_table(row, row_state, current, root):
    """{item, decided, total} of the review table of the row's item, while that item is open; else None."""
    item = str(row.get('Item') or '').upper()
    if item == current or not ITEM_RE.match(item) or row_state in ('completed', 'pushed', 'withdrawn'):
        return None
    try:
        table = table_of(item, root)
    except Refused:
        return None
    return {'item': item, 'total': len(table.rows), 'decided': len(table.rows) - len(table.undecided())}


def repositories(text, root):
    """The repositories an item or cohort affects, as far as the ledger and the specification tell."""
    match = re.search(r'(CRP|BUG|COH)-(\d+)', str(text or ''))
    ledger = root / 'LCM_Inventory' / 'data' / 'proposals' / 'proposals.db'
    if not match:
        return []
    number, found = int(match.group(2)), []
    if ledger.is_file():
        connection = sqlite3.connect('file:{0}?mode=ro'.format(ledger.as_posix()), uri=True)
        try:
            for query in ('SELECT origin_repo FROM proposals WHERE id = ?',
                          'SELECT repository FROM review_obligations WHERE proposal_id = ?'):
                found += [row[0] for row in connection.execute(query, (number,))]
        finally:
            connection.close()
    for bundle in root.glob('*/[dD]ocs/Proposals/{0:03d}_*'.format(number)):
        for specification in bundle.glob('Specification*.md'):
            for line in specification.read_text(encoding='utf-8-sig', errors='replace').splitlines():
                named = re.match(r'(?:Scope|Affected-Repos):\s*(.+)', line)
                if named:
                    found += re.split(r'[,;]\s*', named.group(1).strip())
    known = []
    for name in found:
        name = str(name or '').strip()
        if name and name not in known and ((root / name).is_dir() or name == root.name):
            known.append(name)
    return known


# CRP-537: the column "Line" holds the marks P, H and B, each on or off by itself; they never touch a decision.
LINE_CHOICES = {'P': 'publish', 'H': 'hide the line', 'B': 'bypass'}


def work_list(row):
    """A row about a file, not about an item or an open point."""
    return bool(row.get('File')) and not row.get('Item') and not row.get('From')


def tool_workspace(root):
    import lcm_tool_actions as actions
    space = actions.Workspace(root)
    found = []
    read = space.system
    space.system = lambda: found or found.extend(read()) or found  # tasks and registry are read once
    return space


def drop_documented(root, file):
    """Remove the table rows of an archived tool from the inventory implementation document."""
    path = root / 'LCM_Inventory' / 'docs' / 'Implementation.md'
    if not path.is_file():
        return
    mark = '`' + file.split('/', 1)[-1] + '`'
    lines = path.read_bytes().split(b'\n')
    kept = [line for line in lines if not (line.startswith(b'|') and mark.encode() in line)]
    if len(kept) != len(lines):
        path.write_bytes(b'\n'.join(kept))


def restore_documented(root, file):
    """Put the table rows of a restored tool back, taken from the last revision of the document that has them."""
    inventory = root / 'LCM_Inventory'
    path = inventory / 'docs' / 'Implementation.md'
    if not path.is_file():
        return False
    mark = ('`' + file.split('/', 1)[-1] + '`').encode()
    raw = path.read_bytes()
    end = b'\r\n' if b'\r\n' in raw else b'\n'
    now = raw.split(end)
    if any(line.startswith(b'|') and mark in line for line in now):
        return True

    def git(*arguments):
        return subprocess.run(['git', '-C', str(inventory)] + list(arguments), capture_output=True, check=False).stdout

    for revision in git('log', '--format=%H', '-n', '200', '--', 'docs/Implementation.md').decode().split():
        old = git('show', revision + ':docs/Implementation.md').replace(b'\r\n', b'\n').split(b'\n')
        found = [i for i, line in enumerate(old) if line.startswith(b'|') and mark in line]
        if not found:
            continue
        for index in found:
            for before in reversed(old[:index]):  # after the nearest earlier line that is still there
                if before.strip() and before in now:
                    now.insert(now.index(before) + 1, old[index])
                    break
        path.write_bytes(end.join(now))
        return True
    return False


def unarchive_row(table, number, root):
    """Bring back the tool of a row that reads "done: archived"; the row then reads "done: kept"."""
    import lcm_tool_actions as actions
    row = table.row(number)
    if not work_list(row) or row['Decision'] != 'done: archived':
        raise Refused('only a row about an archived tool can be unarchived')
    try:
        actions.unarchive(tool_workspace(root), {'relativePath': row['File']})
    except actions.Refused as error:
        raise Refused(str(error))
    documented = restore_documented(root, row['File'])
    table.set_decision(number, 'done: kept')
    return {'message': 'Restored {0}{1}.'.format(
        row['File'], '' if documented else '; no documentation row was found to restore')}


def settle(table, chosen, root):
    """Carry out work list rows: K is settled; X archives the tool unless code or a system entry names it."""
    import lcm_tool_actions as actions
    said, space, archived = [], None, 0
    for number, row in chosen:
        if row['Decision'].startswith('K'):
            table.set_decision(number, 'done: kept')
            continue
        space = space or tool_workspace(root)
        try:
            request = {'relativePath': row['File'], 'force': True}
            named = [r for r in actions.references(space, space.entry(request)) if not r['where'].endswith('.md')]
            if named:
                said.append('row {0} stays: named by {1}'.format(number, ', '.join(sorted({r['where'] for r in named}))))
                continue
            build, space.build = space.build, lambda: None
            try:
                actions.archive(space, request)
            finally:
                space.build = build
        except actions.Refused as error:
            said.append('row {0} stays: {1}'.format(number, error))
            continue
        archived += 1
        drop_documented(root, row['File'])
        table.set_decision(number, 'done: archived')
    if archived:
        space.build()  # once for all: trampolines and catalog
    return said


def due(row, item_state):
    """True while a D or X decision of a row has not been carried out."""
    if 'done' in row['Decision'][:9]:
        return False
    if work_list(row):  # a tool row: Implement archives X and settles K (operator 2027-01-01)
        return row['Decision'][:1] in ('X', 'K')
    if row['Decision'][:1] not in ('D', 'X') or not (row.get('Item') or row.get('From')):
        return False
    return item_state not in ('completed', 'pushed', 'withdrawn', 'rejected', 'superseded')


def pending(row, item_state):
    """True while Implement has something to do for the row: a decision, or P on a completed item."""
    line = row.get('Line', '')
    return 'B' not in line and (due(row, item_state) or ('P' in line and item_state == 'completed'))


def set_mark(table, number, letter, on):
    """Set or clear one mark; the column is added before "Decision" when the table has none."""
    if 'Line' not in table.header:
        place = table.header.index('Decision')
        table.header.insert(place, 'Line')
        for index, text in enumerate(table.lines):
            if text.startswith('|'):
                cells = stepper.cells(text)
                value = 'Line' if 'Decision' in cells else ':--' if cells and cells[0].startswith(':') else ''
                cells.insert(place, value)
                table.lines[index] = '| ' + ' | '.join(cells) + ' |'
    index = table.rows[number]
    values = stepper.cells(table.lines[index])
    values += [''] * (len(table.header) - len(values))
    place = table.header.index('Line')
    marks = set(values[place]) - {letter} | ({letter} if on else set())
    values[place] = ''.join(m for m in LINE_CHOICES if m in marks)
    table.lines[index] = '| ' + ' | '.join(values) + ' |'
    table.save()


def unfinished(table, root):
    """The rows that keep the table from closing: undecided, not carried out, or kept without an item."""
    states = stepper.item_states(root)
    return [n for n in sorted(table.rows) if (not table.row(n)['Decision']
            or pending(table.row(n), stepper.state_of(table.row(n), states))
            or (table.row(n)['Decision'].startswith('K') and table.row(n).get('From') and not table.row(n).get('Item')))
            and 'B' not in table.row(n).get('Line', '')]


def implement(table, numbers, root):
    """Carry out what needs no item action and ask the AI for the D rows; X items are withdrawn by the daemon."""
    states = stepper.item_states(root)
    chosen = [(n, table.row(n)) for n in numbers  # a hidden line is never processed (BUG, operator 2027-01-01)
              if 'H' not in table.row(n).get('Line', '') and pending(table.row(n), stepper.state_of(table.row(n), states))]
    asked = [(n, row) for n, row in chosen
             if row['Decision'].startswith('D') and due(row, stepper.state_of(row, states))]
    tools = [(n, row) for n, row in chosen if work_list(row)]
    if asked and not listening(root):
        raise Refused('the D rows need a listening AI; ask in the chat "listen for Do"; nothing was changed')
    said = settle(table, tools, root) if tools else []
    for number, row in chosen:
        if row['Decision'].startswith('X') and row.get('From') and not row.get('Item'):
            table.set_decision(number, 'done: dropped')
    if asked:
        write_request(root, table, 'implement', asked)
    publish = sorted({name for _, row in chosen if 'P' in row.get('Line', '') and stepper.state_of(row, states) == 'completed'
                      for name in repositories(row.get('Item') or row.get('From'), root)})
    told = ['{0} row(s) asked of the AI'.format(len(asked))] if asked else []
    return {'message': '; '.join(told + said) or 'Done.',
            'publish': publish}


def write_request(root, table, action, rows):
    folder = folder_of(root)
    folder.mkdir(parents=True, exist_ok=True)
    now = datetime.datetime.now()
    item = table.path.stem.split()[-1]
    request = {'id': 'page-{0:%Y%m%d%H%M%S%f}'.format(now), 'action': action, 'table': item, 'item': item,
               'row': rows[0][0], 'rows': [n for n, _ in rows],
               'target': ', '.join(r.get('Item') or r.get('File') or r.get('What', '') for _, r in rows),
               'written': '{0:%Y-%m-%d %H:%M:%S}'.format(now)}
    temporary = folder / (request['id'] + '.tmp')
    temporary.write_text(json.dumps(request), encoding='utf-8')
    temporary.replace(folder / (request['id'] + '.json'))


def state(item, root=stepper.WORKSPACE_ROOT):
    table = table_of(item, root)
    states = stepper.item_states(root)
    rows = []
    for number in sorted(table.rows):
        row = table.row(number)
        rows.append({'n': number, 'cells': {k: v for k, v in row.items()
                                            if k not in ('#', 'Decision', 'Sugg.', 'Sugg', 'Choices', 'State', 'Line') and v},
                     'state': stepper.state_of(row, states), 'choices': table.choices(number), 'line': row.get('Line', ''),
                     'suggestion': table.suggestion(number), 'decision': row['Decision'],
                     'pending': pending(row, stepper.state_of(row, states)),
                     'item': row.get('Item', ''),
                     'sub': own_table(row, stepper.state_of(row, states), str(item).upper(), root),
                     'repos': repositories(row.get('Item') or row.get('From'), root), 'documents': bool(stepper.row_documents(table, number, root))})
    return {'item': str(item).upper(), 'file': table.path.name, 'rows': rows, 'closed': table.is_closed(),
            'listening': listening(root), 'closable': not table.is_closed() and not unfinished(table, root), 'requests': requests_of(str(item).upper(), root), 'plan': table.plan()}


def force_all(table, action):
    """publish: clear every P, or set P where none is set and the line is neither hidden nor bypassed.
    bypass: B on all lines. reset: clear H and B on all lines; P stays."""
    rows = sorted(table.rows)
    marks = {n: table.row(n).get('Line', '') for n in rows}
    if action == 'publish_all':
        if any('P' in marks[n] for n in rows):
            changes = [(n, 'P', False) for n in rows if 'P' in marks[n]]
        else:
            changes = [(n, 'P', True) for n in rows if not set('HB') & set(marks[n])]
    elif action == 'hide_undecided':
        changes = [(n, 'H', True) for n in rows if not table.row(n)['Decision'] and 'H' not in marks[n]]
    elif action == 'unhide_all':
        changes = [(n, 'H', False) for n in rows if 'H' in marks[n]]
    elif action == 'bypass_all':
        changes = [(n, 'B', True) for n in rows if 'B' not in marks[n]]
    else:
        changes = [(n, m, False) for n in rows for m in 'HB' if m in marks[n]]
    for number, letter, on in changes:
        set_mark(table, number, letter, on)
    return {'message': '{0} mark(s) changed; the decisions are unchanged.'.format(len(changes))}


def act(item, action, value, root=stepper.WORKSPACE_ROOT):
    """action: mark (value "<letter> <rows,...> [note]"), documents (row), do (row), close (value "yes")."""
    table = table_of(item, root)
    item = str(item).upper()
    words = str(value or '').split(None, 2)
    if action == 'close':
        if table.undecided() or words != ['yes']:
            raise Refused('every row needs a decision, and closing needs the confirmation')
        left = [str(n) for n in unfinished(table, root)]
        if left:
            raise Refused('not closed: rows {0} are not complete, or are kept without an item of their own'.format(
                ', '.join(left)))
        table.close(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        return {'message': 'Closed.'}
    if table.is_closed():
        raise Refused('the table is closed')
    if action in ('publish_all', 'bypass_all', 'reset_all', 'unhide_all', 'hide_undecided'):
        return force_all(table, action)
    rows = [int(n) for n in (words[1] if action == 'mark' and len(words) > 1 else words[0] if words else '').split(',')
            if n.isdigit() and int(n) in table.rows]
    if not rows:
        raise Refused('no such row')
    if action == 'implement':
        return implement(table, rows, root)
    if action == 'unarchive':
        return unarchive_row(table, rows[0], root)
    if action == 'documents':
        documents = stepper.row_documents(table, rows[0], root)
        if not documents or stepper.open_preview(documents, True) != 0:
            raise Refused('row {0} has no documents to open'.format(rows[0]))
        front = raise_window('LCM Preview - {0} - '.format(documents[0].parent.name))
        return {'message': 'Opened the documents of row {0}{1}.'.format(
            rows[0], '' if front else '; the window may be behind this one')}
    if action == 'mark':
        letter = words[0].upper()
        note = words[2] if len(words) > 2 else ''
        if letter in LINE_CHOICES and any(letter not in table.choices(n) for n in rows):  # the same letter again lifts it
            on = not all(letter in table.row(n).get('Line', '') for n in rows)
            for number in rows:
                set_mark(table, number, letter, on)
            return {'message': '{0} line(s) marked.'.format(len(rows))}
        for number in rows:
            if letter != stepper.WAITING and letter != 'Y' and letter not in table.choices(number):
                raise Refused('{0} is no choice of row {1}; nothing was changed'.format(letter, number))
        for number in rows:
            table.decide(number, letter, note)
        look = [(n, table.row(n)) for n in rows if table.choices(n).get(letter) == 'look closer']
        if look:  # answered at once, not kept for later (operator 2027-01-01)
            if not listening(root):
                return {'message': 'Marked, but no AI is listening: type "listen" in the chat to get the closer look.'}
            write_request(root, table, 'look', look)
            return {'message': 'Asked the AI for a closer look; the answer appears on the row.'}
        return {'message': '{0} row(s) marked.'.format(len(rows))}
    if action == 'do':
        row = table.row(rows[0])
        if not row.get('Item') or 'D' not in table.choices(rows[0]):
            raise Refused('only a row about an item can be asked to be done')
        if not listening(root):
            raise Refused('no AI is listening; nothing was changed')
        table.decide(rows[0], 'D')
        folder = folder_of(root)
        folder.mkdir(parents=True, exist_ok=True)
        now = datetime.datetime.now()
        request = {'id': 'page-{0:%Y%m%d%H%M%S%f}'.format(now), 'action': 'do', 'table': item,
                   'item': item, 'row': rows[0], 'target': row['Item'], 'written': '{0:%Y-%m-%d %H:%M:%S}'.format(now)}
        temporary = folder / (request['id'] + '.tmp')
        temporary.write_text(json.dumps(request), encoding='utf-8')
        temporary.replace(folder / (request['id'] + '.json'))
        return {'message': 'Asked the AI to do {0}.'.format(row['Item'])}
    raise Refused('unknown action')
