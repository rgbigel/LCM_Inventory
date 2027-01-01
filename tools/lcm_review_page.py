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
import json
import re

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
            request.update(status='done', answer=result.read_text(encoding='utf-8').strip())
        found.append(request)
    return found[-10:]


def state(item, root=stepper.WORKSPACE_ROOT):
    table = table_of(item, root)
    states = stepper.item_states(root)
    rows = []
    for number in sorted(table.rows):
        row = table.row(number)
        rows.append({'n': number, 'cells': {k: v for k, v in row.items()
                                            if k not in ('#', 'Decision', 'Sugg.', 'Sugg', 'Choices', 'State') and v},
                     'state': stepper.state_of(row, states), 'choices': table.choices(number),
                     'suggestion': table.suggestion(number), 'decision': row['Decision'],
                     'item': row.get('Item', ''), 'documents': bool(stepper.row_documents(table, number, root))})
    return {'item': str(item).upper(), 'file': table.path.name, 'rows': rows, 'closed': table.is_closed(),
            'listening': listening(root), 'requests': requests_of(str(item).upper(), root), 'plan': table.plan()}


def act(item, action, value, root=stepper.WORKSPACE_ROOT):
    """action: mark (value "<letter> <rows,...> [note]"), documents (row), do (row), close (value "yes")."""
    table = table_of(item, root)
    item = str(item).upper()
    words = str(value or '').split(None, 2)
    if action == 'close':
        if table.undecided() or words != ['yes']:
            raise Refused('every row needs a decision, and closing needs the confirmation')
        table.close(datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
        return {'message': 'Closed.'}
    if table.is_closed():
        raise Refused('the table is closed')
    rows = [int(n) for n in (words[1] if action == 'mark' and len(words) > 1 else words[0] if words else '').split(',')
            if n.isdigit() and int(n) in table.rows]
    if not rows:
        raise Refused('no such row')
    if action == 'documents':
        documents = stepper.row_documents(table, rows[0], root)
        if not documents or stepper.open_preview(documents, True) != 0:
            raise Refused('row {0} has no documents to open'.format(rows[0]))
        return {'message': 'Opened the documents of row {0}.'.format(rows[0])}
    if action == 'mark':
        letter = words[0].upper()
        note = words[2] if len(words) > 2 else ''
        for number in rows:
            if letter != stepper.WAITING and letter != 'Y' and letter not in table.choices(number):
                raise Refused('{0} is no choice of row {1}; nothing was changed'.format(letter, number))
        for number in rows:
            table.decide(number, letter, note)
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
