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
        feed = iter(lines)
        return stepper.run(self.path, lambda prompt: next(feed))

    def test_range_custom_choices_and_close(self):
        self.answers('y 1-2', 'close', 'y', 'close', 'yes')
        table = stepper.Table(self.path)
        self.assertEqual(['D', 'K', 'P'], [table.row(n)['Decision'] for n in (1, 2, 3)])
        self.assertIn('deletes or removes', table.plan()[0])
        self.assertIn(b'Closed by the operator:', self.path.read_bytes())
        self.assertIn(b'\r\n', self.path.read_bytes())

    def test_wrong_letter_note_waiting_and_jump(self):
        self.answers('z', 'w', 'd 2 repoint the task', 'n 1', 'x', 'q')
        table = stepper.Table(self.path)
        self.assertEqual(['X', 'D: repoint the task', ''], [table.row(n)['Decision'] for n in (1, 2, 3)])


if __name__ == '__main__':
    unittest.main()
