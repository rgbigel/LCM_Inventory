"""Tests of tools/lcm_review_table.py (CRP-518)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_review_table as stepper  # noqa: E402

TABLE = ('# T\r\n\r\n| # | Open point | Choices | Sugg. | Decision |\r\n|---:|:---|:---|:---:|:---:|\r\n'
         '| 1 | delete old files | | D | |\r\n| 2 | check | | K | |\r\n'
         '| 3 | wanted? | **Y** yes - **P** parked | P | |\r\n')


class StepperTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.path = Path(self.folder.name) / 'table.md'
        self.path.write_bytes(TABLE.encode('utf-8'))

    def tearDown(self):
        self.folder.cleanup()

    def answers(self, *lines):
        return [stepper.respond(self.path, line) for line in lines]

    def test_range_custom_choices_and_close(self):
        said = self.answers('y 1-2', 'close', 'y', 'close', 'close yes')
        self.assertIn('Not closed', said[1][0])
        self.assertEqual('Closing hands over:', said[3][0])
        table = stepper.Table(self.path)
        self.assertEqual(['D', 'K', 'P'], [table.row(n)['Decision'] for n in (1, 2, 3)])
        self.assertIn('deletes or removes', table.plan()[0])
        self.assertIn(b'Closed by the operator:', self.path.read_bytes())
        self.assertIn(b'\r\n', self.path.read_bytes())

    def test_yes_picks_the_choice_and_edits_are_read(self):
        stepper.Table(self.path).decide(3, 'YES')
        self.path.write_bytes(self.path.read_bytes().replace(b'| 2 | check |', b'| 2 | checked by hand |'))
        stepper.Table(self.path).decide(2, 'K')
        table = stepper.Table(self.path)
        self.assertEqual('Y', table.row(3)['Decision'])
        self.assertEqual('checked by hand', table.row(2)['Open point'])

    def test_legend_of_the_table_gives_the_choices(self):
        legend = b'Dispositions: **D** work now - **K** keep - **H** hold - **X** withdraw.\r\n\r\n'
        self.path.write_bytes(legend + TABLE.encode('utf-8'))
        table = stepper.Table(self.path)
        self.assertEqual(['D', 'K', 'H', 'X'], list(table.choices(2)))
        self.assertEqual(['Y', 'P'], list(table.choices(3)))
        table.decide(2, 'H')

    def test_row_names_the_documents_of_its_item(self):
        root = Path(self.folder.name)
        bundle = root / 'Repo' / 'docs' / 'Proposals' / '007_CRP-x'
        bundle.mkdir(parents=True)
        for name in ('Walkthrough CRP-007.md', 'Specification CRP-007.md'):
            (bundle / name).write_text('x', encoding='utf-8')
        path = root / 'items.md'
        path.write_text('| # | Item | Decision |\n|---|---|---|\n| 1 | CRP-007 | |\n', encoding='utf-8')
        found = stepper.row_documents(stepper.Table(path), 1, root)
        self.assertEqual(['Specification CRP-007.md', 'Walkthrough CRP-007.md'], [p.name for p in found])

    def test_only_the_preview_windows_of_the_folders_match(self):
        self.assertTrue(stepper.is_preview_of('LCM Preview - 007_CRP-x - Specification CRP-007.md', ['007_CRP-x']))
        self.assertFalse(stepper.is_preview_of('LCM Preview - 007_CRP-xy - a.md', ['007_CRP-x']))
        self.assertFalse(stepper.is_preview_of('007_CRP-x - Visual Studio Code', ['007_CRP-x']))

    def test_do_item_decides_its_row_without_moving_on(self):
        self.path.write_text('| # | Item | Sugg. | Decision |\n|---|---|---|---|\n| 1 | CRP-444 | K | |\n', encoding='utf-8')
        said = stepper.respond(self.path, 'do 444')
        self.assertEqual('D', stepper.Table(self.path).row(1)['Decision'])
        self.assertEqual(1, len(said))

    def test_completed_work_is_done_and_not_handed_over_again(self):
        self.path.write_text('| # | Item | Decision |\n|---|---|---|\n| 1 | CRP-444 | D |\n| 2 | CRP-445 | D |\n', encoding='utf-8')
        self.assertEqual([1], stepper.mark_done(self.path, {444: '2027-01-01'}))
        table = stepper.Table(self.path)
        self.assertEqual('done: completed 2027-01-01', table.row(1)['Decision'])
        self.assertEqual(['D  row 2: '], table.plan())

    def test_wrong_letter_note_waiting_and_jump(self):
        self.answers('z', 'w', 'd 2 repoint the task', 'x 1')
        table = stepper.Table(self.path)
        self.assertEqual(['X', 'D: repoint the task', ''], [table.row(n)['Decision'] for n in (1, 2, 3)])

    def test_state_column_follows_the_ledger(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / 'table.md'
            path.write_text('| # | Item | State | Decision |\n|:--|:--|:--|:--|\n| 1 | CRP-508 | held |  |\n',
                            encoding='utf-8', newline='\n')
            stepper.refresh_states(path, {508: 'in_review'})
            self.assertEqual(stepper.Table(path).row(1)['State'], 'in_review')


if __name__ == '__main__':
    unittest.main()
