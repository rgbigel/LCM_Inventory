#!/usr/bin/env python3
"""
Module: tests/test_lcm_rule_checks.py
Purpose: Tests of the relevance-checked rule checks (CRP-373).
Path: LCM_Inventory/tests/test_lcm_rule_checks.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-27
"""

import os
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import lcm_rule_checks as checks  # noqa: E402


class RelevanceTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='lcm-rules-')).resolve()
        self.rules = self.root / 'rules'
        self.repo = self.root / 'repo'
        self.rules.mkdir()
        self.repo.mkdir()
        (self.rules / 'r.md').write_text('rule', encoding='utf-8')
        self.items = [checks.check('lf', ['newline-lf'], 'r.md', ('.py',), checks.lf_only)]
        self.state = {}

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_once(self):
        return checks.run_checks(self.repo, self.state, False, self.items, self.rules, elevation=False)[0]

    def test_runs_only_on_change_and_stores_only_passes(self):
        (self.repo / 'a.py').write_bytes(b'x = 1\n')
        self.assertEqual(self.run_once()[1], 'PASS')
        self.assertEqual(self.run_once()[1], 'SKIP')
        (self.repo / 'b.py').write_bytes(b'x = 1\r\n')
        status, findings = self.run_once()[1:]
        self.assertEqual((status, findings), ('FAIL', ['b.py has CRLF line endings']))
        self.assertEqual(self.run_once()[1], 'FAIL')
        (self.repo / 'b.py').write_bytes(b'x = 1\n')
        self.assertEqual(self.run_once()[1], 'PASS')

    def test_rule_change_makes_every_file_relevant(self):
        (self.repo / 'a.py').write_bytes(b'x = 1\n')
        self.run_once()
        (self.rules / 'r.md').write_text('rule 2', encoding='utf-8')
        self.assertEqual(self.run_once()[1], 'PASS')


if __name__ == '__main__':
    unittest.main(verbosity=2)
