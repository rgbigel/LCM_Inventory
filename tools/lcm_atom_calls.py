#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_atom_calls.py
Purpose: Call scan of the tool store (CRP-363 T3): finds every scanned call of an atom in the source of a catalog
         tool and returns the rows of table atom_calls (full call graph, operator decision 2026-11-19 item 3).
Path: LCM_Inventory/tools/lcm_atom_calls.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-363 T3):
  - A call is a source line with a call marker (&, -File, do / do.exe / do.cmd, Start-Process, Join-Path), the same
    detection rules as the CRP-343 consistency check in Export-LcmElevationPolicy.py; comment lines, property
    assignments of a string literal (catalog seed data) and HTML markup lines are mentions, not calls.
  - The called atom is found by the file name in the line: the script file of the atom or the trampoline of one of
    its intents. A file name owned by several atoms resolves to the atom in the caller's repository; otherwise every
    candidate is recorded.
  - A tool's own atom is never recorded as its own call.
Caveats: the scan reads the tool files below the git root; a file that cannot be read is skipped.
"""

import os
import re

CALL_MARKERS = re.compile(r'(^|\s)&\s|-file\s|\bdo(\.exe|\.cmd)?\s|start-process|join-path', re.IGNORECASE)
DATA_LITERAL = re.compile(r'^[a-z_][a-z0-9_]*\s*=\s*[\x27"]')
MARKUP_LINE = re.compile(r'^<[a-z!/]')
COMMENT_PREFIXES = ('#', 'rem ', '::', '//')
FILE_TOKEN = re.compile(r'([a-z0-9_.\-]+\.(?:ps1|psm1|cmd|bat|py))\b')
SOURCE_EXT = ('.ps1', '.psm1', '.cmd', '.bat', '.py')


def _norm(path):
    text = str(path or '').strip().replace('\\', '/')
    while text.startswith('./'):
        text = text[2:]
    return text.lower()


def _repository(path):
    return path.split('/', 1)[0] if path else ''


def is_call_line(line):
    """True when a lower-cased, stripped source line is a call and not a mention."""
    if not line or line.startswith(COMMENT_PREFIXES):
        return False
    if DATA_LITERAL.match(line) or MARKUP_LINE.match(line):
        return False
    return bool(CALL_MARKERS.search(line))


def build_leaf_index(conn):
    """Map a file name (script leaf or trampoline) to the active atoms it starts: {leaf: {atom_id: script_path}}."""
    index = {}
    for atom_id, script_path in conn.execute(
            'SELECT atom_id, script_path FROM atoms WHERE archived_at IS NULL'):
        leaf = os.path.basename(_norm(script_path))
        if leaf:
            index.setdefault(leaf, {})[atom_id] = _norm(script_path)
    for atom_id, trampoline, script_path in conn.execute(
            'SELECT i.atom_id, i.trampoline, a.script_path FROM tool_intents i JOIN atoms a ON a.atom_id = i.atom_id '
            'WHERE a.archived_at IS NULL AND COALESCE(i.trampoline, \x27\x27) <> \x27\x27'):
        leaf = os.path.basename(_norm(trampoline))
        if leaf:
            index.setdefault(leaf, {})[atom_id] = _norm(script_path)
    return index


def resolve(candidates, caller_path):
    """Pick the atoms a file name means for this caller: same repository first, else all candidates."""
    if len(candidates) <= 1:
        return list(candidates)
    caller_repo = _repository(caller_path)
    local = [a for a, s in candidates.items() if _repository(s) == caller_repo]
    return local if local else list(candidates)


def scan_calls(conn, git_root):
    """Return the atom_calls rows (caller_tool_id, atom_id, source_path, source_line) for all catalog tools."""
    index = build_leaf_index(conn)
    rows = set()
    for tool_id, rel_path in conn.execute('SELECT id, relative_path FROM tools ORDER BY id').fetchall():
        caller = _norm(rel_path)
        if not caller.endswith(SOURCE_EXT):
            continue
        try:
            with open(os.path.join(git_root, rel_path.replace('\\', os.sep).replace('/', os.sep)),
                      encoding='utf-8', errors='replace') as fh:
                lines = fh.read().lower().splitlines()
        except OSError:
            continue
        source_path = rel_path.replace('\\', '/')
        for number, raw in enumerate(lines, 1):
            line = raw.strip()
            if not is_call_line(line):
                continue
            for leaf in set(FILE_TOKEN.findall(line)):
                candidates = index.get(leaf)
                if not candidates:
                    continue
                for atom_id in resolve(candidates, caller):
                    if candidates[atom_id] == caller:
                        continue  # the tool's own atom
                    rows.add((tool_id, atom_id, source_path, number))
    return sorted(rows)


def refresh_atom_calls(conn, git_root):
    """Replace the content of atom_calls with a fresh scan; returns the number of rows."""
    rows = scan_calls(conn, git_root)
    conn.execute('DELETE FROM atom_calls')
    conn.executemany(
        'INSERT OR IGNORE INTO atom_calls (caller_tool_id, atom_id, source_path, source_line) VALUES (?, ?, ?, ?)', rows)
    return len(rows)
