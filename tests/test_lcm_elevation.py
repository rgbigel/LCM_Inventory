"""Tests of tools/lcm_elevation.py (CRP-511)."""
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'tools'))
import lcm_elevation  # noqa: E402


class ElevationTests(unittest.TestCase):
    def test_grant_revoke_activate(self):
        with tempfile.TemporaryDirectory() as folder:
            db = str(Path(folder) / 'tools.db')
            con = sqlite3.connect(db)
            con.execute('CREATE TABLE tools (relative_path TEXT)')
            con.execute("INSERT INTO tools VALUES ('A\\b.ps1')")
            con.commit()
            con.close()
            run = lambda *a: lcm_elevation.main(list(a) + ['--db', db])
            self.assertEqual(1, run('grant', '--script', 'x.ps1', '--sha256', 'a' * 64))
            self.assertEqual(0, run('grant', '--script', 'a/b.ps1', '--sha256', 'a' * 64))
            self.assertEqual(0, run('revoke', '--script', 'a/b.ps1'))
            self.assertEqual(1, run('revoke', '--script', 'a/b.ps1'))
            self.assertEqual(0, run('activate', '--name', 'Claude Code', '--dialog'))
            self.assertEqual(1, run('activate', '--name', 'Nobody'))


if __name__ == '__main__':
    unittest.main()
