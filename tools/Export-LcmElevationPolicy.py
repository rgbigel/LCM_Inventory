"""
Module: tools/Export-LcmElevationPolicy.py
Purpose: Reads LCM_Inventory/data/tools/tools.db read-only and exports the atom-level elevation policy the DO
         daemon enforces (data/tools/elevation_policy.json). The consistency check of the sources is a separate
         tool, run on request only: tools/Test-LcmElevationConsistency.py (CheckElevation, BUG-457).
Path: LCM_Inventory/tools/Export-LcmElevationPolicy.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Rule: RULE-ELEV-001, RULE-ELEV-003, RULE-ELEV-006 (CRP-343)
Implementation Choices (CRP-343):
  - tool_intents.elevated is the one elevation flag of an atom (atoms.elevated mirrors it). An intent is joined to
    its owning tool by script path (tool_intents.script == tools.relative_path, separators normalized).
  - The daemon has no SQLite driver (Go, no dependencies), so it reads this generated JSON;
    the JSON is a mechanical artifact (RULE-EFF-001 class) regenerated from tools.db.
Implementation Choices (CRP-427): tools.admin is yes (1, eligible for elevation) or no (0); it never elevates by
  itself. Table tool_atom_permissions lists the elevated actions of every tool. A call of an elevated atom is legal
  only when the calling tool is yes and lists it.
Caveats: the database is opened with mode=ro; this tool never writes tools.db.
"""

import argparse
import datetime
import json
import os
import sqlite3
import sys

sys.stdout.reconfigure(encoding='utf-8')

GIT_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
DB_PATH = os.path.join(GIT_ROOT, 'LCM_Inventory', 'data', 'tools', 'tools.db')
OUT_PATH = os.path.join(GIT_ROOT, 'LCM_Inventory', 'data', 'tools', 'elevation_policy.json')


def norm(path):
    """Normalize a repository-relative path for comparison."""
    if not path:
        return ''
    return path.replace('\\', '/').strip().lstrip('./').lower()


def load(db_path):
    """Return (elevated intents grouped by script, tools by path)."""
    con = sqlite3.connect('file:' + db_path.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        tools = {}
        for rel, admin, name in con.execute('SELECT relative_path, admin, name FROM tools'):
            tools[norm(rel)] = {'relative_path': rel, 'admin': int(admin), 'name': name, 'allowed_atoms': []}
        has_permissions = con.execute(
            "SELECT count(*) FROM sqlite_master WHERE type = 'table' AND name = 'tool_atom_permissions'").fetchone()[0]
        if has_permissions:
            for rel, intent_key in con.execute('SELECT tool_relative_path, intent_key FROM tool_atom_permissions'):
                tool = tools.get(norm(rel))
                if tool is not None:
                    tool['allowed_atoms'].append(str(intent_key).lower())
        atoms = {}
        for key, exe, script, params in con.execute(
                'SELECT intent_key, executable, script, parameters FROM tool_intents WHERE elevated = 1 ORDER BY intent_key'):
            k = norm(script) or norm(exe)
            entry = atoms.setdefault(k, {'script': script or '', 'executable': exe or '', 'intent_keys': [], 'parameters': ''})
            entry['intent_keys'].append(key)
            entry.setdefault('intent_keys_lower', []).append(key.lower())
            p = (params or '').strip()
            if p.startswith('-') and not entry['parameters']:
                entry['parameters'] = p
    finally:
        con.close()
    return atoms, tools


def operator_tables(db_path):
    """Permissions kept by the operator and agent activation (CRP-511); empty before the first change."""
    con = sqlite3.connect('file:' + db_path.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        names = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        grants = [{'script': s, 'sha256': h} for s, h in con.execute(
            'SELECT script, sha256 FROM operator_grants ORDER BY script')] if 'operator_grants' in names else []
        agents = [{'name': n, 'program': p, 'dialog': bool(d), 'use': bool(u)} for n, p, d, u in con.execute(
            'SELECT name, program, may_dialog, may_use FROM agents ORDER BY name')] if 'agents' in names else []
    finally:
        con.close()
    return grants, agents


def main(argv):
    parser = argparse.ArgumentParser(description='Export the DO elevation policy from tools.db (CRP-343).')
    parser.add_argument('--db', default=DB_PATH, help='tools.db path (read-only)')
    parser.add_argument('--out', default=OUT_PATH, help='policy JSON output path')
    args = parser.parse_args(argv)

    atoms, tools = load(args.db)
    print('Elevated atoms: {0}; tools: {1}'.format(len(atoms), len(tools)))

    policy = {
        'generated_at': datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'generator': 'LCM_Inventory/tools/Export-LcmElevationPolicy.py',
        'source': 'LCM_Inventory/data/tools/tools.db',
        'rule': 'CRP-427: elevated only for an atom in the list of a tool with admin 1 and an admin user; without a caller tool the atom lists itself',
        'elevated_atoms': [
            {'script': a['script'], 'executable': a['executable'], 'intent_keys': a['intent_keys'],
             'parameters': a['parameters']}
            for k, a in sorted(atoms.items())
        ],
        'tools': {t['relative_path']: t['admin'] for t in sorted(tools.values(), key=lambda v: v['relative_path'])},
        'allowed_atoms': {t['relative_path']: sorted(t['allowed_atoms']) for t in sorted(tools.values(), key=lambda v: v['relative_path']) if t['allowed_atoms']},
    }
    policy['operator_grants'], policy['agents'] = operator_tables(args.db)
    tmp = args.out + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(policy, fh, indent=2)
        fh.write('\n')
    os.replace(tmp, args.out)
    print('Wrote ' + args.out)
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
