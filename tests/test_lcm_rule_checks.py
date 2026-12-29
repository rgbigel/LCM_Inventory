#!/usr/bin/env python3
"""
Module: tests/test_lcm_rule_checks.py
Purpose: Tests of the relevance-checked rule checks (CRP-373).
Path: LCM_Inventory/tests/test_lcm_rule_checks.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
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
        self.items = [checks.check('cmd-ascii', ['ascii-default'], 'r.md', ('.py',), checks.cmd_ascii)]
        self.state = {}

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def run_once(self):
        return checks.run_checks(self.repo, self.state, False, self.items, self.rules, elevation=False, records=False)[0]

    def test_runs_only_on_change_and_stores_only_passes(self):
        (self.repo / 'a.py').write_bytes(b'x = 1\n')
        self.assertEqual(self.run_once()[1], 'PASS')
        self.assertEqual(self.run_once()[1], 'SKIP')
        (self.repo / 'b.py').write_bytes('x = "ä"\n'.encode('utf-8'))
        status, findings = self.run_once()[1:]
        self.assertEqual((status, findings), ('FAIL', ['b.py has non-ASCII characters']))
        self.assertEqual(self.run_once()[1], 'FAIL')
        (self.repo / 'b.py').write_bytes(b'x = 1\n')
        self.assertEqual(self.run_once()[1], 'PASS')

    def test_rule_change_makes_every_file_relevant(self):
        (self.repo / 'a.py').write_bytes(b'x = 1\n')
        self.run_once()
        (self.rules / 'r.md').write_text('rule 2', encoding='utf-8')
        self.assertEqual(self.run_once()[1], 'PASS')

    def test_line_endings_are_repaired_not_reported(self):
        (self.repo / 'c.py').write_bytes(b'x = 1\r\n')
        checks.repair_line_endings(self.repo)
        self.assertEqual((self.repo / 'c.py').read_bytes(), b'x = 1\n')


class RuleTagTests(unittest.TestCase):
    def test_every_entry_is_numbered_once_and_tagged(self):
        entries = checks.rule_entries()
        self.assertEqual([e['id'] for e in entries if not e['status']], [])
        ids = [e['id'] for e in entries]
        self.assertEqual(sorted({i for i in ids if ids.count(i) > 1}), [])
        known = {item['name'] for item in checks.CHECKS + checks.RECORD_CHECKS} | {checks.ELEVATION['name']}
        self.assertEqual([e['id'] for e in entries if e['status'].startswith('check: ') and e['status'][7:] not in known], [])

class RecordCheckTests(unittest.TestCase):
    def test_bundle_and_receipt_findings(self):
        items = {'001_CRP-A': b'x', 'loose': b'x', '002_BUG-B': b''}
        self.assertEqual(checks.bundle_layout(items), ['002_BUG-B: no Specification document',
                                                       'loose: folder is not <nnn>_<CRP|BUG>-<Slug>'])
        self.assertEqual(checks.receipt_fields({'r.json': b'{"Timestamp": 1, "Reviewer": 1, "CommitSha": 1, "Message": 1}'}),
                         ['r.json: lacks ReviewResult'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
