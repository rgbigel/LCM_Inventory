#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tests/test_lcm_live_review.py
Purpose: Tests of the guided live review write path used by the live review page (CRP-419): start, record and dispose
         with a Base64 note (--note-b64) on a temporary store and bundle, read back through the data service view
         live_review; an invalid Base64 note is refused.
Path: LCM_Inventory/tests/test_lcm_live_review.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-19 00:00:00
"""

import base64
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.stdout.reconfigure(encoding="utf-8")
TOOLS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
sys.path.insert(0, TOOLS)
import lcm_data_service as svc  # noqa: E402

SPEC = """# Specification: CRP-999

## Live Test

| # | Action | Expected | Gate 0 |
|---:|:---|:---|:---|
| 1 | Open the page | page shows the run | T1 |
| 2 | Answer step 2 | answer recorded | T2 |
"""
NOTE = 'quote " & pipe | caret ^ percent % \u00e4'


class LiveReviewWritePathTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix="lcm-live-review-")
        cls.db = os.path.join(cls.tmp, "proposals.db")
        bundle = os.path.join(cls.tmp, "Proposals", "999_CRP-Test")
        os.makedirs(bundle)
        with open(os.path.join(bundle, "Specification CRP-999.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(SPEC)
        with open(os.path.join(bundle, "Walkthrough CRP-999.md"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write("# Walkthrough: CRP-999\n")
        cls.env = dict(os.environ, LCM_PROPOSALS_DB_PATH=cls.db, LCM_PROPOSALS_DIR=os.path.join(cls.tmp, "Proposals"),
                       PYTHONIOENCODING="utf-8")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)

    def tool(self, *args):
        return subprocess.run([sys.executable, "-I", os.path.join(TOOLS, "lcm_live_review.py")] + list(args),
                              env=self.env, capture_output=True, text=True, encoding="utf-8")

    def test_write_path_with_base64_note(self):
        self.assertEqual(self.tool("start", "CRP-999").returncode, 0)
        b64 = base64.b64encode(NOTE.encode("utf-8")).decode("ascii")
        self.assertEqual(self.tool("record", "CRP-999", "1", "failed", "--note-b64", b64).returncode, 0)
        self.assertEqual(self.tool("dispose", "CRP-999", "1", "fix_now", "--note-b64", b64).returncode, 0)
        self.assertEqual(self.tool("record", "CRP-999", "2", "passed").returncode, 0)
        runs = svc.live_review_view(self.db)["runs"]
        self.assertEqual(len(runs), 1)
        run = runs[0]
        self.assertEqual((run["crp_id"], run["state"]), ("CRP-999", "dispositioned"))
        step1, step2 = run["steps"]
        self.assertEqual((step1["result"], step1["disposition"]), ("failed", "fix_now"))
        self.assertTrue(step1["note"].startswith(NOTE))
        self.assertEqual(step2["result"], "passed")
        bad = self.tool("record", "CRP-999", "2", "passed", "--note-b64", "%%not base64%%")
        self.assertNotEqual(bad.returncode, 0)

    def test_view_without_tables(self):
        empty = os.path.join(self.tmp, "empty.db")
        import sqlite3
        sqlite3.connect(empty).close()
        self.assertEqual(svc.live_review_view(empty), {"runs": []})


class QueryTests(unittest.TestCase):
    def test_view_rows(self):
        self.assertEqual(svc.view_rows("intents", {"intents": {"a": {"goal": "g"}}}), [{"intent": "a", "goal": "g"}])
        self.assertEqual(svc.view_rows("proposals", {"proposals": [{"id": 1}]}), [{"id": 1}])
        self.assertEqual(svc.view_rows("atoms", [{"x": 1}]), [{"x": 1}])

    def test_match_row_tokens(self):
        row = {"crp_id": "CRP-419", "state": "in_progress", "title": "Live display data follow-up", "priority": 5}
        self.assertEqual(svc.match_row(row, ["state:in_progress"]), {"state": "in_progress"})
        self.assertIn("title", svc.match_row(row, ["display"]))
        self.assertIsNone(svc.match_row(row, ["!display"]))
        self.assertIsNone(svc.match_row(row, ["state:!in_progress"]))
        self.assertIsNone(svc.match_row(row, ["display", "missing"]))
        self.assertEqual(svc.match_row(row, []), {})
        self.assertEqual(svc.match_row(row, ["priority:5"]), {"priority": "5"})


if __name__ == "__main__":
    unittest.main(verbosity=2)
