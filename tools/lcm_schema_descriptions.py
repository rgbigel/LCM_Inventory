#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_schema_descriptions.py
Purpose: Copies the table and column descriptions of the data design documents (*/docs/DataDesign*.md) into the
         table schema_descriptions of tools.db, read by the data design display (CRP-411).
Path: LCM_Inventory/tools/lcm_schema_descriptions.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Recognised forms (the documents stay the only source; nothing is invented):
  - a heading "Table: `name`": the first prose line under it describes the table
  - a "--" comment behind a column line of a CREATE TABLE statement
  - a bullet "- **`column` (...)**: text" below a table heading
  - a table row "| `table` | `column` ... | meaning |"
"""

import glob
import os
import re

SCHEMA = """
CREATE TABLE IF NOT EXISTS schema_descriptions (
    table_name  TEXT NOT NULL,
    column_name TEXT NOT NULL DEFAULT '',
    description TEXT NOT NULL,
    source      TEXT NOT NULL,
    PRIMARY KEY (table_name, column_name)
)
"""


def parse(text):
    """(table, column) -> description; column '' describes the table."""
    found, heading, create = {}, None, None
    for line in text.replace('\r\n', '\n').split('\n'):
        stripped = line.strip()
        match = re.match(r'^#{1,6}\s.*\bTable:\s*`(\w+)`', line)
        if line.startswith('#'):
            if match:
                heading = match.group(1)
            elif not re.match(r'^####', line):
                heading = None
            continue
        match = re.match(r'^CREATE TABLE (?:IF NOT EXISTS )?(\w+)', stripped)
        if match:
            create = match.group(1)
            continue
        if create:
            if stripped.startswith(')') or stripped.startswith('```'):
                create = None
                continue
            match = re.match(r'^(\w+)\s+[A-Z].*?--\s*(.+)$', stripped)
            if match:
                found.setdefault((create, match.group(1)), match.group(2).strip())
            continue
        match = re.match(r'^\|\s*`(\w+)`\s*\|(.*)\|\s*([^|]+)\|$', stripped)
        if match:
            for column in re.findall(r'`(\w+)`', match.group(2)):
                found.setdefault((match.group(1), column), match.group(3).strip())
            continue
        if heading:
            match = re.match(r'^-\s+\*\*`(\w+)`[^*]*\*\*:\s*(.+)$', stripped)
            if match:
                found.setdefault((heading, match.group(1)), match.group(2).strip())
            elif stripped and not stripped.startswith(('-', '|', '`', 'Status', '*')):
                found.setdefault((heading, ''), stripped)
    return found


def refresh(conn, root):
    """Replaces the table content with what the documents say now."""
    conn.execute(SCHEMA)
    rows = {}
    for path in sorted(glob.glob(os.path.join(root, '*', 'docs', 'DataDesign*.md'))):
        with open(path, encoding='utf-8-sig') as fh:
            for key, description in parse(fh.read()).items():
                rows.setdefault(key, (description, os.path.relpath(path, root).replace('\\', '/')))
    conn.execute('DELETE FROM schema_descriptions')
    conn.executemany('INSERT INTO schema_descriptions VALUES (?, ?, ?, ?)',
                     [key + value for key, value in sorted(rows.items())])
    return len(rows)
