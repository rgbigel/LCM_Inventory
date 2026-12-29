#!/usr/bin/env python3
"""
Module: tests/test_lcm_db_store_after_git.py
Purpose: After a git operation a store is never rebuilt unasked; equal content needs no action (BUG-460).
Path: LCM_Inventory/tests/test_lcm_db_store_after_git.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import os
import shutil
import sqlite3
import sys
import tempfile
import unittest

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import lcm_db_store as store  # noqa: E402


def names(db):
    conn = sqlite3.connect(db)
    try:
        return [r[0] for r in conn.execute('SELECT name FROM proposals ORDER BY name')]
    finally:
        conn.close()


def write(db, *values):
    conn = sqlite3.connect(db)
    with conn:
        conn.execute('CREATE TABLE IF NOT EXISTS proposals (name TEXT)')
        conn.executemany('INSERT INTO proposals VALUES (?)', [(v,) for v in values])
    conn.close()


class AfterGitTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.mkdtemp()
        self.addCleanup(shutil.rmtree, self.folder, True)
        self.db, self.sql = (os.path.join(self.folder, n) for n in ('p.db', 'p.sql'))
        backups, store.BACKUP_DIR = store.BACKUP_DIR, os.path.join(self.folder, 'backups')
        self.addCleanup(setattr, store, 'BACKUP_DIR', backups)
        write(self.db, 'a')
        store.dump('proposals', silent=True, db_path=self.db, sql_path=self.sql)

    def pull(self):
        pulled = os.path.join(self.folder, 'remote.db')
        write(pulled, 'a', 'b')
        store.dump('proposals', silent=True, db_path=pulled, sql_path=self.sql)

    def after(self, *answers):
        replies = iter(answers)
        ask = (lambda prompt: next(replies)) if answers else None
        return store.after_git('proposals', ask, self.db, self.sql, silent=True), names(self.db)

    def test_equal_content_needs_no_action(self):
        self.assertEqual(self.after('r'), ('same', ['a']))

    def test_difference_without_terminal_keeps_the_database(self):
        self.pull()
        self.assertEqual(self.after(), ('kept', ['a']))

    def test_operator_chooses(self):
        self.pull()
        self.assertEqual(self.after('s', 'k'), ('kept', ['a']))
        self.assertEqual(self.after('r'), ('rebuilt', ['a', 'b']))


if __name__ == '__main__':
    unittest.main(verbosity=2)
