"""Module: tests/test_lcm_open_rows.py
Purpose: Tests of tools/lcm_open_rows.py on a temporary tree (CRP-536).
Path: LCM_Inventory/tests/test_lcm_open_rows.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 14:30:00
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_open_rows as tool  # noqa: E402


class OpenRowsTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        done = self.root / 'LCM_Inventory/docs/Proposals/901_CRP-a'
        running = self.root / 'LCM_Inventory/docs/Proposals/900_CRP-b'
        done.mkdir(parents=True)
        running.mkdir(parents=True)
        (done / 'Walkthrough CRP-901.md').write_text(
            '## Closing\n\n### Result\n\nMet.\n\nOpen points: not run live;\nlong waits.\n', encoding='utf-8')
        self.table = running / 'Review Table CRP-900.md'
        self.table.write_text('Running table: yes\n\n| # | Item | What | Decision |\n|:--|:--|:--|:--|\n'
                              '| 1 | CRP-902 | a | K |\n', encoding='utf-8', newline='\n')

    def tearDown(self):
        self.temp.cleanup()

    def test_open_points_become_undecided_rows_once(self):
        for _ in range(2):
            self.assertEqual(tool.main(['--item', 'CRP-901', '--root', str(self.root)]), 0)
        table = tool.stepper.Table(self.table)
        self.assertEqual([table.row(n)['What'] for n in (2, 3)], ['not run live', 'long waits'])
        self.assertEqual((table.row(2)['From'], table.row(2)['Decision'], len(table.rows)), ('CRP-901', '', 3))
        self.assertEqual(table.row(1)['Decision'], 'K')

    def test_without_one_running_table_nothing_is_written(self):
        self.table.write_text('| # | Decision |\n|:--|:--|\n| 1 |  |\n', encoding='utf-8')
        self.assertEqual(tool.main(['--item', 'CRP-901', '--root', str(self.root)]), 1)


if __name__ == '__main__':
    unittest.main()
