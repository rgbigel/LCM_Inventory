"""Tests of tools/lcm_closing.py (BUG-513)."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_closing  # noqa: E402


class ClosingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name)
        self.bundle = self.root / 'Repo' / 'docs' / 'Proposals' / '007_CRP-x'
        self.bundle.mkdir(parents=True)
        self.walk = self.bundle / 'Walkthrough CRP-007.md'
        self.spec = self.bundle / 'Specification CRP-007.md'
        self.spec.write_text('Status: Suggested  \nPlan-State: suggested\n', encoding='utf-8')

    def tearDown(self):
        self.temp.cleanup()

    def test_refused_without_result(self):
        for text in ('# W\n', '# W\n\n## Closing\n\n### Result\n\n'):
            self.walk.write_text(text, encoding='utf-8')
            self.assertIn('Result', lcm_closing.check('CRP-007', self.root))

    def test_two_folders_refused(self):
        self.walk.write_text('## Closing\n### Result\nmet\n', encoding='utf-8')
        (self.root / 'Other' / 'docs' / 'Proposals' / '007_CRP-x').mkdir(parents=True)
        self.assertIn('more than one document folder', lcm_closing.check('CRP-007', self.root))

    def test_record_and_status(self):
        self.walk.write_text('# W\n\n## Closing\n### Result\nmet\n\n## Later\nx\n', encoding='utf-8')
        self.assertEqual('', lcm_closing.check('CRP-007', self.root))
        for stamp in ('2026-01-01 10:00:00', '2026-01-02 10:00:00'):
            lcm_closing.write('CRP-007', 'Repo abc', 'op', stamp, self.root)
        text = self.walk.read_text(encoding='utf-8')
        self.assertEqual(1, text.count('### Completion record'))
        self.assertIn('Completed: 2026-01-02 10:00:00', text)
        self.assertLess(text.index('Completion record'), text.index('## Later'))
        self.assertEqual('Status: Completed  \nPlan-State: completed\n', self.spec.read_text(encoding='utf-8'))


if __name__ == '__main__':
    unittest.main()
