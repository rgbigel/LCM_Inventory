"""Closing section of an item's documents (BUG-513).

Module: tools/lcm_closing.py
Purpose: check: an item may complete only when its Walkthrough holds "## Closing" with a non-empty "### Result";
    write: adds the completion record (time, acceptor, commits) below it and sets the Specification status.
Path: LCM_Inventory/tools/lcm_closing.py
Authors: Rolf, Claude
Version: 11.0.1
Date: 2026-12-31 15:43:48
"""
import argparse
import datetime
import re
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]


def bundles(item, root):
    """All document folders of the item; one is correct."""
    number = int(re.sub(r'^(CRP|BUG)-', '', item.strip(), flags=re.IGNORECASE))
    return sorted(b for store in root.glob('*/docs/Proposals') for b in store.glob('{0:03d}_*'.format(number)))


def bundle_document(item, kind, root):
    """Path of the item's Specification or Walkthrough, or None."""
    for bundle in bundles(item, root):
        found = sorted(bundle.glob(kind + '*.md'))
        if found:
            return found[-1]
    return None

def closing_span(text):
    """(start, end) of the "## Closing" section, or None."""
    head = re.search(r'(?m)^## Closing[ \t]*$', text)
    if not head:
        return None
    following = re.search(r'(?m)^## ', text[head.end():])
    return head.start(), head.end() + following.start() if following else len(text)


def check(item, root=WORKSPACE_ROOT):
    """Refusal text, empty when the item may complete."""
    folders = bundles(item, root)
    if len(folders) > 1:  # BUG-519: documents written beside the recorded folder
        return '{0}: more than one document folder: {1}'.format(
            item, ', '.join(f.relative_to(root).as_posix() for f in folders))
    path = bundle_document(item, 'Walkthrough', root)
    if path is None:
        return '{0}: no Walkthrough found'.format(item)
    text = path.read_text(encoding='utf-8-sig')
    span = closing_span(text)
    result = re.search(r'(?ms)^### Result[ \t]*$(.*?)(?=^###? |\Z)', text[span[0]:span[1]]) if span else None
    if not result or not result.group(1).strip():
        return ('{0}: {1} needs "## Closing" with "### Result" (result against each exit criterion, open points)'
                .format(item, path.name))
    return ''


def write(item, commits, user, stamp, root=WORKSPACE_ROOT):
    """Add the completion record and set the Specification status."""
    path = bundle_document(item, 'Walkthrough', root)
    text = path.read_text(encoding='utf-8-sig')
    span = closing_span(text)
    record = '### Completion record\nCompleted: {0}  \nAccepted by: {1}  \nCommits: {2}\n'.format(
        stamp, user, commits or 'none')
    section = text[span[0]:span[1]].split('### Completion record')[0].rstrip()
    tail = text[span[1]:]
    path.write_text(text[:span[0]] + section + '\n\n' + record + ('\n' + tail if tail else ''),
                    encoding='utf-8', newline='\n')
    spec = bundle_document(item, 'Specification', root)
    if spec is not None:
        body = spec.read_text(encoding='utf-8-sig')
        body = re.sub(r'(?m)^((?:Status|Plan-State): )[^\n]*?([ \t]*)$',
                      lambda m: m.group(1) + ('Completed' if m.group(1).startswith('Status') else 'completed')
                      + m.group(2), body)
        spec.write_text(body, encoding='utf-8', newline='\n')


def main():
    parser = argparse.ArgumentParser(description='Closing section of item documents (BUG-513).')
    parser.add_argument('action', choices=['check', 'write'])
    parser.add_argument('--items', required=True, help='comma-separated item IDs')
    parser.add_argument('--commits', default='', help='repositories and commits of the completion')
    parser.add_argument('--user', default='', help='accepting operator')
    args = parser.parse_args()
    items = [i.strip() for i in args.items.split(',') if i.strip()]
    if args.action == 'check':
        refusals = [r for r in (check(i) for i in items) if r]
        for refusal in refusals:
            print('[CLOSING] ' + refusal)
        sys.exit(1 if refusals else 0)
    stamp = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    for item in items:
        write(item, args.commits, args.user, stamp)
        print('[CLOSING] {0}: completion record written'.format(item))


if __name__ == '__main__':
    main()
