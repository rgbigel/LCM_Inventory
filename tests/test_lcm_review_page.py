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

    def test_repositories_come_from_the_specification(self):
        (self.root / 'RepoA').mkdir()
        bundle = self.root / 'LCM_Inventory/docs/Proposals/901_CRP-y'
        bundle.mkdir()
        (bundle / 'Specification CRP-901.md').write_text('Scope: RepoA, Nowhere\n', encoding='utf-8')
        self.assertEqual(page.repositories('CRP-901', self.root), ['RepoA'])

    def test_implement_asks_for_shown_d_rows_and_close_waits(self):
        page.listening = lambda root, now=None: True
        self.addCleanup(setattr, page, 'listening', listening)
        page.act('CRP-900', 'mark', 'd 1,2', self.root)
        page.act('CRP-900', 'implement', '1', self.root)
        request = waiter.wait(self.root, 5, 0.1)
        self.assertEqual((request['action'], request['rows']), ('implement', [1]))
        with self.assertRaises(page.Refused):
            page.act('CRP-900', 'close', 'yes', self.root)

    def test_marks_are_independent_and_leave_the_decisions(self):
        act = lambda action, value='': page.act('CRP-900', action, value, self.root)
        both = lambda: [(r['decision'], r['line']) for r in page.state('CRP-900', self.root)['rows']]
        act('mark', 'd 1')
        act('publish_all')
        act('mark', 'h 1')
        self.assertEqual(both(), [('D', 'PH'), ('', 'P')])
        act('bypass_all')
        self.assertEqual(both(), [('D', 'PHB'), ('', 'PB')])
        self.assertFalse(page.state('CRP-900', self.root)['rows'][0]['pending'])
        act('reset_all')
        self.assertEqual(both(), [('D', 'P'), ('', 'P')])
        act('publish_all')
        self.assertEqual(both(), [('D', ''), ('', '')])

    def test_a_hidden_line_is_not_processed_and_unhide_clears_only_h(self):
        act = lambda action, value='': page.act('CRP-900', action, value, self.root)
        act('mark', 'x 1')
        act('mark', 'b 1')
        act('mark', 'b 1')
        act('mark', 'h 1')
        act('mark', 'p 1')
        act('implement', '1')
        self.assertTrue(page.state('CRP-900', self.root)['rows'][0]['pending'])
        act('unhide_all')
        self.assertEqual(page.state('CRP-900', self.root)['rows'][0]['line'], 'P')

    def test_documents_raises_the_preview_window(self):
        (self.root / 'LCM_Inventory/docs/Proposals/901_CRP-y').mkdir()
        (self.root / 'LCM_Inventory/docs/Proposals/901_CRP-y/Specification CRP-901.md').write_text('x', encoding='utf-8')
        raised = []
        for owner, name, value in ((page.stepper, 'open_preview', lambda *a: 0), (page, 'raise_window', lambda t: raised.append(t) or True)):
            self.addCleanup(setattr, owner, name, getattr(owner, name))
            setattr(owner, name, value)
        page.act('CRP-900', 'documents', '1', self.root)
        self.assertEqual(raised, ['LCM Preview - 901_CRP-y - '])

    def test_a_tool_row_is_left_for_after_closing(self):
        table = self.root / 'LCM_Inventory/docs/Proposals/900_CRP-x/Review Table CRP-900.md'
        table.write_text('| # | Tool | Decision |\n|:--|:--|:--|\n| 1 | a.ps1 | X |\n| 2 | b.ps1 | K |\n', encoding='utf-8', newline='\n')
        self.assertFalse(any(r['pending'] for r in page.state('CRP-900', self.root)['rows']))
        page.act('CRP-900', 'implement', '1', self.root)
        self.assertEqual(page.state('CRP-900', self.root)['rows'][0]['decision'], 'X')
        self.assertTrue(page.state('CRP-900', self.root)['closable'])

    def test_a_row_names_the_open_table_of_its_item(self):
        bundle = self.root / 'LCM_Inventory/docs/Proposals/901_CRP-y'
        bundle.mkdir()
        (bundle / 'Review Table CRP-901.md').write_text('| # | Tool | Decision |\n|:--|:--|:--|\n| 1 | a | K |\n| 2 | b |  |\n', encoding='utf-8', newline='\n')
        rows = page.state('CRP-900', self.root)['rows']
        self.assertEqual(rows[0]['sub'], {'item': 'CRP-901', 'total': 2, 'decided': 1})
        self.assertIsNone(rows[1]['sub'])

    def test_look_closer_is_asked_at_once(self):
        table = self.root / 'LCM_Inventory/docs/Proposals/900_CRP-x/Review Table CRP-900.md'
        table.write_text('Dispositions: **K** keep - **C** look closer\n\n| # | Tool | File | Decision |\n|:--|:--|:--|:--|\n| 1 | a.ps1 | x/a.ps1 |  |\n', encoding='utf-8', newline='\n')
        page.listening = lambda root, now=None: True
        self.addCleanup(setattr, page, 'listening', listening)
        page.act('CRP-900', 'mark', 'c 1', self.root)
        request = waiter.wait(self.root, 5, 0.1)
        self.assertEqual((request['action'], request['rows'], request['target']), ('look', [1], 'x/a.ps1'))

    def test_hide_undecided_hides_only_those_and_still_blocks_close(self):
        page.act('CRP-900', 'mark', 'k 1', self.root)
        page.act('CRP-900', 'hide_undecided', '', self.root)
        self.assertEqual([r['line'] for r in page.state('CRP-900', self.root)['rows']], ['', 'H'])
        self.assertFalse(page.state('CRP-900', self.root)['closable'])

    def test_close_needs_every_decision(self):
        with self.assertRaises(page.Refused):
            page.act('CRP-900', 'close', 'yes', self.root)


listening = page.listening

if __name__ == '__main__':
    unittest.main()
