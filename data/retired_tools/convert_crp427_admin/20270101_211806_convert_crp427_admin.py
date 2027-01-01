"""
Module: tools/convert_crp427_admin.py
Purpose: One-time conversion of tools.admin from the CRP-343 levels 0..3 to yes/no (1/0) plus the list of permitted
         elevated actions, from the review table the operator accepted (CRP-427 G3, G4).
Path: LCM_Inventory/tools/convert_crp427_admin.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2026-12-29 18:45:17
Usage: convert_crp427_admin.py [--apply] [--db <tools.db>] [-h]; without --apply nothing is written.
Implementation Choices (CRP-427): levels 0 / 1 -> no; level 2 -> yes with its list; level 3 -> the answer of the review
  table (Override, else Proposed) with the actions named there. The elevated flag of an intent no eligible tool lists
  is cleared (one flag per atom). Admin and AllowedAtoms entries of config/tool_catalog_overrides.json are removed,
  because a level written there would read as yes/no. No column is removed. Stops when the store holds no level 2 or 3
  (already converted) or a row of the table does not match the store.
"""

import argparse
import datetime
import json
import os
import re
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import sync_tool_catalog_db as store  # noqa: E402

DB_PATH = os.path.join(ROOT, 'data', 'tools', 'tools.db')
REVIEW = os.path.join(ROOT, 'docs', 'Proposals', '427_CRP-Elevation-model-correction-tools-admin-as-primary',
                      'Level3_Tool_Review.md')
OVERRIDES = os.path.join(ROOT, 'config', 'tool_catalog_overrides.json')


def review_rows(path):
    """(tool name, subsystem, yes, actions) per table row; actions are 'own' or script file names."""
    with open(path, encoding='utf-8') as fh:
        for line in fh:
            if not re.match(r'\|\s*\d+\s*\|', line):
                continue
            cells = [c.strip() for c in line.strip().strip('|').split('|')]
            answer = (cells[6] or cells[3]).lower()
            if answer not in ('yes', 'no'):
                raise SystemExit('unknown answer for {0}: {1}'.format(cells[1], answer))
            yield cells[1], cells[2], answer == 'yes', [a.strip() for a in cells[4].split(',')]


def plan(conn, review_path):
    """Return (admin value per tool id, permission rows, intent keys whose elevated flag is cleared)."""
    tools = {i: (rel, name, sub, admin) for i, rel, name, sub, admin in conn.execute(
        'SELECT id, relative_path, name, subsystem, admin FROM tools')}
    if not any(t[3] > 1 for t in tools.values()):
        raise SystemExit('no level 2 or 3 in the store: already converted')
    elevated = {}
    for key, script in conn.execute('SELECT intent_key, script FROM tool_intents WHERE elevated = 1'):
        elevated.setdefault(store.norm_path(script), []).append(key)
    listed = {}
    for rel, key in conn.execute('SELECT tool_relative_path, intent_key FROM tool_atom_permissions'):
        listed.setdefault(store.norm_path(rel), set()).add(key)
    decisions = {(name, sub): (yes, actions) for name, sub, yes, actions in review_rows(review_path)}
    admin, permissions, used = {}, [], set()
    for tool_id, (rel, name, sub, level) in sorted(tools.items()):
        path = store.norm_path(rel)
        if level == 2:
            admin[tool_id] = 1
            permissions += [(rel, key) for key in sorted(listed.get(path, set()))]
        elif level == 3:
            if (name, sub) not in decisions:
                raise SystemExit('level-3 tool without review row: ' + rel)
            used.add((name, sub))
            yes, actions = decisions[(name, sub)]
            admin[tool_id] = 1 if yes else 0
            for action in actions if yes else []:
                if action == 'own':
                    scripts = [path] if path in elevated else []
                else:
                    scripts = [s for s in elevated if s.split('/')[-1] == action.lower()]
                if not scripts:
                    print('[WARN] no elevated action for {0}: {1}'.format(rel, action))
                permissions += [(rel, store.own_intent_key(s, elevated[s])) for s in scripts]
        else:
            admin[tool_id] = 0
    for name, sub in sorted(set(decisions) - used):
        raise SystemExit('review row without level-3 tool: {0} ({1})'.format(name, sub))
    script_of = {key.lower(): script for script, keys in elevated.items() for key in keys}
    permitted = {script_of.get(key.lower()) for _, key in permissions}
    cleared = sorted(key for script, keys in elevated.items() if script not in permitted for key in keys)
    return admin, permissions, cleared


def clean_overrides(path, apply):
    with open(path, encoding='utf-8') as fh:
        data = json.load(fh)
    removed = [name for name, entry in data.items() if {'Admin', 'AllowedAtoms'} & set(entry)]
    for name in removed:
        data[name].pop('Admin', None)
        data[name].pop('AllowedAtoms', None)
    if apply and removed:
        with open(path, 'w', encoding='utf-8', newline='\n') as fh:
            json.dump(data, fh, indent=2)
            fh.write('\n')
    return removed


def main(argv):
    parser = argparse.ArgumentParser(description='Convert tools.admin to yes/no plus permitted actions (CRP-427).')
    parser.add_argument('--apply', action='store_true', help='write the store (default: dry run)')
    parser.add_argument('--db', default=DB_PATH, help='tools.db path')
    args = parser.parse_args(argv)

    conn = sqlite3.connect(args.db) if args.apply else sqlite3.connect(
        'file:' + args.db.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        admin, permissions, cleared = plan(conn, REVIEW)
        yes = sum(admin.values())
        print('tools: {0} yes, {1} no; permission rows: {2}; elevated flags cleared (intent keys): {3}'.format(
            yes, len(admin) - yes, len(permissions), len(cleared)))
        for key in cleared:
            print('  cleared: ' + key)
        print('overrides without Admin now: ' + ', '.join(clean_overrides(OVERRIDES, args.apply and os.path.abspath(args.db) == DB_PATH)))
        if not args.apply:
            print('dry run: nothing written')
            return 0
        now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        with conn:
            conn.executemany('UPDATE tools SET admin = ? WHERE id = ?', [(v, k) for k, v in admin.items()])
            conn.execute('DELETE FROM tool_atom_permissions')
            conn.executemany('INSERT OR IGNORE INTO tool_atom_permissions (tool_relative_path, intent_key) VALUES (?, ?)',
                             [(rel, key.lower()) for rel, key in permissions])
            conn.executemany('UPDATE tool_intents SET elevated = 0 WHERE intent_key = ?', [(k,) for k in cleared])
    finally:
        conn.close()
    conn = store.open_store(args.db)
    try:
        store.rebuild_atoms(conn, now)
        conn.commit()
    finally:
        conn.close()
    print('written: ' + args.db)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
