#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tests/test_tool_intent_record_call.py
Purpose: Unit tests of the intent call statistics (sync_tool_catalog_db.record_call): which command lines count for
         which intent (CRP-410 live test: Tool Intents counters).
Path: LCM_Inventory/tests/test_tool_intent_record_call.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Draft
Date: 2026-12-29 18:45:17
"""

import os
import sqlite3
import sys
import tempfile
import unittest

sys.stdout.reconfigure(encoding='utf-8')
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools')
sys.path.insert(0, TOOLS)
import sync_tool_catalog_db as store  # noqa: E402


class RecordCallTests(unittest.TestCase):
    def setUp(self):
        fd, self.db = tempfile.mkstemp(suffix='.db')
        os.close(fd)
        con = sqlite3.connect(self.db)
        con.execute('CREATE TABLE tool_intents (id INTEGER PRIMARY KEY, intent_key TEXT, script TEXT, trampoline TEXT, '
                    'call_count INTEGER DEFAULT 0, last_called_at TEXT, last_duration_ms REAL, '
                    'total_duration_ms REAL DEFAULT 0)')
        con.execute("INSERT INTO tool_intents (intent_key, script, trampoline) VALUES "
                    "('bootidentity', 'General_Tools/tools/BootIdentity.ps1', 'BootIdentity.cmd'), "
                    "('showtoolintents', 'LCM_Inventory/tools/Show-ToolIntents.ps1', 'ShowToolIntents.cmd')")
        con.commit()
        con.close()

    def tearDown(self):
        os.remove(self.db)

    def counts(self):
        con = sqlite3.connect(self.db)
        rows = dict(con.execute('SELECT intent_key, call_count FROM tool_intents').fetchall())
        con.close()
        return rows

    def record(self, command):
        return store.record_call(self.db, command, 12.5, '2026-12-19 14:00:00.000')

    def test_bare_name(self):
        self.assertEqual(self.record('BootIdentity'), 1)
        self.assertEqual(self.counts()['bootidentity'], 1)

    def test_name_with_arguments(self):
        self.assertEqual(self.record('BootIdentity -h'), 1)
        self.assertEqual(self.counts()['bootidentity'], 1)

    def test_trampoline_with_arguments(self):
        self.assertEqual(self.record('ShowToolIntents.cmd -NoBrowser'), 1)
        self.assertEqual(self.counts()['showtoolintents'], 1)

    def test_script_path_inside_pwsh_call(self):
        self.assertEqual(self.record('pwsh -NoProfile -File LCM_Inventory\\tools\\Show-ToolIntents.ps1 -h'), 1)
        self.assertEqual(self.counts()['showtoolintents'], 1)

    def test_quoted_program_path(self):
        self.assertEqual(self.record('"C:\\Program Files\\Notepad++\\notepad++.exe" "file.md"'), 0)
        self.assertEqual(self.counts(), {'bootidentity': 0, 'showtoolintents': 0})

    def test_unknown_command_counts_nothing(self):
        self.assertEqual(self.record('es.exe -n 5 something'), 0)


if __name__ == '__main__':
    unittest.main()
