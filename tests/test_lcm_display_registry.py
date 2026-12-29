"""
Module: tests/test_lcm_display_registry.py
Purpose: Unit tests for CRP-410: display registry (tools/lcm_display_registry.py: seed, load, Back targets, check,
         export), ShowHome rows and page (tools/Show-Home.py) and the shared Back script (assets/lcm-display-nav.js).
Path: LCM_Inventory/tests/test_lcm_display_registry.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-410): stdlib unittest on a throw-away tools.db with a minimal tools table. Run:
  python -I -m unittest discover -s LCM_Inventory/tests -p "test_*.py"
"""

import importlib.util
import json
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


registry = load('lcm_display_registry', 'lcm_display_registry.py')
home = load('show_home', 'Show-Home.py')

# routes the DO daemon served before CRP-410 (hard-coded in daemon.go 10.2.13); the registry must keep them all
FORMER_ROUTES = ['/hub', '/control', '/control_hub', '/cm_control_hub.html', '/dates', '/cm_crp_dates',
                 '/cm_crp_dates.html', '/tools', '/show_tools', '/show_tools.html', '/tool_intents', '/toolintents',
                 '/show_tool_intents', '/show_tool_intents.html', '/intents', '/rules', '/show_rules',
                 '/show_rules.html', '/inventory', '/atoms', '/show_atoms', '/show_atoms.html']


class RegistryTests(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp(prefix='lcm_displays_')
        self.db = os.path.join(self.dir, 'tools.db')
        self.conn = sqlite3.connect(self.db)
        self.conn.execute('CREATE TABLE tools (relative_path TEXT, subsystem TEXT)')
        self.conn.executemany('INSERT INTO tools VALUES (?, ?)', [
            ('LCM_Inventory\\tools\\Show-ToolsExplorer.ps1', 'LCM_Inventory'),
            ('HaSSD06_Inventory\\tools\\Show-HaInventoryApp.ps1', 'HaSSD06'),
        ])
        registry.refresh(self.conn, '2026-12-15 00:00:00', os.path.join(self.dir, 'standard_displays.json'))
        self.conn.commit()

    def tearDown(self):
        self.conn.close()
        shutil.rmtree(self.dir, ignore_errors=True)

    def rows(self):
        return {r['display_id']: r for r in registry.load(self.conn)}

    def test_seed_is_consistent(self):
        self.assertEqual(registry.check(registry.load(self.conn)), [])
        self.assertEqual(len(self.rows()), len(registry.SEED))

    def test_former_routes_are_kept(self):
        routes = [route for r in registry.load(self.conn) for route in r['routes']]
        for route in FORMER_ROUTES:
            self.assertIn(route, routes)

    def test_seed_never_overwrites(self):
        self.conn.execute("UPDATE standard_displays SET title = 'Edited' WHERE display_id = 'tools'")
        registry.ensure_seed(self.conn, '2026-12-15 01:00:00')
        self.assertEqual(self.rows()['tools']['title'], 'Edited')

    def test_back_targets(self):
        rows = self.rows()
        self.assertIsNone(rows['home']['back_url'])
        self.assertEqual(rows['tools']['back_url'], '/home#LCM_Inventory')
        self.assertEqual(rows['ha_inventory']['back_url'], '/home#HaSSD06')
        self.assertEqual(rows['atoms']['back_url'], '/tool_intents')
        self.assertEqual(rows['dates']['back_url'], '/hub')

    def test_check_finds_cycle_unknown_parent_and_duplicate_route(self):
        self.conn.execute("UPDATE standard_displays SET parent_display_id = 'atoms' WHERE display_id = 'tools'")
        self.conn.execute("UPDATE standard_displays SET parent_display_id = 'nowhere' WHERE display_id = 'rules'")
        self.conn.execute("UPDATE standard_displays SET routes = '/hub' WHERE display_id = 'inventory'")
        findings = ' | '.join(registry.check(registry.load(self.conn)))
        self.assertIn('parent cycle', findings)
        self.assertIn('nowhere unknown', findings)
        self.assertIn('/hub also used by', findings)

    def test_export_file(self):
        with open(os.path.join(self.dir, 'standard_displays.json'), encoding='utf-8') as fh:
            doc = json.load(fh)
        ids = [d['display_id'] for d in doc['displays']]
        self.assertEqual(ids[0], 'home')
        self.assertIn('back_url', doc['displays'][1])

    def test_home_rows_and_page(self):
        rows = home.build_rows(self.db, os.path.join(self.dir, 'missing_proposals.db'))
        ids = [r['id'] for r in rows]
        self.assertNotIn('home', ids)
        self.assertEqual(ids[:2], ['tools', 'hub'])
        failure = [r for r in rows if r['id'] == 'failure-analysis'][0]
        self.assertEqual(failure['caller'], 'snapshots')
        page = home.render_page(rows, [{'id': 'abc', 'created': '2026-12-15 00:00:00', 'title': 't'}])
        self.assertIn('<meta name="lcm-display-id" content="home">', page)
        self.assertIn('id="snapshots"', page)
        self.assertNotIn('__DATA__', page)


class NavScriptTests(unittest.TestCase):
    def test_back_script_rules(self):
        with open(os.path.join(INVENTORY, 'assets', 'lcm-display-nav.js'), encoding='utf-8') as fh:
            text = fh.read()
        self.assertIn("meta('lcm-display-parent')", text)  # CRP-410 O4: meta() helper reads the parent
        self.assertIn('btn-back-nav', text)
        self.assertIn("insideModal(el)", text)
        self.assertIn("data-lcm-keep", text)  # CRP-410 O4: marker that keeps a control in place

    def test_daemon_has_no_hard_coded_display_routes(self):
        with open(os.path.join(INVENTORY, 'src', 'do', 'daemon.go'), encoding='utf-8') as fh:
            text = fh.read()
        self.assertNotIn('handleDisplayPage("', text)
        self.assertNotIn('artifactMap := map', text)
        self.assertNotIn('var renderableDisplays', text)


if __name__ == '__main__':
    unittest.main()
