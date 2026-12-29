"""
Module: tests/test_show_data_design.py
Purpose: Tests of the data design display (CRP-411).
Path: LCM_Inventory/tests/test_show_data_design.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-26 00:00:00
"""

import importlib.util
import os
import sqlite3
import tempfile
import unittest

TOOL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tools', 'Show-DataDesign.py')
SPEC = importlib.util.spec_from_file_location('show_data_design', TOOL)
tool = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(tool)


class DataDesignDisplay(unittest.TestCase):
    def test_documents_are_grouped_by_subsystem_and_rendered(self):
        with tempfile.TemporaryDirectory() as root:
            for repo in ('LCM_Inventory', 'LCM_Supervision_Inventory'):
                os.makedirs(os.path.join(root, repo, 'docs'))
                with open(os.path.join(root, repo, 'docs', 'DataDesign-X.md'), 'w', encoding='utf-8') as fh:
                    fh.write('# T\n\n| a | b |\n|---|---|\n| <x> | `y` |\n')
            found = tool.collect(root)
            self.assertEqual(sorted(found), ['LCM_Inventory', 'LCM_Supervision'])
            page = tool.render_page(found)
            self.assertIn('<section id="LCM_Supervision">', page)
            self.assertIn('<td>&lt;x&gt;</td><td><code>y</code></td>', page)

    def test_live_schema_lists_tables_columns_and_row_counts(self):
        with tempfile.TemporaryDirectory() as root:
            os.makedirs(os.path.join(root, 'LCM_Supervision_Inventory', 'data'))
            con = sqlite3.connect(os.path.join(root, 'LCM_Supervision_Inventory', 'data', 's.db'))
            con.execute('CREATE TABLE t (id INTEGER PRIMARY KEY, name TEXT NOT NULL)')
            con.execute("INSERT INTO t (name) VALUES ('a')")
            con.commit()
            con.close()
            databases = tool.collect_databases(root)
            self.assertEqual(databases['LCM_Supervision'][0][1],
                             [('t', 1, [('id', 'INTEGER', 'yes', '', ''), ('name', 'TEXT', '', 'yes', '')], [])])
            page = tool.render_page({}, databases)
            self.assertIn('<code>t</code> &middot; 1 rows &middot; 2 columns', page)
            self.assertIn('href="/data_design?subsystem=LCM_Supervision"', page)

    def test_sub_tables_nest_under_their_parent_with_descriptions(self):
        schema = [('child', 0, [('p_id', 'TEXT', '', '', 'parent.id')], ['parent']),
                  ('parent', 2, [('id', 'TEXT', 'yes', '', '')], [])]
        page = tool.schema_html('R/data/x.db', schema, {('child', 'p_id'): 'the parent'})
        self.assertLess(page.index('<code>parent</code>'), page.index('<code>child</code>'))
        self.assertIn('<td>parent.id</td><td>the parent</td>', page)
        self.assertNotIn('without relations', page)


if __name__ == '__main__':
    unittest.main()
