#!/usr/bin/env python3
"""
Module: tests/test_lcm_readiness.py
Purpose: Bundle documents required per forward transition (BUG-467).
Path: LCM_Inventory/tests/test_lcm_readiness.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import os
import shutil
import sys
import tempfile
import unittest

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import lcm_readiness as readiness  # noqa: E402


class ReadinessTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        for name, text in (('Specification CRP-1.md', 'x'), ('Walkthrough CRP-1.md', 'Not written yet: later')):
            with open(os.path.join(self.folder, name), 'w', encoding='utf-8') as handle:
                handle.write(text)

    def check(self, state):
        return readiness.problems({'CRP-1': self.folder}, state, rules=False, repos=[])

    def test_unwritten_documents_block_from_verified_on(self):
        self.assertEqual(self.check('in_progress'), [])
        for state in ('verified', 'in_review', 'completed'):
            self.assertEqual(self.check(state), ['CRP-1: Walkthrough CRP-1.md is not written'])
        self.assertEqual(self.check('held'), [])

    def test_specification_is_required(self):
        os.remove(os.path.join(self.folder, 'Specification CRP-1.md'))
        self.assertEqual(self.check('in_progress'), ['CRP-1: no Specification'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
