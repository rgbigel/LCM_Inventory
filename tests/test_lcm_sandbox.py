"""Tests of tools/lcm_sandbox.py on temporary trees (CRP-253).

Module: tests/test_lcm_sandbox.py
Purpose: Guard, rewrite, init / transfer / pull round trip and link-safe clearing.
Path: LCM_Inventory/tests/test_lcm_sandbox.py
Authors: Rolf, Claude (Anthropic)
Version: 10.8.0
Date: 2026-12-28
"""

import importlib.util
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / 'tools' / 'lcm_sandbox.py'
sys.dont_write_bytecode = True
SPEC = importlib.util.spec_from_file_location('lcm_sandbox', SOURCE)
sandbox = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(sandbox)

TOOL = "root = $env:Git_Root\nport = 9876\nkey = 'do.key'\nhome = 'D:\\Git_Repositories'\none\ntwo\nthree\nlast = 1\n"


def run_git(folder, *args):
    subprocess.run(['git', '-C', str(folder), '-c', 'user.name=t', '-c', 'user.email=t@t'] + list(args),
                   check=True, capture_output=True)


class SandboxTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(ignore_cleanup_errors=True)
        base = Path(self.temp.name)
        self.live = base / 'live' / 'Git_Repositories'
        repo = self.live / 'Repo'
        repo.mkdir(parents=True)
        (repo / 'tool.ps1').write_text(TOOL, encoding='utf-8', newline='\n')
        (repo / 'data').mkdir()
        (repo / 'data' / 'ledger.txt').write_text('port 9876\n', encoding='utf-8')
        run_git(repo, 'init', '-q')
        run_git(repo, 'config', 'user.name', 't')
        run_git(repo, 'config', 'user.email', 't@t')
        run_git(repo, 'config', 'core.autocrlf', 'false')
        run_git(repo, 'remote', 'add', 'origin', 'https://example.invalid/repo.git')
        run_git(repo, 'add', '-A')
        run_git(repo, 'commit', '-qm', 'base')
        self.box = base / 'box' / 'Git_Repositories'
        shutil.copytree(self.live, self.box)
        self.target = base / 'transfer' / 'Git_Repositories'
        self.memory = base / 'memory'
        self.live_memory = base / 'live-memory'

    def tearDown(self):
        self.temp.cleanup()

    def start(self):
        return sandbox.init(self.box, build=False, memory_dir=self.memory)

    def test_guard_refuses_live_system_and_transfer(self):
        live = 'D:/Git_Repositories'
        for root in ('D:/Git_Repositories', 'D:/copy/Git_Repositories', 'C:/Git_Repositories',
                     'J:/Git_Repositories', 'F:/elsewhere', 'F:/sub/Git_Repositories'):
            with self.assertRaises(sandbox.SandboxError):
                sandbox.check_sandbox_target(root, live=live, system='C:')

    def test_tool_db_is_moved_and_restored(self):
        folder = self.box / 'LCM_Inventory' / 'data' / 'tools'
        folder.mkdir(parents=True)
        value = 'D:\\Tools\\Python314\\python.exe'
        con = sandbox.sqlite3.connect(folder / 'tools.db')
        con.execute('CREATE TABLE runtimes (runtime_key TEXT, executable_path TEXT, admin INTEGER)')
        con.execute('INSERT INTO runtimes VALUES (?, ?, 1)', ('python', value))
        con.commit()
        con.close()

        def read():
            con = sandbox.sqlite3.connect(folder / 'tools.db')
            row = con.execute('SELECT executable_path, admin FROM runtimes').fetchone()
            con.close()
            return row

        sandbox.rewrite_tool_db(self.box, lambda text: sandbox.rewrite(text, sandbox.rules('F:')))
        self.assertEqual(read(), ('F:\\Tools\\Python314\\python.exe', 1))
        sandbox.rewrite_tool_db(self.box, lambda text: sandbox.to_live('', text, ['F:']))
        self.assertEqual(read(), (value, 1))

    def test_move_and_live_form_cover_both_drives(self):
        moved = sandbox.rewrite("F:\\Git_Repositories\\x F:/Tools F:\\Other", sandbox.move_rules('F:', 'G:'))
        self.assertEqual(moved, "G:\\Git_Repositories\\x G:/Tools F:\\Other")
        self.assertEqual(sandbox.to_live('a.ps1', moved, ['F:', 'G:']),
                         "D:\\Git_Repositories\\x D:/Tools F:\\Other")

    def test_rewrite_and_reverse(self):
        changed = sandbox.rewrite("$env:Git_Root 9876 98765 do.key d:/Git_Repositories D:\\\\Tools D:\\Other",
                                  sandbox.rules('F:'))
        self.assertEqual(changed, "$env:Sandbox_Root 8876 98765 do-sandbox.key F:/Git_Repositories "
                                  "F:\\\\Tools D:\\Other")
        self.assertIn('Git_Root 9876', sandbox.rewrite(changed, sandbox.reverse_rules('F:')))

    def test_init_applies_safeguards_and_keeps_data(self):
        marker = self.start()
        text = (self.box / 'Repo' / 'tool.ps1').read_text(encoding='utf-8')
        self.assertIn('Sandbox_Root', text)
        self.assertIn('8876', text)
        self.assertEqual((self.box / 'Repo' / 'data' / 'ledger.txt').read_text(encoding='utf-8'), 'port 9876\n')
        remotes = subprocess.run(['git', '-C', str(self.box / 'Repo'), 'remote'], capture_output=True, text=True)
        self.assertEqual(remotes.stdout.strip(), '')
        self.assertIn('origin', marker['repos']['Repo']['remotes'])
        with self.assertRaises(sandbox.SandboxError):
            self.start()

    def change_in_sandbox(self):
        path = self.box / 'Repo' / 'tool.ps1'
        path.write_text(path.read_text(encoding='utf-8').replace('last = 1', 'last = 2'), encoding='utf-8',
                        newline='\n')
        (self.box / 'Repo' / 'new.ps1').write_text('url = 8876\n', encoding='utf-8', newline='\n')
        self.memory.joinpath('note.md').write_text('learned\n', encoding='utf-8')

    def test_round_trip_merges_and_keeps_live_work(self):
        self.start()
        self.change_in_sandbox()
        sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        live_tool = self.live / 'Repo' / 'tool.ps1'
        live_tool.write_text(TOOL.replace('one', 'ONE live'), encoding='utf-8', newline='\n')
        asked = []
        sandbox.pull(self.target, self.live, 'merge', lambda text: asked.append(text) or False,
                     memory_dir=self.live_memory)
        result = live_tool.read_text(encoding='utf-8')
        self.assertIn('ONE live', result)
        self.assertIn('last = 2', result)
        self.assertIn('$env:Git_Root', result)
        self.assertNotIn('8876', result)
        self.assertEqual((self.live / 'Repo' / 'new.ps1').read_text(encoding='utf-8'), 'url = 9876\n')
        self.assertEqual(len(asked), 1)
        self.assertEqual(sandbox.OUTSIDE, ('Tools', 'OneDrive\\cmd'))
        self.assertFalse((self.live_memory / 'note.md').exists())
        with self.assertRaises(sandbox.SandboxError):
            sandbox.pull(self.target, self.live, 'merge', lambda text: True, memory_dir=self.live_memory)

    def test_tool_is_not_translated_and_translations_are_listed(self):
        tool = self.live / 'Repo' / 'LCM_Inventory'
        self.assertFalse(tool.exists())
        self.assertEqual(sandbox.translated_lines('a', 'x = 1\n', 'x = 1\nport = 8876\n', sandbox.reverse_rules('F:')),
                         ['a: port = 8876  ->  port = 9876'])
        self.assertEqual(sandbox.translated_lines(sandbox.SELF, None, 'port = 8876\n', []), [])
        self.assertTrue(sandbox.excluded('docs/Proposals/_blobs/001_CRP-001/details.md'))

    def test_state_file_keeps_history(self):
        self.start()
        marker = sandbox.read_marker(self.box)
        self.assertEqual((marker['state'], [item['action'] for item in marker['history']]), ('active', ['init']))
        self.change_in_sandbox()
        sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        self.assertEqual(sandbox.read_marker(self.target)['state'], 'transferred')
        self.assertIn('transfer to', sandbox.describe(sandbox.read_marker(self.box)))
        sandbox.deinit(self.box)
        self.assertFalse((self.box / sandbox.MARKER).exists())
        self.assertTrue((self.box / 'LCM_Inventory' / 'data' / 'sandbox_history.json').is_file())

    def test_transfer_warns_about_system_configuration(self):
        repo = self.box / 'SystemConfiguration'
        repo.mkdir()
        (repo / 'keep.ps1').write_text('$r = $env:Git_Root\n', encoding='utf-8', newline='\n')
        run_git(repo, 'init', '-q')
        run_git(repo, 'config', 'user.name', 't')
        run_git(repo, 'config', 'user.email', 't@t')
        self.start()
        self.assertIn('Sandbox_Root', (repo / 'keep.ps1').read_text(encoding='utf-8'))
        (repo / 'Install-Thing.ps1').write_text('install\n', encoding='utf-8')
        said = []
        original, sandbox.say = sandbox.say, said.append
        try:
            sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        finally:
            sandbox.say = original
        self.assertIn('  A Install-Thing.ps1', said)

    def test_clash_changes_nothing(self):
        self.start()
        self.change_in_sandbox()
        sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        live_tool = self.live / 'Repo' / 'tool.ps1'
        live_tool.write_text(TOOL.replace('last = 1', 'last = 3'), encoding='utf-8', newline='\n')
        with self.assertRaises(sandbox.SandboxError):
            sandbox.pull(self.target, self.live, 'merge', lambda text: True, memory_dir=self.live_memory)
        self.assertFalse((self.live / 'Repo' / 'new.ps1').exists())

    def test_replace_saves_the_live_file(self):
        self.start()
        self.change_in_sandbox()
        sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        live_tool = self.live / 'Repo' / 'tool.ps1'
        live_tool.write_text('defective\n', encoding='utf-8', newline='\n')
        sandbox.pull(self.target, self.live, 'replace', lambda text: False, memory_dir=self.live_memory)
        self.assertIn('last = 2', live_tool.read_text(encoding='utf-8'))
        saved = list((self.live / 'LCM_Inventory' / 'scratch').rglob('tool.ps1'))
        self.assertEqual(saved[0].read_text(encoding='utf-8'), 'defective\n')

    def test_deinit_restores(self):
        self.start()
        sandbox.deinit(self.box)
        self.assertEqual((self.box / 'Repo' / 'tool.ps1').read_text(encoding='utf-8'), TOOL)
        remotes = subprocess.run(['git', '-C', str(self.box / 'Repo'), 'remote'], capture_output=True, text=True)
        self.assertEqual(remotes.stdout.strip(), 'origin')

    def test_nothing_outside_the_tree_is_rewritten(self):
        outside = Path(self.temp.name) / 'elsewhere'
        outside.mkdir()
        (outside / 'other.ps1').write_text('port = 9876\n', encoding='utf-8', newline='\n')
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(self.box / 'Repo' / 'link'), str(outside)], check=True,
                       capture_output=True)
        self.assertFalse(sandbox.inside(self.box, self.box / 'Repo' / 'link' / 'other.ps1'))
        self.start()
        self.assertEqual((outside / 'other.ps1').read_text(encoding='utf-8'), 'port = 9876\n')

    def test_cloud_drive_is_blocked_and_restored(self):
        original = "a = 'D:\\GDrive\\LCM'\nb = 'D:\\\\GDrive'\nc = 'd:/GDrive/LCM/INBOX'\n"
        changed = sandbox.rewrite(original, sandbox.rules('F:'))
        self.assertNotRegex(changed, r'(?i)d:[\\/]+GDrive')
        self.assertEqual(changed.count(sandbox.BLOCKED), 3)
        self.assertEqual(sandbox.rewrite(changed, sandbox.reverse_rules('F:')).lower(), original.lower())
        blocker = Path(self.temp.name) / sandbox.BLOCKED
        blocker.write_text('blocked', encoding='utf-8')
        for attempt in (lambda: (blocker / 'LCM' / 'x.txt').read_text(), lambda: (blocker / 'x.txt').write_text('x'),
                        lambda: (blocker / 'LCM').mkdir(parents=True)):
            with self.assertRaises(OSError):
                attempt()

    def test_workspace_variant_leaves_no_live_drive(self):
        text = '{"folders":[{"path":"D:/OneDrive/cmd"},{"path":"C:/Temp"}],"p":"D:\\\\Tools"}'
        self.assertEqual(sandbox.workspace_variant(text, 'F:'),
                         '{"folders":[{"path":"F:/OneDrive/cmd"},{"path":"C:/Temp"}],"p":"F:\\\\Tools"}')

    def test_clear_never_enters_a_junction(self):
        outside = Path(self.temp.name) / 'precious'
        outside.mkdir()
        (outside / 'keep.txt').write_text('keep', encoding='utf-8')
        self.target.mkdir(parents=True)
        subprocess.run(['cmd', '/c', 'mklink', '/J', str(self.target / 'link'), str(outside)], check=True,
                       capture_output=True)
        sandbox.clear_tree(self.target)
        self.assertEqual(os.listdir(self.target), [])
        self.assertTrue((outside / 'keep.txt').is_file())


if __name__ == '__main__':
    unittest.main()
