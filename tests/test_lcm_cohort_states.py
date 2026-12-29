#!/usr/bin/env python3
"""
Module: tests/test_lcm_cohort_states.py
Purpose: The ledger database accepts a paused review cohort, also after rebuilding an older table (BUG-471).
Path: LCM_Inventory/tests/test_lcm_cohort_states.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import os
import sqlite3
import sys
import unittest

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import lcm_proposal_store as store  # noqa: E402

OLD = """CREATE TABLE proposals (id INTEGER PRIMARY KEY);
CREATE TABLE review_cohorts (cohort_id TEXT PRIMARY KEY, prime_proposal_id INTEGER NOT NULL,
 state TEXT NOT NULL CHECK (state IN ('open', 'held', 'closed')), created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
 closed_at TEXT)"""


class CohortStateTests(unittest.TestCase):
    def test_older_table_is_rebuilt_and_keeps_its_rows(self):
        conn = sqlite3.connect(':memory:')
        conn.executescript(OLD)
        conn.execute("INSERT INTO review_cohorts VALUES ('COH-1', 1, 'closed', 'a', 'b', 'c')")
        store.setup_schema(conn)
        conn.execute("INSERT INTO review_cohorts VALUES ('COH-2', 2, 'paused', 'a', 'b', NULL)")
        self.assertEqual(conn.execute('SELECT cohort_id, state FROM review_cohorts ORDER BY 1').fetchall(),
                         [('COH-1', 'closed'), ('COH-2', 'paused')])
        conn.close()


if __name__ == '__main__':
    unittest.main(verbosity=2)
