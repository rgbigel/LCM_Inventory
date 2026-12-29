"""
Module: tests/test_lcm_atoms.py
Purpose: Unit tests for CRP-363: call scan (tools/lcm_atom_calls.py), atom rows and conflicts of ShowAtoms
         (tools/Show-Atoms.py), intents export fields for ShowToolIntents, atoms display registration and the
         horizontal table scrolling of the standard display templates.
Path: LCM_Inventory/tests/test_lcm_atoms.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-390 B3): the Inventory Explorer bounds its table area through the page layout (page =
  window height, no page scroll, the table area takes the rest: flex 1 1 auto, min-height 0) instead of a max-height;
  the test checks that layout (the requirement of T5 is unchanged).
Implementation Choices (CRP-363): stdlib unittest on a throw-away tools.db built with the store engine's own schema
  setup (init_db, ensure_store_schema) and throw-away tool sources. Run:
  python -I -m unittest discover -s LCM_Inventory/tests -p "test_*.py"
"""

import importlib.util
import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

TESTS = os.path.dirname(os.path.abspath(__file__))
INVENTORY = os.path.abspath(os.path.join(TESTS, '..'))
TOOLS = os.path.join(INVENTORY, 'tools')
sys.path.insert(0, TOOLS)


def load(name, file_name):
    spec = importlib.util.spec_from_file_location(name, os.path.join(TOOLS, file_name))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


calls = load('lcm_atom_calls', 'lcm_atom_calls.py')
store = load('sync_tool_catalog_db', 'sync_tool_catalog_db.py')
show = load('show_atoms', 'Show-Atoms.py')


def read(rel):
    with open(os.path.join(INVENTORY, rel), encoding='utf-8') as fh:
        return fh.read()


class CallLineTests(unittest.TestCase):
    def test_call_markers_count(self):
        self.assertTrue(calls.is_call_line("& (join-path $root 'tools\\x.ps1')"))
        self.assertTrue(calls.is_call_line('pwsh -file tools/x.ps1'))
        self.assertTrue(calls.is_call_line('do.exe "x.cmd" -sync'))

    def test_mentions_do_not_count(self):
        self.assertFalse(calls.is_call_line('# & x.ps1'))
        self.assertFalse(calls.is_call_line("example = 'pwsh -file x.ps1'"))
        self.assertFalse(calls.is_call_line('<button onclick="do x.cmd">'))
        self.assertFalse(calls.is_call_line('see x.ps1 for details'))

    def test_same_repository_wins(self):
        candidates = {1: 'repoa/tools/x.ps1', 2: 'repob/tools/x.ps1'}
        self.assertEqual(calls.resolve(candidates, 'repob/tools/caller.ps1'), [2])
        self.assertEqual(sorted(calls.resolve(candidates, 'repoc/tools/caller.ps1')), [1, 2])


class StoreTests(unittest.TestCase):
    """A store with an elevated atom (owner eligible), a not eligible caller, an eligible caller with permission."""

    def setUp(self):
        self.root = tempfile.mkdtemp(prefix='lcm_atoms_')
        os.makedirs(os.path.join(self.root, 'Repo', 'tools'))
        sources = {
            'Admin.ps1': "Write-Output 'admin work'\n",
            'Granted.ps1': "# & Admin.ps1 is mentioned only here\n& (Join-Path $PSScriptRoot 'Admin.ps1')\n",
            'Controlled.ps1': "do.exe \"AdminTool.cmd\" -sync\n",
            'Plain.ps1': "Write-Output 'plain'\n",
        }
        for name, text in sources.items():
            with open(os.path.join(self.root, 'Repo', 'tools', name), 'w', encoding='utf-8') as fh:
                fh.write(text)
        self.db = os.path.join(self.root, 'tools.db')
        conn = sqlite3.connect(self.db)
        store.init_db(conn, workspace_root=self.root)
        store.ensure_store_schema(conn)
        tools = [(1, 'Admin.ps1', 1), (2, 'Granted.ps1', 0), (3, 'Controlled.ps1', 1), (4, 'Plain.ps1', 0)]
        for tool_id, name, level in tools:
            conn.execute('INSERT INTO tools (id, name, short_name, subsystem, category, audience, type, relative_path, admin) '
                         "VALUES (?, ?, ?, 'Repo', 'Utility', 'Developer', 'PowerShell', ?, ?)",
                         (tool_id, name, name[:-4], 'Repo\\tools\\' + name, level))
        conn.execute("INSERT INTO tool_intents (intent_key, goal, executable, script, trampoline, elevated, subsystem) "
                     "VALUES ('admintool', 'admin', 'pwsh.exe', 'Repo/tools/Admin.ps1', 'AdminTool.cmd', 1, 'Repo')")
        conn.execute("INSERT INTO tool_intents (intent_key, goal, executable, script, trampoline, elevated, subsystem) "
                     "VALUES ('plain', 'plain', 'pwsh.exe', 'Repo/tools/Plain.ps1', 'Plain.cmd', 0, 'Repo')")
        conn.execute("CREATE TABLE IF NOT EXISTS tool_atom_permissions (id INTEGER PRIMARY KEY, "
                     "tool_relative_path TEXT, intent_key TEXT)")
        conn.execute("INSERT INTO tool_atom_permissions (tool_relative_path, intent_key) "
                     "VALUES ('Repo\\tools\\Controlled.ps1', 'admintool')")
        store.rebuild_atoms(conn, '2026-12-15 00:00:00')
        calls.refresh_atom_calls(conn, self.root)
        conn.commit()
        conn.close()

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_scan_records_real_calls_only(self):
        conn = sqlite3.connect(self.db)
        rows = conn.execute('SELECT c.caller_tool_id, a.script_path, c.source_line FROM atom_calls c '
                            'JOIN atoms a ON a.atom_id = c.atom_id ORDER BY c.caller_tool_id').fetchall()
        conn.close()
        self.assertEqual(rows, [(2, 'repo/tools/admin.ps1', 2), (3, 'repo/tools/admin.ps1', 1)])

    def test_conflicts_follow_crp343_rules(self):
        rows = {r['script']: r for r in show.load_atoms(self.db)}
        admin = rows['repo/tools/admin.ps1']
        self.assertTrue(admin['elevated'])
        self.assertEqual(admin['level_text'], 'yes')
        self.assertEqual(len(admin['callers']), 2)
        self.assertEqual(len(admin['conflicts']), 1)  # not eligible caller; the eligible caller lists it
        self.assertIn('Granted.ps1', admin['conflicts'][0])
        self.assertEqual(rows['repo/tools/plain.ps1']['conflicts'], [])

    def test_intents_export_carries_level_and_atom(self):
        doc = store.export_intents(self.db)
        item = doc['intents']['admintool']
        self.assertIsNotNone(item['atom_id'])
        self.assertTrue(item['atom_elevated'])
        self.assertEqual((item['tool_level'], item['tool_level_text']), (1, 'yes'))

    def test_page_renders_rows(self):
        page = show.render_page(show.load_atoms(self.db))
        self.assertIn('<meta name="lcm-display-id" content="atoms">', page)
        self.assertIn('repo/tools/admin.ps1', page)
        self.assertNotIn('__DATA__', page)


class RegistrationTests(unittest.TestCase):
    def test_atoms_display_is_registered_everywhere(self):
        # CRP-410: displays are registered once, in the display registry (table standard_displays)
        registry = load('lcm_display_registry', 'lcm_display_registry.py')
        seed = {row[0]: row for row in registry.SEED}
        self.assertEqual(seed['atoms'][3], 'LCM_Inventory/tools/Show-Atoms.py')
        self.assertIn('/atoms', seed['atoms'][7])
        self.assertEqual(seed['atoms'][10], 'tool_intents')
        self.assertEqual(seed['tool_intents'][14], 1)  # renderable: a refresh re-renders it

    def test_tool_intents_shows_level_and_elevation(self):
        text = read('tools/Show-ToolIntents.ps1')
        self.assertIn("sortTable('level')", text)
        self.assertIn("sortTable('elevated')", text)
        self.assertIn('/atoms?atom=', text)
        self.assertNotIn("sortTable('privilege')", text)


class TableScrollTests(unittest.TestCase):
    """T5: the table area is bounded to the window and scrolls, so the horizontal bar is in view."""

    def test_inventory_viewer(self):
        text = read('assets/LCM_INVENTORY_VIEWER.html')
        block = text[text.index('.table-container {'):]
        block = block[:block.index('}')]
        self.assertIn('overflow: auto', block)
        self.assertIn('flex: 1 1 auto', block)
        self.assertIn('min-height: 0', block)
        self.assertIn('html, body { height: 100%; }', text)
        body = text[text.index('        body {'):]
        self.assertIn('overflow: hidden', body[:body.index('}')])

    def test_readiness(self):
        text = read('tools/Show-LCM_Readiness.ps1')
        block = text[text.index('.table-container {'):]
        block = block[:block.index('}')]
        self.assertIn('overflow: auto', block)
        self.assertIn('max-height: calc(100vh', block)

    def test_dates_page_not_wider_than_window(self):
        self.assertNotIn('min-width:1180px', read('assets/CM_CRP_DATES_READONLY.html'))

    def test_standard_stylesheet(self):
        text = read('assets/StandardTableDisplay.css')
        block = text[text.index('.table-container {'):]
        block = block[:block.index('}')]
        self.assertIn('overflow-x: auto', block)


if __name__ == '__main__':
    unittest.main()
