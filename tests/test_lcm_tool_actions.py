"""Module: tests/test_lcm_tool_actions.py
Purpose: Tests of tools/lcm_tool_actions.py on a temporary tree (CRP-529).
Path: LCM_Inventory/tests/test_lcm_tool_actions.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 10:00:00
"""

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_review_table as stepper  # noqa: E402
import lcm_tool_actions as tool  # noqa: E402


class ToolActionsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name).resolve()
        self.write('Repo/tools/Old.ps1', 'x\n')
        self.write('Repo/tools/Caller.ps1', "& (Join-Path $PSScriptRoot 'Old.ps1')\n")
        self.builds = 0
        self.catalog = [
            {'Name': 'Old.ps1', 'ShortName': 'old', 'Aliases': ['o2'], 'RelativePath': 'Repo/tools/Old.ps1'},
            {'Name': 'Caller.ps1', 'ShortName': 'caller', 'Aliases': [], 'RelativePath': 'Repo/tools/Caller.ps1'}]
        self.space = tool.Workspace(self.root, self.catalog, self.build, lambda: [('scheduled task T', 'Old.ps1')])

    def tearDown(self):
        self.temp.cleanup()

    def build(self):
        self.builds += 1

    def write(self, name, text):
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(text.encode('utf-8'))

    def overrides(self):
        return json.loads((self.root / 'LCM_Inventory/config/tool_catalog_overrides.json').read_text('utf-8'))

    def test_add_option_is_stored_and_refuses_other_fields(self):
        tool.add_option(self.space, {'field': 'Role', 'value': 'Helper'})
        stored = self.root / 'LCM_Inventory/config/tool_explorer_added_options.json'
        self.assertEqual(json.loads(stored.read_text('utf-8')), {'Roles': ['Helper']})
        with self.assertRaises(tool.Refused):
            tool.add_option(self.space, {'field': 'Admin', 'value': '1'})

    def test_delete_short_name_keeps_the_last_one(self):
        tool.delete_short_name(self.space, {'targetScript': 'Old.ps1', 'shortName': 'old'})
        self.assertEqual(self.overrides()['Old.ps1'], {'ShortName': 'o2', 'Aliases': []})
        with self.assertRaises(tool.Refused):
            tool.delete_short_name(self.space, {'targetScript': 'Caller.ps1', 'shortName': 'caller'})

    def test_cleanup_deletes_only_files_named_after_the_tool(self):
        self.write('LCM_Inventory/logs/Old-1.log', 'a')
        self.write('LCM_Inventory/logs/VeryOld-1.log', 'a')
        result = tool.cleanup(self.space, {'toolName': 'Old.ps1', 'purgeLogs': True})
        self.assertEqual(result['deletedCount'], 1)
        self.assertTrue((self.root / 'LCM_Inventory/logs/VeryOld-1.log').is_file())

    def test_rename_with_references_changes_nothing_then_applies_the_table(self):
        request = {'oldName': 'Old.ps1', 'newName': 'New.ps1', 'newShortName': 'new',
                   'relativePath': 'Repo/tools/Old.ps1'}
        answer = tool.rename(self.space, request)
        self.assertEqual((answer['status'], answer['count'], self.builds), ('REFERENCES', 2, 0))
        self.assertTrue((self.root / 'Repo/tools/Old.ps1').is_file())
        table = self.root / answer['table']
        with self.assertRaises(tool.Refused):
            tool.apply_table(self.space, table, True)
        stepper.respond(table, 'y')
        stepper.respond(table, 'y')
        stepper.respond(table, 'close yes')
        self.assertEqual(tool.apply_table(self.space, table, False)['status'], 'PLAN')
        self.assertEqual(tool.apply_table(self.space, table, True)['status'], 'RENAMED')
        self.assertTrue((self.root / 'Repo/tools/New.ps1').is_file())
        self.assertIn(b"'New.ps1'", (self.root / 'Repo/tools/Caller.ps1').read_bytes())

    def test_archive_force_moves_the_script(self):
        result = tool.archive(self.space, {'relativePath': 'Repo/tools/Old.ps1', 'force': True})
        self.assertTrue((self.root / result['archiveTarget']).is_file())
        self.assertFalse((self.root / 'Repo/tools/Old.ps1').exists())

    def test_unarchive_brings_the_script_back_and_refuses_a_second_time(self):
        tool.archive(self.space, {'relativePath': 'Repo/tools/Old.ps1', 'force': True})
        result = tool.unarchive(self.space, {'relativePath': 'Repo/tools/Old.ps1'})
        self.assertEqual((result['status'], self.builds), ('UNARCHIVED', 2))
        self.assertEqual((self.root / 'Repo/tools/Old.ps1').read_bytes(), b'x\n')
        with self.assertRaises(tool.Refused):
            tool.unarchive(self.space, {'relativePath': 'Repo/tools/Old.ps1'})


if __name__ == '__main__':
    unittest.main()
