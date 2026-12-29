"""Tests of tools/lcm_sandbox.py on temporary trees (CRP-253).

Module: tests/test_lcm_sandbox.py
Purpose: Guard, rewrite, init / transfer / pull round trip and link-safe clearing.
Path: LCM_Inventory/tests/test_lcm_sandbox.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2026-12-29 18:45:17
"""

import importlib.util
import json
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
        value = 'D:\\Git_Repositories\\x.py'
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
        self.assertEqual(read(), ('F:\\Git_Repositories\\x.py', 1))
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
                                  "D:\\\\Tools D:\\Other")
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
        self.assertEqual(sandbox.OUTSIDE, ('OneDrive\\cmd',))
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
                         '{"folders":[{"path":"F:/OneDrive/cmd"},{"path":"C:/Temp"}],"p":"D:\\\\Tools"}')

    def test_guard_allows_system_tools_only(self):
        for allowed in (r'D:\Tools\Python314\python.exe x', 'd:/tools', r'G:\Git_Repositories'):
            self.assertIsNone(sandbox.re.search(sandbox.GUARD, sandbox.json.dumps(allowed)), allowed)
        for refused in (r'D:\Git_Repositories', 'd:/ToolsX', r'D:\Tools\..\Git_Repositories', r'F:\GDrive',
                        r'dir D:\ '):
            self.assertIsNotNone(sandbox.re.search(sandbox.GUARD, sandbox.json.dumps(refused)), refused)

    def test_installed_hook_refuses_live_drive(self):
        sandbox.install_hook(self.box)
        for text, code in ((r'dir D:\Git_Repositories', 2), (r'D:\Tools\go.exe', 0)):
            result = subprocess.run([sys.executable, '-I', str(self.box / sandbox.HOOK)], capture_output=True,
                                    text=True, input=sandbox.json.dumps({'tool_input': {'command': text}}))
            self.assertEqual(result.returncode, code, result.stderr)

    def test_profile_copy_is_separate_and_not_transferred(self):
        source = Path(self.temp.name) / 'appdata'
        (source / 'User' / 'History').mkdir(parents=True)
        (source / 'User' / 'globalStorage').mkdir()
        (source / 'User' / 'settings.json').write_text(
            '{\n  // note\n  "chat.permissions.default": "autopilot"\n}\n', encoding='utf-8')
        con = sandbox.sqlite3.connect(source / 'User' / 'globalStorage' / 'state.vscdb')
        con.execute('CREATE TABLE ItemTable (key TEXT UNIQUE ON CONFLICT REPLACE, value BLOB)')
        con.execute("INSERT INTO ItemTable VALUES ('sync.enable', 'true')")
        con.commit()
        con.close()
        sandbox.init(self.box, build=False, memory_dir=self.memory, profile=source)
        copy = self.box / sandbox.PROFILE / 'User'
        text = (copy / 'settings.json').read_text(encoding='utf-8')
        self.assertNotIn('autopilot', text)
        self.assertIn('"approvals": "default"', text)
        self.assertFalse((copy / 'History').exists())
        con = sandbox.sqlite3.connect(copy / 'globalStorage' / 'state.vscdb')
        self.assertEqual(con.execute('SELECT value FROM ItemTable').fetchall(), [('false',)])
        con.close()
        trust = sandbox.sqlite3.connect(self.box / sandbox.SHARED / 'sharedStorage' / 'state.vscdb')
        value = trust.execute('SELECT value FROM ItemTable').fetchone()[0]
        trust.close()
        paths = [item['uri']['path'] for item in sandbox.json.loads(value)['uriTrustInfo']]
        self.assertEqual(paths[0], '/' + self.box.as_posix())
        sandbox.transfer(self.box, self.target, memory_dir=self.memory)
        self.assertFalse((self.target / sandbox.PROFILE).exists())
        self.assertFalse((self.target / sandbox.SHARED).exists())

    def test_stopped_init_is_finished(self):
        original, sandbox.install_hook = sandbox.install_hook, None
        try:
            with self.assertRaises(TypeError):
                self.start()
        finally:
            sandbox.install_hook = original
        self.assertEqual(sandbox.read_marker(self.box)['state'], 'initialising')
        marker = self.start()
        self.assertEqual(marker['state'], 'active')
        self.assertIn('origin', marker['repos']['Repo']['remotes'])
        sandbox.deinit(self.box)
        self.assertEqual((self.box / 'Repo' / 'tool.ps1').read_text(encoding='utf-8'), TOOL)

    def test_scratch_stays_in_the_sandbox(self):
        sandbox.install_hook(self.box)
        sandbox.write_launcher(self.box)
        wanted = sandbox.scratch_dir(self.box)
        settings = sandbox.json.loads((self.box / 'LCM_AI/.claude/settings.json').read_text(encoding='utf-8'))
        self.assertEqual(settings['env']['CLAUDE_CODE_TMPDIR'], wanted)
        self.assertIn('set "CLAUDE_CODE_TMPDIR=' + wanted, (self.box / 'sandbox.cmd').read_text(encoding='utf-8'))
        self.assertEqual(sandbox.clean_env(self.box)['CLAUDE_CODE_TMPDIR'], wanted)

    def test_rule_drift_reads_sandbox_text_as_live(self):
        source = SOURCE.with_name('lcm_rule_drift.py')
        spec = importlib.util.spec_from_file_location('lcm_rule_drift', source)
        drift = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(drift)
        self.assertIsNone(drift.sandbox_translation(self.box))
        self.start()
        drift.TO_LIVE = drift.sandbox_translation(self.box)
        live = 'port 9876 and $env:Git_Root'
        rewritten = sandbox.rewrite(live, sandbox.rules(self.box.drive))
        self.assertNotEqual(rewritten, live)
        self.assertEqual(drift.rule_body(rewritten), live)

    def test_image_origin_from_mount_record(self):
        record = Path(self.temp.name) / 'mounts.json'
        record.write_text('{"F:": {"image": "a-25-25.mrimgx", "backup": "2026-12-29 13:48:34"}}', encoding='utf-8')
        self.assertEqual(sandbox.image_origin('f:', record),
                         {'image': 'a-25-25.mrimgx', 'backup': '2026-12-29 13:48:34'})

    def test_copilot_guard_and_interpreter(self):
        sandbox.install_hook(self.box)
        sandbox.install_copilot_hook(self.box)
        entry = sandbox.json.loads((self.box / sandbox.COPILOT_HOOK).read_text(encoding='utf-8'))
        self.assertIn(Path(sandbox.HOOK).name, entry['hooks']['preToolUse'][0]['powershell'])
        for text, code in ((r'dir D:\Git_Repositories', 2), (r'dir G:\Git_Repositories', 0)):
            event = {'toolName': 'powershell', 'toolArgs': sandbox.json.dumps({'command': text})}
            result = subprocess.run([sys.executable, '-I', str(self.box / sandbox.HOOK)], capture_output=True,
                                    text=True, input=sandbox.json.dumps(event))
            self.assertEqual(result.returncode, code, result.stderr)
        settings = self.box / sandbox.EDITOR_SETTINGS
        sandbox.write_text(settings,
                           '{\n  // c\n  "python.defaultInterpreterPath": "${workspaceFolder}\\\\.venv",\n}\n')
        sandbox.set_interpreter(self.box)
        text = settings.read_text(encoding='utf-8')
        self.assertIn('Python314', text)
        self.assertNotIn('.venv', text)
        self.assertIn('// c', text)

    def test_user_settings_override_is_reported(self):
        settings = Path(self.temp.name) / 'user-settings.json'
        self.assertEqual(sandbox.user_overrides(settings), [])
        settings.write_text('{"env": {"CLAUDE_CODE_TMPDIR": "x"}}', encoding='utf-8')
        self.assertEqual(sandbox.user_overrides(settings), ['CLAUDE_CODE_TMPDIR'])

    def test_sandbox_window_is_pink(self):
        text = sandbox.settings_for_sandbox('{\n  // c\n}\n')
        self.assertIn('"editor.background": "#ffe4ec"', text)
        self.assertEqual(sandbox.settings_for_sandbox(text).count('workbench.colorCustomizations'), 1)

    def test_review_base_and_sessions(self):
        self.start()
        self.change_in_sandbox()
        base = sandbox.export_base(self.box)
        self.assertIn('last = 1', (base / 'Repo' / 'tool.ps1').read_text(encoding='utf-8'))
        self.assertFalse((base / 'Repo' / 'new.ps1').exists())
        sessions = Path(self.temp.name) / 'BCSessions.xml'
        sessions.write_text('<BCSessions><TDirCompareSession Value="_LCM"><Rules/><Specs><Left Value="a"/>'
                            '<Right Value="b"/></Specs></TDirCompareSession></BCSessions>', encoding='utf-8')
        sandbox.write_sessions(sessions, {'_Sandbox': (base, self.box)})
        tree = sandbox.ElementTree.parse(sessions)
        tree.find(".//TDirCompareSession[@Value='_Sandbox']/Rules").set('Mine', 'yes')
        tree.write(sessions)
        sandbox.write_sessions(sessions, {'_Sandbox': (base, 'G:/x')})
        found = {node.get('Value'): node for node in sandbox.ElementTree.parse(sessions).iter('TDirCompareSession')}
        self.assertEqual(sorted(found), ['_LCM', '_Sandbox'])
        self.assertEqual(found['_Sandbox'].find('./Rules').get('Mine'), 'yes')
        self.assertEqual(found['_Sandbox'].find('./Specs/Right').get('Value'), 'G:/x')
        self.assertEqual(found['_LCM'].find('./Specs/Right').get('Value'), 'b')

    def test_only_one_sandbox_is_awake(self):
        self.start()
        other = Path(self.temp.name) / 'other' / 'Git_Repositories'
        other.mkdir(parents=True)
        sandbox.write_marker(other, {'drive': 'X:', 'awake': True})
        started, stopped = [], []
        saved = sandbox.start_daemon, sandbox.stop_daemon
        sandbox.start_daemon, sandbox.stop_daemon = started.append, stopped.append
        try:
            sandbox.awake(self.box, others=[other, self.box])
        finally:
            sandbox.start_daemon, sandbox.stop_daemon = saved
        self.assertEqual((started, stopped), ([self.box], [other]))
        self.assertEqual([sandbox.read_marker(r)['awake'] for r in (self.box, other)], [True, False])

    def test_shutdown_keeps_the_newest_baseline_and_every_sandbox(self):
        mounted = {'F:': (30.0, True), 'G:': (10.0, False), 'H:': (20.0, True), 'I:': (None, False)}
        self.assertEqual(sandbox.older_baselines(mounted), ['G:'])
        self.assertEqual(sandbox.older_baselines({'G:': (10.0, False)}), [])

    def test_a_dismounted_drive_is_forgotten(self):
        live = Path(self.temp.name) / 'live'
        record = live / 'LCM_Inventory/data/macrium_mounts.json'
        record.parent.mkdir(parents=True)
        record.write_text('{"F:": {}, "G:": {}}', encoding='utf-8')
        sandbox.forget_mount(live, 'F:')
        self.assertEqual(list(json.loads(record.read_text(encoding='utf-8'))), ['G:'])

    def test_only_sandbox_pages_are_closed(self):
        self.assertRegex('http://127.0.0.1:8876/hub?Item=CRP%3A473', sandbox.SANDBOX_PAGE)
        self.assertRegex('127.0.0.1:8877/', sandbox.SANDBOX_PAGE)
        self.assertNotRegex('http://127.0.0.1:9876/hub', sandbox.SANDBOX_PAGE)
        self.assertNotRegex('http://192.168.0.2:8876/', sandbox.SANDBOX_PAGE)

    def test_processes_of_a_tree_are_found_however_the_script_is_named(self):
        rows = [
            {'ProcessId': 1, 'ExecutablePath': r'F:\Git_Repositories\LCM_Inventory\DoT\do.exe', 'CommandLine': 'do.exe daemon'},
            {'ProcessId': 2, 'CommandLine': r'"D:\Tools\Python314\python.exe"  '
             r'"F:\Git_Repositories\LCM_Inventory\DoT\..\..\LCM_Inventory\tools\lcm_data_service.py" serve --port 8877'},
            {'ProcessId': 3, 'CommandLine': r'cmd.exe /c F:\Git_Repositories\LCM_Inventory\DoT\lcmdataservice.cmd serve'},
            {'ProcessId': 4, 'CommandLine': r'python.exe D:\Git_Repositories\LCM_Inventory\tools\lcm_data_service.py serve'},
            {'ProcessId': 5, 'ExecutablePath': None, 'CommandLine': None}]
        self.assertEqual(sandbox.tree_processes(rows, Path('F:/Git_Repositories')), [1, 2, 3])

    def test_a_real_service_started_through_its_launcher_path_is_found(self):
        root = Path(self.temp.name) / 'tree' / 'Git_Repositories'
        script = root / sandbox.DATA_SERVICE
        script.parent.mkdir(parents=True)
        (root / 'LCM_Inventory/DoT').mkdir()
        script.write_text('import time\ntime.sleep(60)\n', encoding='utf-8')
        named = str(root / 'LCM_Inventory' / 'DoT') + r'\..\..\LCM_Inventory\tools\lcm_data_service.py'
        service = subprocess.Popen([sys.executable, named])
        try:
            self.assertIn(service.pid, sandbox.daemon_processes(root))
        finally:
            service.kill()
            service.wait()

    def start_stubbed(self, service_comes_up, taken=()):
        root = Path(self.temp.name) / 'stub' / 'Git_Repositories'
        (root / 'LCM_Inventory/DoT').mkdir(parents=True, exist_ok=True)
        Path(sandbox.daemon_exe(root)).write_bytes(b'')
        started = []
        saved = sandbox.spawn, sandbox.stop_daemon, sandbox.wait_for
        sandbox.spawn = lambda tree, command: started.append(command)
        sandbox.stop_daemon = lambda tree: None
        sandbox.wait_for = lambda port, seconds, state=True: service_comes_up if state else port not in taken
        try:
            sandbox.start_daemon(root)
        finally:
            sandbox.spawn, sandbox.stop_daemon, sandbox.wait_for = saved
        return started

    def test_awake_starts_no_second_data_service(self):
        self.assertEqual(len(self.start_stubbed(service_comes_up=True)), 1)
        self.assertEqual(len(self.start_stubbed(service_comes_up=False)), 2)

    def test_awake_refuses_a_port_held_by_another_tree(self):
        with self.assertRaises(sandbox.SandboxError):
            self.start_stubbed(service_comes_up=True, taken=(sandbox.DATA_PORT,))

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
