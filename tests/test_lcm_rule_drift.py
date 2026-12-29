#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tests/test_lcm_rule_drift.py
Purpose: Tests of the Content-Since part of the rule drift check (CRP-412, RULE-DOC-003): rule text extraction across
         header layouts, first fill from a git history, maintenance against the accepted state of the previous
         version (text change -> Version, header-only change -> unchanged; a checkpoint commit with unreviewed text
         under the old Version is skipped, BUG-446), findings.
Path: LCM_Inventory/tests/test_lcm_rule_drift.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
import lcm_rule_drift as drift  # noqa: E402

OLD_LAYOUT = """---
name: X
---
<!-- ANTIGRAVITY RULE -->
# File: X.md

Module: X
Version: 7.0.0
Date: 2026-12-29 18:45:17

## Rule
- **RULE-X-001** be precise.
"""
BR = "\x20\x20"  # Markdown line break of the header fields (written as escapes: editors strip trailing blanks)
NEW_LAYOUT = ("---\nname: X\n---\n# File: X.md\n\nModule: X" + BR + "\nPurpose: test" + BR + "\nVersion: 10.8.0" + BR
              + "\nDate: 2026-11-01\n\n---\n\n## Rule\n- **RULE-X-001** be precise.\n")


def run(repo, *args):
    subprocess.run(["git", "-C", str(repo)] + list(args), check=True, capture_output=True)


class ContentSinceTests(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp(prefix="lcm-rule-drift-"))
        self.repo = self.tmp / "LCM_AI"
        (self.repo / ".agents" / "rules").mkdir(parents=True)
        (self.repo / ".claude" / "rules").mkdir(parents=True)
        run(self.repo, "init", "-q")
        run(self.repo, "config", "user.email", "test@example.invalid")
        run(self.repo, "config", "user.name", "test")
        self.rel = ".agents/rules/X.md"
        self.path = self.repo / self.rel

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def commit(self, text, message):
        self.path.write_text(text, encoding="utf-8", newline="\n")
        run(self.repo, "add", "-A")
        run(self.repo, "commit", "-q", "-m", message)

    def test_rule_body_ignores_header_layouts(self):
        self.assertEqual(drift.rule_body(OLD_LAYOUT), drift.rule_body(NEW_LAYOUT))
        self.assertTrue(drift.rule_body(NEW_LAYOUT).startswith("## Rule"))
        self.assertEqual(drift.rule_body(NEW_LAYOUT.replace("Version: 10.8.0", "Version: 10.8.1")),
                         drift.rule_body(NEW_LAYOUT))

    def test_fill_from_history(self):
        self.commit(OLD_LAYOUT.replace("be precise", "be exact"), "first")
        self.commit(OLD_LAYOUT, "text change in 7.0.0")
        self.commit(NEW_LAYOUT, "header only")
        value, evidence = drift.content_since_history(self.repo, self.rel)
        self.assertEqual(value, "7.0.0")
        self.assertIn("X.md", evidence)

    def test_fill_unchanged_back_to_first_revision(self):
        self.commit(OLD_LAYOUT, "first")
        self.commit(NEW_LAYOUT, "header only")
        value, _ = drift.content_since_history(self.repo, self.rel)
        self.assertEqual(value, "<= 7.0.0" + drift.NOT_TRACED)

    def test_maintenance_against_head(self):
        filled = drift.set_content_since(NEW_LAYOUT, "7.0.0")
        self.assertIn("Version: 10.8.0  \nContent-Since: 7.0.0  \n", filled)
        self.commit(filled, "filled")
        self.assertEqual(drift.content_since_findings(self.repo), [])
        header_only = filled.replace("Version: 10.8.0", "Version: 10.8.1")
        self.path.write_text(header_only, encoding="utf-8", newline="\n")
        self.assertEqual(drift.content_since_findings(self.repo), [])
        text_change = header_only.replace("be precise", "be very precise")
        self.path.write_text(text_change, encoding="utf-8", newline="\n")
        findings = drift.content_since_findings(self.repo)
        self.assertEqual(len(findings), 1)
        self.assertIn("expected 10.8.1", findings[0])
        self.assertEqual(drift.update_content_since(self.repo), 1)
        self.assertEqual(drift.content_since_of(self.path.read_text(encoding="utf-8")), "10.8.1")
        self.assertEqual(drift.content_since_findings(self.repo), [])

    def test_checkpoint_commit_with_unreviewed_text(self):
        # BUG-446: a checkpoint commit carries changed rule text under the old Version; the review acceptance then
        # raises Version and Content-Since together. Neither state may be a finding.
        accepted = drift.set_content_since(NEW_LAYOUT, "10.8.0")
        self.commit(accepted, "accepted 10.8.0")
        unreviewed = accepted.replace("be precise", "be very precise")
        self.commit(unreviewed, "checkpoint (pre-push sync)")
        raised = unreviewed.replace("Version: 10.8.0", "Version: 10.8.1").replace("Content-Since: 10.8.0",
                                                                                  "Content-Since: 10.8.1")
        self.path.write_text(raised, encoding="utf-8", newline="\n")
        self.assertEqual(drift.content_since_findings(self.repo), [])
        self.assertEqual(drift.update_content_since(self.repo), 0)
        self.commit(raised, "accepted 10.8.1")
        self.assertEqual(drift.content_since_findings(self.repo), [])
        kept = raised.replace("Content-Since: 10.8.1", "Content-Since: 10.8.0")
        self.path.write_text(kept, encoding="utf-8", newline="\n")
        findings = drift.content_since_findings(self.repo)
        self.assertEqual(len(findings), 1)
        self.assertIn("expected 10.8.1 (rule text changed against the accepted 10.8.0)", findings[0])

    def test_missing_line_only_reported_after_fill(self):
        self.commit(NEW_LAYOUT, "not filled")
        self.assertEqual(drift.content_since_findings(self.repo), [])
        new_rel = self.repo / ".agents" / "rules" / "Y.md"
        new_rel.write_text(NEW_LAYOUT, encoding="utf-8", newline="\n")
        findings = drift.content_since_findings(self.repo)
        self.assertEqual(len(findings), 1)
        self.assertIn("Y.md: no Content-Since line", findings[0])


if __name__ == "__main__":
    unittest.main(verbosity=2)
