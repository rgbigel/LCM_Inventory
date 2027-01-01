"""Module: tests/test_lcm_review_page.py
Purpose: Tests of tools/lcm_review_page.py and tools/lcm_review_wait.py on a temporary tree (CRP-532).
Path: LCM_Inventory/tests/test_lcm_review_page.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 12:30:00
"""

import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_review_page as page  # noqa: E402
import lcm_review_wait as waiter  # noqa: E402


class ReviewPageTest(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        bundle = self.root / 'LCM_Inventory' / 'docs' / 'Proposals' / '900_CRP-x'
        bundle.mkdir(parents=True)
        (bundle / 'Review Table CRP-900.md').write_text(
            '| # | Item | What | Decision |\n|:--|:--|:--|:--|\n| 1 | CRP-901 | a |  |\n| 2 | CRP-902 | b |  |\n',
            encoding='utf-8', newline='\n')

    def tearDown(self):
        self.temp.cleanup()

    def test_mark_is_all_or_nothing_and_kept_in_the_table(self):
        page.act('CRP-900', 'mark', 'k 1,2 later', self.root)
        self.assertEqual([r['decision'] for r in page.state('CRP-900', self.root)['rows']], ['K: later'] * 2)
        with self.assertRaises(page.Refused):
            page.act('CRP-900', 'mark', 'q 1,2', self.root)

    def test_do_needs_a_listening_ai(self):
        with self.assertRaises(page.Refused):
            page.act('CRP-900', 'do', '1', self.root)
        self.assertEqual(page.state('CRP-900', self.root)['rows'][0]['decision'], '')

    def test_do_reaches_the_waiting_command_once(self):
        page.listening = lambda root, now=None: True
        self.addCleanup(setattr, page, 'listening', listening)
        page.act('CRP-900', 'do', '2', self.root)
        request = waiter.wait(self.root, 5, 0.1)
        self.assertEqual((request['action'], request['target']), ('do', 'CRP-902'))
        self.assertIsNone(waiter.wait(self.root, 0.2, 0.1))

    def test_close_needs_every_decision(self):
        with self.assertRaises(page.Refused):
            page.act('CRP-900', 'close', 'yes', self.root)


listening = page.listening

if __name__ == '__main__':
    unittest.main()
