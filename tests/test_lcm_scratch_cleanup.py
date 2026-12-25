#!/usr/bin/env python3
"""
Module: tests/test_lcm_scratch_cleanup.py
Purpose: Tests of the scratch cleanup (CRP-448): age limit, kept items, users (scheduled task, link), removal of items
         only referenced by removed ones, links removed without following, references of unfinished proposals.
Path: LCM_Inventory/tests/test_lcm_scratch_cleanup.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-24
"""

import os
import shutil
import sys
import tempfile
import time
import unittest
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'tools'))
import lcm_scratch_cleanup as cleanup  # noqa: E402

OLD = time.time() - 30 * 86400


class ScratchCleanupTests(unittest.TestCase):
    def setUp(self):
        self.root = Path(tempfile.mkdtemp(prefix='lcm-scratch-')).resolve()
        self.scratch = self.root / 'LCM_Inventory' / 'scratch'
        self.scratch.mkdir(parents=True)

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def file(self, rel, old=True, base=None):
        path = (base or self.scratch) / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text('x', encoding='utf-8')
        if old:
            os.utime(path, (OLD, OLD))
        return path

    def names(self, items):
        return [p.relative_to(self.scratch).as_posix() for p in items]

    def test_age_and_kept_items(self):
        self.file('old.py')
        self.file('new.py', old=False)
        self.file('db-backups/a.sql', old=False)
        self.file('claude/proj/old-session/out.txt')
        self.file('claude/proj/new-session/out.txt', old=False)
        self.file('BC_Review/BCR-1/x.json')
        remove, _ = cleanup.plan(self.root, 7, '', True, [])
        self.assertEqual(self.names(remove), ['claude/proj/old-session', 'old.py'])
        remove, _ = cleanup.plan(self.root, 7, '', False, [])
        self.assertIn('BC_Review/BCR-1', self.names(remove))

    def test_scheduled_task_keeps_its_file(self):
        used = self.file('tool/run.py')
        tasks = os.path.normcase('<Arguments>' + str(used) + ' 240</Arguments><Command>' + str(used) + '</Command>')
        remove, kept = cleanup.plan(self.root, 7, tasks, False, [])
        self.assertEqual(remove, [])
        self.assertEqual(kept[0][1], 'used by a scheduled task')

    def test_links_decide_about_referenced_items(self):
        target = self.file('shared/data.txt', old=False).parent
        outside = self.file('keep.txt', base=self.root).parent
        self.file('session/a.txt')
        try:
            os.symlink(target, self.scratch / 'session' / 'to-shared', target_is_directory=True)
            os.symlink(outside / 'keep.txt', self.scratch / 'session' / 'to-outside')
        except OSError:
            self.skipTest('links cannot be created here')
        remove, _ = cleanup.plan(self.root, 7, '', False, [])
        self.assertEqual(self.names(remove), ['session', 'shared'])
        for unit in remove:
            cleanup.delete(unit)
        self.assertTrue((outside / 'keep.txt').exists())

    def test_link_from_a_remaining_item_keeps_the_target(self):
        target = self.file('shared/data.txt').parent
        self.file('young/a.txt', old=False)
        try:
            os.symlink(target, self.scratch / 'young' / 'to-shared', target_is_directory=True)
        except OSError:
            self.skipTest('links cannot be created here')
        remove, kept = cleanup.plan(self.root, 7, '', False, [])
        self.assertEqual(remove, [])
        self.assertEqual(kept[0][1], 'a remaining link points into it')

    def test_unfinished_items_keep_what_they_refer_to(self):
        self.file('CRP-358/note.txt')
        self.file('complete_324.py')
        self.file('poster/a.svg')
        self.file('poster-old/a.svg')
        self.file('free.py')
        items = [('CRP-358', 'held text'), ('CRP-500', 'uses complete_324.py and lcm_inventory/scratch/poster/a.svg')]
        remove, kept = cleanup.plan(self.root, 7, '', False, items)
        self.assertEqual(self.names(remove), ['free.py', 'poster-old'])
        self.assertEqual(sorted(why for _, why in kept),
                         ['referred to by unfinished CRP-358', 'referred to by unfinished CRP-500',
                          'referred to by unfinished CRP-500'])

    def test_temporary_copies_go_after_a_push(self):
        self.file('db-backups/before.sql', old=False)
        self.file('db-dumps/kept-for-open.sql', old=False)
        self.file('CRP-358/copy.db', old=False)
        self.file('CRP-500/copy.db', old=False)
        items = [('CRP-500', 'restore from scratch/db-dumps/kept-for-open.sql')]
        remove, _ = cleanup.plan(self.root, 7, '', False, items, {'358'}, time.time() + 60)
        self.assertEqual(self.names(remove), ['CRP-358', 'db-backups/before.sql'])
        remove, _ = cleanup.plan(self.root, 7, '', False, items, set(), 0.0)
        self.assertEqual(remove, [])

    def test_only_worktree_entries_of_removed_items_are_dropped(self):
        entries = self.root / 'repo' / '.git' / 'worktrees'
        for name, place in (('mine', self.scratch / 'old' / '.git'), ('other', self.root / 'offline' / '.git')):
            (entries / name).mkdir(parents=True)
            (entries / name / 'gitdir').write_text(str(place) + '\n', encoding='utf-8')
        dropped = cleanup.drop_worktree_entries(self.root, [self.scratch / 'old'])
        self.assertEqual(dropped, ['repo/mine'])
        self.assertTrue((entries / 'other').is_dir())

    def test_cohort_folders_stay_while_a_cohort_is_open(self):
        self.file('BC_Review/BCR-Cohort-0a1b/x.json')
        self.file('BC_Review/COH-331/x.json')
        remove, kept = cleanup.plan(self.root, 7, '', False, [], cohort_open=True)
        self.assertEqual(remove, [])
        self.assertEqual({why for _, why in kept}, {'a cohort is open'})
        remove, _ = cleanup.plan(self.root, 7, '', False, [], cohort_open=False)
        self.assertEqual(self.names(remove), ['BC_Review/BCR-Cohort-0a1b', 'BC_Review/COH-331'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
