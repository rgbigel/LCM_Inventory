"""
Module: tools/Test-LcmElevationConsistency.py
Purpose: CheckElevation - compares the tool sources with the elevation permissions of tools.db and reports calls of
         elevated atoms that no permission covers. Runs on operator request or after a change of the elevation rules,
         never as part of a runtime procedure (BUG-457, operator 2026-12-27). The DO daemon enforces the permissions
         itself at every call.
Path: LCM_Inventory/tools/Test-LcmElevationConsistency.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-27 00:00:00
Implementation Choices: only calls count: a line with &, -File, do or Start-Process that names the atom; a Join-Path
  assignment only when its variable is run; an AHK atom by -Intent <key>. Comments (also block comments), Write-Host
  text, markup and string-literal assignments are mentions.
Usage: Test-LcmElevationConsistency.py [--db PATH] [-h]     exit 0 = consistent, 3 = violations. Writes nothing.
"""

import argparse
import importlib.util
import os
import re
import sys

sys.stdout.reconfigure(encoding='utf-8')

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = importlib.util.spec_from_file_location('lcm_elevation_export', os.path.join(HERE, 'Export-LcmElevationPolicy.py'))
export = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(export)

CALL = re.compile(r'(^|\s)&\s|-file\b|\bdo(\.exe|\.cmd)?\s|start-process')
DATA_LITERAL = re.compile(r'^[a-z_][a-z0-9_]*\s*=\s*[\x27"]')
MARKUP_LINE = re.compile(r'^<[a-z!/]')
JOINED = re.compile(r'^(\$[\w:]+)\s*=\s*join-path\b')
SOURCE_EXT = ('.ps1', '.psm1', '.cmd', '.bat', '.py')


def called_at(lines, leaf, keys):
    """1-based number of the first line of lines (lower case) that calls the atom, else 0."""
    name = re.compile(r'(?<![\w-])' + re.escape(leaf))
    intents = [re.compile(r'-intent\s+[\x27"]?' + re.escape(key) + r'(?![\w-])') for key in keys]
    in_block = False
    for number, line in enumerate(lines, 1):
        s = line.strip()
        if in_block or s.startswith('<#'):
            in_block = '#>' not in s
            continue
        if s.startswith(('#', 'rem ', '::', '//', 'write-host ')) or MARKUP_LINE.match(s):
            continue
        if DATA_LITERAL.match(s):
            continue
        if any(intent.search(s) for intent in intents):
            return number
        if not name.search(s):
            continue
        joined = JOINED.match(s)
        if joined:
            var = re.escape(joined.group(1))
            run = re.compile(r'((^|\s)&|-file[\x27"]?\s*,?|-filepath|start-process)\s*[\x27"]?' + var + r'(?![\w:])')
            if any(run.search(other) for other in lines):
                return number
        elif CALL.search(s) or 'join-path' in s:
            return number
    return 0


def check(atoms, tools):
    """Return the list of consistency violations."""
    violations = []
    permitted = {key for t in tools.values() if t['admin'] == 1 for key in t['allowed_atoms']}
    for k, atom in sorted(atoms.items()):
        if k not in tools:
            violations.append({'kind': 'elevated-atom-without-tool', 'atom': atom['script'] or atom['executable'], 'line': 0})
        elif not permitted & set(atom['intent_keys_lower']):
            violations.append({'kind': 'elevated-atom-without-permission', 'atom': atom['script'], 'line': 0})
    for k, tool in sorted(tools.items()):
        if not k.endswith(SOURCE_EXT):
            continue
        try:
            with open(os.path.join(export.GIT_ROOT, tool['relative_path'].replace('\\', os.sep)),
                      encoding='utf-8', errors='replace') as fh:
                lines = fh.read().lower().splitlines()
        except OSError:
            continue
        for atom_key, atom in sorted(atoms.items()):
            if not atom_key or os.path.basename(atom_key) == os.path.basename(k):
                continue
            number = called_at(lines, os.path.basename(atom_key), atom['intent_keys_lower'])
            if not number or (tool['admin'] == 1 and set(atom['intent_keys_lower']) & set(tool['allowed_atoms'])):
                continue
            kind = 'eligible-tool-invokes-unlisted-atom' if tool['admin'] == 1 else 'non-eligible-tool-invokes-elevated-atom'
            violations.append({'kind': kind, 'tool': tool['relative_path'], 'atom': atom['script'], 'line': number})
    return violations


def main(argv):
    parser = argparse.ArgumentParser(description='CheckElevation: tool sources against the elevation permissions.')
    parser.add_argument('--db', default=export.DB_PATH, help='tools.db path (read-only)')
    args = parser.parse_args(argv)
    atoms, tools = export.load(args.db)
    violations = check(atoms, tools)
    print('CheckElevation: {0} elevated atom(s), {1} tool(s), {2} violation(s)'.format(len(atoms), len(tools), len(violations)))
    for v in violations:
        print('  [{0}] {1}{2} -> {3}'.format(v['kind'], v.get('tool', '-'), ':{0}'.format(v['line']) if v['line'] else '', v['atom']))
    return 3 if violations else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
