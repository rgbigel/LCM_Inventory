"""Run LCM in a sandbox on a mounted Macrium image and bring the work back.

Module: tools/lcm_sandbox.py
Purpose: new / init / deinit / relocate (sandbox setup, reversal and move), transfer (sandbox to J:) and pull
    (J: into live), awake / sleep / shutdown.
    A sandbox is a mounted Macrium image or a saved copy of one restored on another drive.
Path: LCM_Inventory/tools/lcm_sandbox.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-477):
    - System tools are not sandboxed: non-portable software (Go, Python) does not run complete from a mounted
      image, so D:\\Tools is never rewritten, the sandbox uses it, and the hook lets the sandbox AI name it.
    - init records its progress after every repository and resumes a stopped run.
    - The sandbox IDE has its own user data folder (a copy of the live profile with Settings Sync off and default
      approvals); transfer never copies it.
Implementation Choices (CRP-253):
    - One file, standard library only; init places no extra files beyond the hook, the launcher and the marker.
    - Init adapts whatever the image holds: it commits the disk state, rewrites the text files git lists
      (never data/ or logs/), stubs the tools that publish or register, rebuilds do.exe and commits this as
      the safeguard commit. deinit and pull apply the reverse rewrite.
    - A link is never followed: not when reading, copying or clearing.
Caveats: the sandbox AI can reach D:\\Tools. The hook covers Claude Code only. The profile copy holds sign-ins.
    The hook stops the sandbox AI only; other programs in the sandbox can still reach D:. Git in the
    sandbox needs no remote; the remote list is kept in the marker for deinit.
PREREQUISITES:
    git; Go in D:\\Tools (init rebuilds do.exe); new: Start-MacriumDailyBackup.ps1 (elevation through DO).
"""

import argparse
import ctypes
import datetime
import io
import json
import os
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tarfile
import tempfile
import time
import xml.etree.ElementTree as ElementTree
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

# The state file of a sandbox; its presence marks a tree as sandbox.
MARKER = 'sandbox-state.json'
# Built per tree; a sandbox rebuild never travels back.
BUILT = 'LCM_Inventory/DoT/do.exe'
# The sandbox IDE opens this copy of the Solution workspace, so its Explorer names it.
WORKSPACE = 'Sandbox.code-workspace'
TRANSFER_DIR = 'J:/Git_Repositories'
MANIFEST = '.lcm_transfer.json'
# A file of this name stands where the synchronized cloud drive was: nothing below it can be read or written.
BLOCKED = '.blocked-gdrive'
CANDIDATE_DRIVES = ('F:', 'G:', 'H:', 'I:')
IMAGE_DIR = Path('B:/Backups/D4P3+4-WDB850-AD')
SKIP_PARTS = {'data', 'logs', 'scratch', 'out', 'node_modules', '.venv', '.git', '__pycache__', '_blobs'}
SELF = 'LCM_Inventory/tools/lcm_sandbox.py'
# Files that hold live and sandbox values side by side: never rewritten, never translated.
UNTRANSLATED = (SELF, 'LCM_Inventory/src/do/sandbox.go', 'LCM_Inventory/src/do/sandbox_test.go')
# Folders outside the tree that LCM work may change; they are never transferred, only named for comparison.
OUTSIDE = ('OneDrive\\cmd',)
# System tools are used from the live drive (operator 2026-12-28).
TOOLS = Path('D:/Tools')
PROFILE = 'LCM_Inventory/scratch/vscode-data'
# VS Code keeps the workspace trust list in a store that every instance shares unless it gets its own.
SHARED = 'LCM_Inventory/scratch/vscode-shared'
LIVE_SHARED = Path('.vscode-insiders-shared/sharedStorage/state.vscdb')
PROFILE_FILES = ('Local State', 'Preferences', 'machineid', 'languagepacks.json')
HOOK = 'LCM_AI/.claude/hooks/invoke_sandbox_guard_hook.py'
# The same guard for Copilot (VS Code agent hooks).
COPILOT_HOOK = '.github/hooks/lcm-sandbox-guard.json'
EDITOR_SETTINGS = 'LCM_AI/.vscode/settings.json'
STUBS = (
    'LCM_Inventory/tools/Invoke-LCM_Push.ps1',
    'LCM_Inventory/tools/Publish-LCM_ProposalBundles.ps1',
    'LCM_Inventory/tools/Register-LcmDesktopDaemon.ps1',
    'LCM_Inventory/tools/Set-LcmMachineRegistry.ps1',
    'LCM_Inventory/tools/Set-GitRoot.ps1',
    'LCM_Inventory/tools/Update-Gemini.ps1',
)
STUB_TEXT = "throw 'Refused: this is an LCM sandbox (CRP-253). It does not publish, push or register anything.'\n"
# Session files are merged in both pull modes and never copied over.
SESSION_FILES = ('.agents/ACTIVE_SESSION.md', '.agents/ACTIVE_CONTEXT.md', '.agents/LEARNED_ADVICE.md')


class SandboxError(Exception):
    pass


def say(text):
    print(text, flush=True)


# --- rewrite rules -------------------------------------------------------------------------------------------

def rules(drive):
    """(pattern, replacement) pairs that turn live text into sandbox text for one drive letter."""
    letter = drive[0].upper()
    found = [(r'(?<![A-Za-z0-9_])Git_Root(?![A-Za-z0-9_])', 'Sandbox_Root'),
             (r'(?<![0-9])9876(?![0-9])', '8876'),
             (r'(?<![0-9])9877(?![0-9])', '8877'),
             (r'do\.key', 'do-sandbox.key'),
             (r'(?i)(?<![A-Za-z])d:(\\\\|\\|/)GDrive(?![A-Za-z0-9_])',
              letter + r':\1Git_Repositories\1' + BLOCKED)]
    found.append((r'(?i)(?<![A-Za-z])d(:(?:\\\\|\\|/))(?=Git_Repositories)', letter + r'\1'))
    return found


def reverse_rules(drive):
    letter = drive[0].upper()
    blocked = r'(?i)(?<![A-Za-z])' + letter + r':(\\\\|\\|/)Git_Repositories\1' + re.escape(BLOCKED)
    found = [(blocked, r'D:\1GDrive'),
             (r'(?<![A-Za-z0-9_])Sandbox_Root(?![A-Za-z0-9_])', 'Git_Root'),
             (r'(?<![0-9])8876(?![0-9])', '9876'),
             (r'(?<![0-9])8877(?![0-9])', '9877'),
             (r'do-sandbox\.key', 'do.key')]
    for name in ('Git_Repositories', 'Tools'):
        found.append((r'(?i)(?<![A-Za-z])' + letter + r'(:(?:\\\\|\\|/))(?=' + name + ')', r'D\1'))
    return found


def rewrite(text, pairs):
    for pattern, replacement in pairs:
        text = re.sub(pattern, replacement, text)
    return text


# --- links, files, git ---------------------------------------------------------------------------------------

def is_link(path):
    return os.path.islink(path) or os.path.isjunction(path)


def behind_link(root, relative):
    current = Path(root)
    for part in Path(relative).parts:
        current = current / part
        if is_link(current):
            return True
    return False


def inside(root, path):
    """True only if the real location of path is in the tree at root; the rest of the drive is off limits."""
    return Path(os.path.realpath(path)).is_relative_to(os.path.realpath(root))


def read_text(path):
    """Text of a UTF-8 file with its line endings; None for binary or other encodings."""
    raw = Path(path).read_bytes()
    if b'\x00' in raw:
        return None
    try:
        return raw.decode('utf-8')
    except UnicodeDecodeError:
        return None


def write_text(path, text):
    Path(path).parent.mkdir(parents=True, exist_ok=True)
    Path(path).write_bytes(text.encode('utf-8'))


def scratch_dir(root):
    """Scratch folder of the sandbox AI; the user settings of the machine point it into the live tree."""
    return str(Path(root) / 'LCM_Inventory' / 'scratch')


def clean_env(root):
    """Process environment of the sandbox: no live root variable, sandbox paths on the sandbox drive."""
    drive = Path(root).drive
    env = {key: value for key, value in os.environ.items() if key.lower() not in ('git_root', 'lcm_workspace_root')}
    env['Sandbox_Root'] = str(root)
    env['LCM_WORKSPACE_ROOT'] = str(root)
    env['LCM_COMMIT_KIND'] = 'checkpoint'
    env['CLAUDE_CODE_TMPDIR'] = scratch_dir(root)
    env['PATH'] = workspace_variant(env.get('PATH', ''), drive)
    return env


def git(repo, *args, env=None, check=True):
    command = ['git', '-c', 'safe.directory=*', '-c', 'core.quotepath=false', '-C', str(repo)]
    result = subprocess.run(command + list(args), capture_output=True, env=env)
    if check and result.returncode != 0:
        message = result.stderr.decode('utf-8', 'replace').strip()
        raise SandboxError('git {} failed in {}: {}'.format(args[0], repo, message))
    return result


def git_lines(repo, *args):
    out = git(repo, *args).stdout.decode('utf-8', 'replace')
    return [item for item in out.split('\x00') if item]


def repositories(root):
    """Repository folders relative to the root ('' is the root itself)."""
    root = Path(root)
    found = [''] if (root / '.git').exists() else []
    for child in sorted(root.iterdir()):
        if child.is_dir() and not is_link(child) and (child / '.git').exists():
            found.append(child.name)
    return found


def joined(repo, path):
    return repo + '/' + path if repo else path


def excluded(relative):
    return bool(SKIP_PARTS.intersection(Path(relative).parts[:-1]))


def rewrite_repo(root, repo, drive):
    """Apply the sandbox rules to every text file git lists; returns the changed paths."""
    base = Path(root) / repo
    changed = []
    pairs = rules(drive)
    for name in git_lines(base, 'ls-files', '-z', '-co', '--exclude-standard'):
        path = base / name
        if excluded(name) or joined(repo, name) in UNTRANSLATED or behind_link(base, name) or not path.is_file():
            continue
        if not inside(root, path):
            continue
        text = read_text(path)
        if text is None:
            continue
        new = rewrite(text, pairs)
        if new != text:
            write_text(path, new)
            changed.append(joined(repo, name))
    return changed


def workspace_variant(text, drive):
    """Every D: folder of a workspace file moved to the sandbox drive; system tools stay."""
    return re.sub(r'(?i)(?<![A-Za-z])d:(?=\\|/)(?![\\/]+Tools(?![A-Za-z0-9_]))', drive[0].upper() + ':', text)


def write_workspaces(root):
    """Sandbox variants of the workspace files, written inside the tree. An image without a copy in the tree
    gives the source (read only) from its VSCode-Workspaces folder."""
    names = {item.name for item in root.glob('*.code-workspace')} | {'Solution.code-workspace'}
    for name in sorted(names):
        target = root / name
        source = target if target.is_file() else Path(root.drive + '/VSCode-Workspaces') / name
        if not source.is_file() or not inside(root, target):
            continue
        text = source.read_text(encoding='utf-8')
        own = r'(?i)"path":\s*"d:/Git_Repositories"'
        text = workspace_variant(re.sub(own, '"path": "."', text), root.drive)
        write_text(target, text)
        if name == 'Solution.code-workspace':
            write_text(root / WORKSPACE, text)


def commit_all(repo, message, env):
    git(repo, 'add', '-A', env=env)
    if git(repo, 'diff', '--cached', '--quiet', env=env, check=False).returncode != 0:
        git(repo, 'commit', '-q', '-m', message, env=env)
    return git(repo, 'rev-parse', 'HEAD', env=env).stdout.decode().strip()


# --- guards ----------------------------------------------------------------------------------------------------

def volume(drive):
    label = ctypes.create_unicode_buffer(261)
    serial = ctypes.c_uint32()
    ok = ctypes.windll.kernel32.GetVolumeInformationW(drive[0] + ':\\', label, 261, ctypes.byref(serial),
                                                      None, None, None, 0)
    return (label.value, serial.value) if ok else None


def live_root():
    """Machine Git_Root of this computer; the sandbox never changes it."""
    import winreg
    key = r'SYSTEM\CurrentControlSet\Control\Session Manager\Environment'
    with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, key) as handle:
        return Path(winreg.QueryValueEx(handle, 'Git_Root')[0])


def check_sandbox_target(root, live=None, system=None):
    """Refuse the live system. A sandbox is <drive>:\\Git_Repositories on any other drive: a mounted image
    or a saved copy restored elsewhere."""
    root = Path(root)
    live = Path(live) if live else live_root()
    drive = root.drive.upper()
    if drive == live.drive.upper():
        raise SandboxError('Refused: {} is on the live drive {}.'.format(root, live.drive))
    if drive == (system or os.environ.get('SystemDrive', 'C:')).upper():
        raise SandboxError('Refused: {} is on the system drive.'.format(root))
    if str(root).lower().rstrip('\\') != (drive + '\\Git_Repositories').lower():
        raise SandboxError('Refused: a sandbox is <drive>:\\Git_Repositories, not {}.'.format(root))
    if str(root).lower() == str(Path(TRANSFER_DIR)).lower():
        raise SandboxError('Refused: {} is the transfer folder.'.format(root))
    if not root.is_dir():
        raise SandboxError('Refused: {} does not exist.'.format(root))
    return root


def read_marker(root):
    path = Path(root) / MARKER
    return json.loads(path.read_text(encoding='utf-8')) if path.is_file() else None


def now():
    return datetime.datetime.now().isoformat(timespec='seconds')


def record(marker, action, state=None):
    marker.setdefault('history', []).append({'time': now(), 'action': action, 'drive': marker['drive']})
    if state:
        marker['state'] = state


def write_marker(root, marker):
    write_text(Path(root) / MARKER, json.dumps(marker, indent=2) + '\n')


def image_origin(drive, record=None):
    """Image file and backup date of a mounted Macrium image as the mount tool recorded them, else unknown."""
    try:
        record = Path(record) if record else live_root() / 'LCM_Inventory/data/macrium_mounts.json'
        entry = json.loads(record.read_text(encoding='utf-8')).get(drive.upper().rstrip('\\'))
        if entry:
            return {'image': entry['image'], 'backup': entry['backup']}
    except (OSError, ValueError):
        pass
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r'SOFTWARE\LCM\MacriumBaseline') as handle:
            values = {name: winreg.QueryValueEx(handle, name)[0]
                      for name in ('actMdrive', 'actMImageLeaf', 'ActMTimeStamp')}
        if values['actMdrive'].upper().rstrip('\\') == drive.upper():
            return {'image': values['actMImageLeaf'], 'backup': values['ActMTimeStamp']}
    except OSError:
        pass
    return {'image': 'unknown', 'backup': 'unknown'}


def describe(marker):
    origin = marker.get('origin', {})
    facts = (marker.get('state'), marker['drive'], origin.get('image'), origin.get('backup'))
    lines = ['Sandbox state: {} on {}, image {} of {}.'.format(*facts)]
    lines += ['  {time}  {action}  {drive}'.format(**item) for item in marker.get('history', [])]
    return '\n'.join(lines)


# --- init / deinit -------------------------------------------------------------------------------------------

def claude_project_dir(root):
    key = re.sub(r'[^A-Za-z0-9]', '-', str(root))
    return Path.home() / '.claude' / 'projects' / key


# D: in any spelling except D:\Tools (no '..' behind it), and the cloud drive on any letter.
GUARD = (r'(?i)(?<![a-z])d:(?=[\\/])(?![\\/]+tools(?![a-z0-9_])(?![^\s"\']*\.\.))'
         r'|[a-z]:[\\/]+gdrive')


def install_hook(root):
    script = (
        '"""Sandbox guard (CRP-253): refuses tool calls of the AI naming the live drive D: (D:/Tools excepted)."""\n'
        'import json\nimport re\nimport sys\n\n'
        'event = json.load(sys.stdin)\n'
        'data = json.dumps(event.get("tool_input", event.get("toolArgs", {})))\n'
        'if re.search(r"""%s""", data):\n'
        '    print("Sandbox: access to D: is refused.", file=sys.stderr)\n'
        '    sys.exit(2)\n') % GUARD
    write_text(Path(root) / HOOK, script)
    settings = Path(root) / 'LCM_AI/.claude/settings.json'
    document = json.loads(settings.read_text(encoding='utf-8')) if settings.is_file() else {}
    command = '{} -I -B "{}"'.format(TOOLS / 'Python314/python.exe', Path(root) / HOOK)
    entry = {'matcher': '*', 'hooks': [{'type': 'command', 'shell': 'powershell', 'command': command}]}
    hooks = document.setdefault('hooks', {}).setdefault('PreToolUse', [])
    if entry not in hooks:
        hooks.append(entry)
    # Project settings override the user settings of the machine.
    document.setdefault('env', {})['CLAUDE_CODE_TMPDIR'] = scratch_dir(root)
    write_text(settings, json.dumps(document, indent=2) + '\n')


def user_overrides(settings=None):
    """Variables of the user's Claude settings that would override the sandbox launcher."""
    settings = Path(settings) if settings else Path.home() / '.claude' / 'settings.json'
    try:
        env = json.loads(settings.read_text(encoding='utf-8-sig')).get('env', {})
    except (OSError, ValueError):
        return []
    return [name for name in ('CLAUDE_CODE_TMPDIR',) if name in env]


def install_copilot_hook(root):
    command = '{} -I -B "{}"'.format(TOOLS / 'Python314/python.exe', Path(root) / HOOK)
    entry = {'type': 'command', 'powershell': command, 'cwd': '.', 'timeoutSec': 10}
    write_text(Path(root) / COPILOT_HOOK, json.dumps({'version': 1, 'hooks': {'preToolUse': [entry]}}, indent=2) + '\n')


def set_interpreter(root):
    """The editor cannot resolve the .venv link on a mounted image: use the system Python."""
    path = Path(root) / EDITOR_SETTINGS
    if not path.is_file():
        return
    value = json.dumps(str(TOOLS / 'Python314/python.exe'))
    pattern = r'"python\.defaultInterpreterPath"\s*:\s*"(?:[^"\\]|\\.)*"'
    text = path.read_bytes().decode('utf-8')
    write_text(path, re.sub(pattern, lambda found: '"python.defaultInterpreterPath": ' + value, text))


def write_launcher(root):
    """Start file for the sandbox IDE, outside every repository folder name of git (ignored root file)."""
    drive = Path(root).drive
    lines = ['@echo off', 'set Git_Root=', 'set "Sandbox_Root={}"'.format(root),
             'set "LCM_WORKSPACE_ROOT={}"'.format(root),
             'set "PATH=%PATH:D:\\Git_Repositories={}\\Git_Repositories%"'.format(drive),
             'set "PATH=%PATH:D:\\OneDrive={}\\OneDrive%"'.format(drive),
             'set "TEMP={}\\LCM_Inventory\\scratch"'.format(root), 'set "TMP=%TEMP%"',
             'set "CLAUDE_CODE_TMPDIR={}"'.format(scratch_dir(root)),
             'start "" "{}" --user-data-dir "{}" --shared-data-dir "{}" "{}"'.format(
                 TOOLS / 'Microsoft.VisualStudioCode.Insiders/Code - Insiders.exe', Path(root) / PROFILE,
                 Path(root) / SHARED,
                 Path(root) / WORKSPACE)]
    write_text(Path(root) / 'sandbox.cmd', '\r\n'.join(lines) + '\r\n')


# A light pink window tells the sandbox IDE from the live one.
SANDBOX_COLORS = {name: '#ffe4ec' for name in (
    'editor.background', 'sideBar.background', 'activityBar.background', 'panel.background', 'terminal.background',
    'titleBar.activeBackground', 'titleBar.inactiveBackground', 'statusBar.background',
    'editorGroupHeader.tabsBackground')}


def settings_for_sandbox(text):
    """VS Code user settings (JSON with comments): no permission is granted without asking."""
    wanted = (('"chat.permissions.default"', '"default"'),
              ('"chat.defaultConfiguration"', '{ "mode": "agent", "approvals": "default" }'))
    if '"workbench.colorCustomizations"' not in text:
        wanted += (('"workbench.colorCustomizations"', json.dumps(SANDBOX_COLORS)),)
    for key, value in wanted:
        pattern = re.escape(key) + r'\s*:\s*(?:"[^"]*"|\{[^{}]*\})'
        text, count = re.subn(pattern, lambda found: key + ': ' + value, text)
        if not count:
            text = text.replace('{', '{\n  ' + key + ': ' + value + ',', 1)
    return text


def copy_profile(source, root):
    """Separate VS Code user data folder of the sandbox. An existing one is kept."""
    source, target = Path(source), Path(root) / PROFILE
    if not (source / 'User').is_dir() or target.exists():
        return False
    shutil.copytree(source / 'User', target / 'User', ignore=shutil.ignore_patterns('workspaceStorage', 'History'),
                    ignore_dangling_symlinks=True)
    for name in PROFILE_FILES:
        if (source / name).is_file():
            shutil.copy2(source / name, target / name)
    settings = target / 'User/settings.json'
    text = settings.read_text(encoding='utf-8') if settings.is_file() else '{}'
    write_text(settings, settings_for_sandbox(text))
    storage = target / 'User/globalStorage/storage.json'
    if storage.is_file():
        document = json.loads(storage.read_text(encoding='utf-8'))
        for key in ('windowsState', 'backupWorkspaces'):
            document.pop(key, None)
        write_text(storage, json.dumps(document, indent=2) + '\n')
    state = target / 'User/globalStorage/state.vscdb'
    if state.is_file():
        con = sqlite3.connect(state)
        try:
            con.execute("INSERT OR REPLACE INTO ItemTable (key, value) VALUES ('sync.enable', 'false')")
            con.commit()
        finally:
            con.close()
    return True


def sandbox_folders(root):
    """The tree and the folders of its workspace file, with the workspace file itself."""
    root = Path(root)
    found = [root, root / WORKSPACE]
    workspace = root / WORKSPACE
    if workspace.is_file():
        for path in re.findall(r'"path":\s*"([A-Za-z]:[^"]*)"', workspace.read_text(encoding='utf-8')):
            found.append(Path(path))
    return found


def write_trust(source, root):
    """Shared store of the sandbox IDE: a copy of the live one that trusts the sandbox folders only."""
    target = Path(root) / SHARED / 'sharedStorage/state.vscdb'
    if target.exists():
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    if source and Path(source).is_file():
        shutil.copy2(source, target)
    entries = [{'uri': {'$mid': 1, 'path': '/' + folder.as_posix(), 'scheme': 'file'}, 'trusted': True}
               for folder in sandbox_folders(root)]
    con = sqlite3.connect(target)
    try:
        con.execute('CREATE TABLE IF NOT EXISTS ItemTable (key TEXT UNIQUE ON CONFLICT REPLACE, value BLOB)')
        con.execute('INSERT OR REPLACE INTO ItemTable (key, value) VALUES (?, ?)',
                    ('content.trust.model.key', json.dumps({'uriTrustInfo': entries})))
        con.commit()
    finally:
        con.close()


def build_do(root, env):
    go = TOOLS / 'GoLang.Go/bin/go.exe'
    if go.is_file():
        env = dict(env, GOROOT=str(TOOLS / 'GoLang.Go'), GOTOOLCHAIN='local')
    else:
        go = shutil.which('go', path=env['PATH'])
    if not go:
        raise SandboxError('No Go toolchain found; do.exe cannot be rebuilt.')
    scratch = Path(root) / 'LCM_Inventory/scratch/go'
    env = dict(env, GOCACHE=str(scratch / 'cache'), GOPATH=str(scratch / 'path'), GOFLAGS='-mod=mod', GOPROXY='off')
    result = subprocess.run([str(go), 'build', '-o', str(Path(root) / 'LCM_Inventory/DoT/do.exe'), '.'],
                            cwd=Path(root) / 'LCM_Inventory/src/do', env=env, capture_output=True, text=True,
                            errors='replace')
    if result.returncode != 0:
        raise SandboxError('go build failed: ' + result.stderr.strip())


def exclude_marker(root):
    """The state file is never part of a commit of the root repository."""
    if (root / '.git').is_dir():
        path = root / '.git/info/exclude'
        text = path.read_text(encoding='utf-8') if path.is_file() else ''
        if '/' + MARKER not in text.splitlines():
            write_text(path, text.rstrip('\n') + '\n/' + MARKER + '\n')


def init(root, build=True, memory_dir=None, profile=None, shared=None):
    """Make the tree at root a sandbox, or finish a stopped run. The caller has checked the target."""
    root = Path(root)
    marker = read_marker(root)
    if marker and marker.get('state') != 'initialising':
        raise SandboxError('Already a sandbox: ' + str(root))
    links = [child.name for child in root.iterdir() if os.path.isjunction(child)]
    if links:
        raise SandboxError('This image has absolute junctions ({}); plain copies are not implemented yet. '
                           'Use an image of 2026-12-14 or later.'.format(', '.join(links)))
    drive = root.drive
    env = clean_env(root)
    marker = marker or {'root': str(root), 'drive': drive, 'created': now(), 'state': 'initialising',
                        'origin': image_origin(drive), 'history': [], 'repos': {}, 'stubs': []}
    # Claim the drive first: from here on bcr leaves it alone, also if init stops half way.
    exclude_marker(root)
    write_marker(root, marker)
    repos = repositories(root)
    for repo in repos:
        if repo in marker['repos']:
            continue
        base = commit_all(root / repo, 'chore(sandbox): disk state of the image', env)
        remotes = {}
        for name in git(root / repo, 'remote').stdout.decode().split():
            remotes[name] = git(root / repo, 'remote', 'get-url', name).stdout.decode().strip()
        marker['repos'][repo] = {'base': base, 'remotes': remotes}
        write_marker(root, marker)
    say('Common base committed in {} repositories.'.format(len(repos)))
    changed = []
    for repo in repos:
        changed += rewrite_repo(root, repo, drive)
    say('Rewrote {} files (root variable, ports, key file, drive).'.format(len(changed)))
    for stub in STUBS:
        if (root / stub).is_file():
            write_text(root / stub, STUB_TEXT)
            if stub not in marker['stubs']:
                marker['stubs'].append(stub)
    write_marker(root, marker)
    write_workspaces(root)
    write_text(root / BLOCKED, 'The cloud drive is blocked in this sandbox (CRP-253).\n')
    install_hook(root)
    install_copilot_hook(root)
    set_interpreter(root)
    write_launcher(root)
    if build:
        build_do(root, env)
        say('do.exe rebuilt for the sandbox.')
    for repo in repos:
        marker['repos'][repo]['safeguard'] = commit_all(root / repo, 'chore(sandbox): safeguards (never exported)',
                                                        env)
        for name in marker['repos'][repo]['remotes']:
            git(root / repo, 'remote', 'remove', name, check=False)
    count = rewrite_tool_db(root, lambda value: workspace_variant(rewrite(value, rules(drive)), drive))
    say('tools.db: {} values moved to the sandbox.'.format(count))
    if profile and copy_profile(profile, root):
        say('VS Code profile copied for the sandbox (Settings Sync off, default approvals).')
    write_trust(shared, root)
    record(marker, 'init', 'active')
    write_marker(root, marker)
    memory = Path(memory_dir) if memory_dir else claude_project_dir(root) / 'memory'
    if memory.exists() and not is_link(memory):
        shutil.rmtree(memory)
    memory.mkdir(parents=True)
    say('Sandbox memory is empty; it is filled from the image only.')
    return marker


def morning(root):
    say(describe(read_marker(root)))
    script = Path(root) / 'LCM_Inventory/tools/Invoke-LCM_GoodMorning.ps1'
    pwsh = TOOLS / 'PowerShell/7/pwsh.exe'
    if script.is_file() and pwsh.is_file():
        say('Sandbox GoodMorning (image state):')
        subprocess.run([str(pwsh), '-NoProfile', '-File', str(script), '-Force', '-NoBaseline'], env=clean_env(root))


def move_rules(old, new_drive):
    letter = new_drive[0].upper()
    return [(r'(?i)(?<![A-Za-z])' + old[0] + r'(:(?:\\\\|\\|/))(?=' + name + ')', letter + r'\1')
            for name in ('Git_Repositories', 'Tools')]


def rewrite_tool_db(root, change):
    """Apply change() to every text value of the sandbox's own tools.db (never transferred)."""
    path = Path(root) / 'LCM_Inventory/data/tools/tools.db'
    if not path.is_file() or not inside(root, path):
        return 0
    count = 0
    con = sqlite3.connect(path)
    try:
        tables = [row[0] for row in con.execute("SELECT name FROM sqlite_master WHERE type='table' "
                                                "AND name NOT LIKE 'sqlite_%'")]
        for table in tables:
            for column in [row[1] for row in con.execute('PRAGMA table_info("{}")'.format(table))]:
                query = 'SELECT DISTINCT "{0}" FROM "{1}" WHERE typeof("{0}") = \'text\''.format(column, table)
                for (value,) in con.execute(query).fetchall():
                    new_value = change(value)
                    if new_value != value:
                        con.execute('UPDATE "{1}" SET "{0}" = ? WHERE "{0}" = ?'.format(column, table),
                                    (new_value, value))
                        count += 1
        con.commit()
    finally:
        con.close()
    return count


def to_live(name, text, drives):
    """Live form of a sandbox text that may have carried several drive letters."""
    if text is None:
        return None
    for drive in drives:
        text = rewrite(text, reverse_rules(drive))
    return workspace_variant(text, 'D:') if name.endswith('.code-workspace') else text


def relocate(root, build=True):
    """A saved sandbox was restored on another drive: move every reference to it."""
    root = Path(root)
    marker = read_marker(root)
    if not marker:
        raise SandboxError('relocate runs in a sandbox; no marker in ' + str(root))
    old, drive = marker['drive'], root.drive
    if old.upper() == drive.upper() and Path(marker['root']) == root:
        raise SandboxError('The sandbox is already at ' + str(root))
    env = clean_env(root)
    pairs = move_rules(old, drive)
    for repo in marker['repos']:
        base = root / repo
        for name in git_lines(base, 'ls-files', '-z', '-co', '--exclude-standard'):
            path = base / name
            if excluded(name) or joined(repo, name) in UNTRANSLATED or behind_link(base, name) or not path.is_file():
                continue
            text = read_text(path) if inside(root, path) else None
            if text is None:
                continue
            new_text = rewrite(text, pairs)
            if name.endswith('.code-workspace'):
                new_text = workspace_variant(new_text, drive)
            if new_text != text:
                write_text(path, new_text)
    rewrite_tool_db(root, lambda value: workspace_variant(rewrite(value, pairs), drive))
    write_launcher(root)
    if build:
        build_do(root, env)
    memory = claude_project_dir(marker['root']) / 'memory'
    target = claude_project_dir(root) / 'memory'
    if memory.is_dir() and memory != target:
        shutil.copytree(memory, target, dirs_exist_ok=True)
    for repo in marker['repos']:
        commit_all(root / repo, 'chore(sandbox): moved to ' + drive, env)
    marker.setdefault('drives', [old]).append(drive)
    marker['root'], marker['drive'] = str(root), drive
    record(marker, 'relocate', 'active')
    write_marker(root, marker)
    say('Sandbox moved from {} to {}.'.format(old, drive))


def deinit(root):
    """Reverse init in a sandbox tree (on its drive or copied to another place)."""
    root = Path(root)
    marker = read_marker(root)
    if not marker:
        raise SandboxError('No sandbox marker in ' + str(root))
    drives = marker.get('drives', [marker['drive']])
    for repo, state in marker['repos'].items():
        base_dir = root / repo
        before = state['safeguard'] + '~0'
        parent = state['base']
        names = set(git_lines(base_dir, 'diff', '--name-only', '--no-renames', '-z', parent))
        names.update(git_lines(base_dir, 'ls-files', '-z', '-o', '--exclude-standard'))
        for name in sorted(names):
            path = base_dir / name
            if excluded(name) or joined(repo, name) in UNTRANSLATED or behind_link(base_dir, name):
                continue
            if path.is_dir():
                continue  # a nested repository recorded by its parent
            if path.exists() and not inside(root, path):
                continue
            original = blob(base_dir, parent, name)
            safeguarded = blob(base_dir, before, name)
            current = read_text(path) if path.is_file() else None
            if path.is_file() and current is None:
                continue
            live = to_live(name, current, drives)
            stubbed = joined(repo, name) in marker['stubs'] and current == STUB_TEXT
            if stubbed or live == to_live(name, safeguarded, drives):
                live = original
            if live is None:
                path.unlink(missing_ok=True)
            elif live != current:
                write_text(path, live)
        for name, url in state['remotes'].items():
            git(base_dir, 'remote', 'add', name, url, check=False)
    rewrite_tool_db(root, lambda value: workspace_variant(to_live('', value, drives), 'D:'))
    record(marker, 'deinit', 'de-initialised')
    write_text(root / 'LCM_Inventory/data/sandbox_history.json', json.dumps(marker, indent=2) + '\n')
    for extra in (MARKER, 'sandbox.cmd', BLOCKED):
        (root / extra).unlink(missing_ok=True)
    say('Safeguards removed; changes are uncommitted. Rebuild do.exe with tools/build_do.py.')
    say('Claude memory now follows the folder path: ' + str(claude_project_dir(root) / 'memory'))


# --- transfer / pull -------------------------------------------------------------------------------------------

def clear_tree(target):
    """Empty a folder; links are removed as links and never entered."""
    for entry in os.scandir(target):
        if is_link(entry.path):
            if os.path.isdir(entry.path):
                os.rmdir(entry.path)
            else:
                os.unlink(entry.path)
        elif entry.is_dir(follow_symlinks=False):
            clear_tree(entry.path)
            os.chmod(entry.path, 0o777)  # a read-only folder cannot be removed
            os.rmdir(entry.path)
        else:
            os.chmod(entry.path, 0o666)
            os.unlink(entry.path)


def copy_tree(source, target, skip=()):
    """Copy files; links and the folders named in skip are left out."""
    os.makedirs(target, exist_ok=True)
    for entry in os.scandir(source):
        if is_link(entry.path) or Path(entry.path) in skip:
            continue
        destination = os.path.join(target, entry.name)
        if entry.is_dir(follow_symlinks=False):
            copy_tree(entry.path, destination, skip)
        else:
            shutil.copy2(entry.path, destination)


def transfer(root, target, memory_dir=None):
    root, target = Path(root), Path(target)
    marker = read_marker(root)
    if not marker:
        raise SandboxError('transfer runs in a sandbox; no marker in ' + str(root))
    if target.name != 'Git_Repositories' or is_link(target) or root.resolve() == target.resolve():
        raise SandboxError('Refused: {} is not a plain Git_Repositories transfer folder.'.format(target))
    env = clean_env(root)
    changes = {}
    for repo, state in marker['repos'].items():
        commit_all(root / repo, 'chore(sandbox): state for transfer', env)
        raw = git_lines(root / repo, 'diff', '--name-status', '--no-renames', '-z', state['safeguard'], 'HEAD')
        changes[repo] = [list(pair) for pair in zip(raw[0::2], raw[1::2])
                         if not excluded(pair[1]) and joined(repo, pair[1]) not in marker['stubs']
                         and joined(repo, pair[1]) not in (MARKER, 'sandbox.cmd', BLOCKED, BUILT)
                         and not pair[1].endswith('.code-workspace')]
    record(marker, 'transfer to ' + str(target), 'transferred')
    write_marker(root, marker)
    target.mkdir(parents=True, exist_ok=True)
    clear_tree(target)
    copy_tree(root, target, (root / PROFILE, root / SHARED))
    memory = Path(memory_dir) if memory_dir else claude_project_dir(root) / 'memory'
    notes = {}
    if memory.is_dir():
        for item in sorted(memory.glob('*.md')):
            notes[item.name] = item.read_text(encoding='utf-8')
    manifest = {'created': datetime.datetime.now().isoformat(timespec='seconds'), 'drive': marker['drive'],
                'sandbox': marker['created'], 'changes': changes, 'memory': notes}
    write_text(target / MANIFEST, json.dumps(manifest, indent=2) + '\n')
    total = sum(len(items) for items in changes.values())
    say('Transferred to {}: {} changed files, {} memory entries.'.format(target, total, len(notes)))
    system = changes.get('SystemConfiguration', [])
    if system:
        say('WARNING: SystemConfiguration changed; run what is needed on live after pull:')
        for status, name in system:
            say('  {} {}'.format(status, name))
    return manifest


def blob(repo, commit, name):
    result = git(repo, 'show', commit + ':' + name, check=False)
    if result.returncode != 0:
        return None
    try:
        return result.stdout.decode('utf-8')
    except UnicodeDecodeError:
        return None


def merge_text(ours, base, theirs):
    """Three-way merge; returns (text, clash)."""
    with tempfile.TemporaryDirectory() as folder:
        paths = []
        for label, text in (('live', ours), ('base', base), ('sandbox', theirs)):
            path = Path(folder) / label
            write_text(path, text.replace('\r\n', '\n'))
            paths.append(str(path))
        result = subprocess.run(['git', 'merge-file', '-p'] + paths, capture_output=True)
    if result.returncode < 0 or result.returncode > 127:
        raise SandboxError('git merge-file failed: ' + result.stderr.decode('utf-8', 'replace'))
    return result.stdout.decode('utf-8'), result.returncode != 0


def translated_lines(path, base, theirs, back):
    """Lines the sandbox changed that the translation alters, so an unwanted one can be seen."""
    known = set((base or '').splitlines())
    return ['{}: {}  ->  {}'.format(path, line.strip(), rewrite(line, back).strip())
            for line in (theirs or '').splitlines() if line not in known and rewrite(line, back) != line]


def plan_pull(source, live, mode, notes=None):
    """(actions, clashes): what a pull would do. Nothing is written."""
    source, live = Path(source), Path(live)
    manifest = json.loads((source / MANIFEST).read_text(encoding='utf-8'))
    marker = read_marker(source)
    if not marker:
        raise SandboxError('The transfer folder has no sandbox marker: ' + str(source))
    drives = marker.get('drives', [manifest['drive']])
    back = [pair for drive in drives for pair in reverse_rules(drive)]
    actions, clashes = [], []
    for repo, items in manifest['changes'].items():
        for status, name in items:
            path = joined(repo, name)
            if path == BUILT:
                continue
            here = live / path
            if here.is_dir() or (source / path).is_dir():
                continue  # a nested repository recorded by its parent
            if behind_link(live, path):
                clashes.append(path + ' (reached through a link)')
                continue
            base = blob(source / repo, marker['repos'][repo]['safeguard'], name)
            theirs = None if status == 'D' else read_text(source / path)
            if status != 'D' and theirs is None:
                clashes.append(path + ' (not a text file)')
                continue
            # This tool holds the rewrite rules themselves: init leaves it alone, so it is never translated.
            pairs = [] if path in UNTRANSLATED else back
            if notes is not None:
                notes.extend(translated_lines(path, base, theirs, pairs))
            base = None if base is None else rewrite(base, pairs)
            theirs = None if theirs is None else rewrite(theirs, pairs)
            ours = read_text(here) if here.is_file() else None
            replace = mode == 'replace' and path.split('LCM_AI/')[-1] not in SESSION_FILES
            same = (ours is not None and theirs is not None
                    and ours.replace('\r\n', '\n') == theirs.replace('\r\n', '\n'))
            if same or (ours is None and theirs is None):
                continue
            if replace or (ours is None and base is None):
                actions.append((path, theirs))
            elif ours is None or base is None:
                clashes.append(path + (' (deleted in live)' if ours is None else ' (created on both sides)'))
            elif theirs is None:
                if ours.replace('\r\n', '\n') == base.replace('\r\n', '\n'):
                    actions.append((path, None))
                else:
                    clashes.append(path + ' (deleted in the sandbox, changed in live)')
            else:
                merged, clash = merge_text(ours, base, theirs)
                if clash:
                    clashes.append(path)
                else:
                    if '\r\n' in ours:
                        merged = merged.replace('\n', '\r\n')
                    actions.append((path, merged))
    return manifest, actions, clashes


def pull(source, live, mode, confirm, memory_dir=None, dry_run=False):
    live = Path(live)
    if read_marker(live):
        raise SandboxError('pull runs on live; this tree carries a sandbox marker: ' + str(live))
    record = live / 'LCM_Inventory/data/sandbox_transfers.json'
    applied = json.loads(record.read_text(encoding='utf-8')) if record.is_file() else []
    notes = []
    manifest, actions, clashes = plan_pull(source, live, mode, notes)
    if manifest['sandbox'] in applied:
        raise SandboxError('A transfer of this sandbox was already applied.')
    for path, text in actions:
        say(('delete ' if text is None else 'write  ') + path)
    for note in notes:
        say('translated ' + note)
    if clashes:
        raise SandboxError('Nothing changed. Clashes:\n  ' + '\n  '.join(clashes))
    if dry_run:
        say('Dry run: nothing changed.')
        return actions
    if mode == 'replace':
        stamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        aside = live / 'LCM_Inventory/scratch/sandbox-replaced' / stamp
        for path, _ in actions:
            if (live / path).is_file():
                (aside / path).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(live / path, aside / path)
        say('Live files that are replaced were saved to ' + str(aside))
    for path, text in actions:
        if text is None:
            (live / path).unlink(missing_ok=True)
        else:
            write_text(live / path, text)
    memory = Path(memory_dir) if memory_dir else claude_project_dir(live) / 'memory'
    for name, text in manifest['memory'].items():
        current = memory / name
        if current.is_file() and current.read_text(encoding='utf-8') == text:
            continue
        say('\n--- memory entry ' + name + (' (replaces the live one)' if current.is_file() else ' (new)'))
        say(text)
        if confirm('Write this memory entry to live?'):
            write_text(memory / Path(name).name, text)
    write_text(record, json.dumps(applied + [manifest['sandbox']], indent=2) + '\n')
    say('Done. The changes are uncommitted: review with bcr under CRP-253 or their own CRP, then COMPLETE.')
    say('REMINDER: before you dismount the sandbox, compare the folders outside the tree in Beyond Compare:')
    say('  System tools are used from D: directly; nothing to compare there.')
    for folder in OUTSIDE:
        say('  {}\\{}  <->  D:\\{}'.format(manifest['drive'], folder, folder))
    return actions


# --- awake / sleep -------------------------------------------------------------------------------------------

# All sandboxes share this port, so only the awake one runs a daemon. This file is never rewritten by init.
DAEMON_PORT = '8876'
DATA_PORT = '8877'
DATA_SERVICE = 'LCM_Inventory/tools/lcm_data_service.py'
DATA_LAUNCHER = 'LCM_Inventory/DoT/lcmdataservice.cmd'
# Seconds the daemon gets to bring up its data service before awake starts one.
SERVICE_WAIT = 20


def daemon_exe(root):
    return str(Path(root) / 'LCM_Inventory/DoT/do.exe')


def mounted_sandboxes():
    found = []
    for letter in 'EFGHIJKLMNOPQRSTUVWXYZ':
        root = Path(letter + ':/Git_Repositories')
        try:
            if (root / MARKER).is_file() and root != Path(TRANSFER_DIR):
                found.append(root)
        except OSError:
            continue
    return found


def tree_processes(rows, root):
    """Ids of the daemon and data service processes that run from the tree at root.

    A command line may name a script through folders like DoT\\..\\..\\, so paths are resolved before comparing."""
    def key(path):
        return os.path.normcase(os.path.normpath(str(path)))

    daemon = key(daemon_exe(root))
    scripts = {key(Path(root) / DATA_SERVICE), key(Path(root) / DATA_LAUNCHER)}
    found = []
    for row in rows:
        words = re.findall(r'"([^"]*)"|(\S+)', row.get('CommandLine') or '')
        if ((row.get('ExecutablePath') and key(row['ExecutablePath']) == daemon)
                or any(key(quoted or bare) in scripts for quoted, bare in words)):
            found.append(int(row['ProcessId']))
    return found


def daemon_processes(root):
    """Process ids of the daemon and the data service running from the tree at root."""
    query = ("Get-CimInstance Win32_Process -Filter \"Name='do.exe' or Name='python.exe' or Name='cmd.exe'\" | "
             "Select-Object ProcessId, ExecutablePath, CommandLine | ConvertTo-Json -AsArray -Compress")
    result = subprocess.run(['pwsh.exe', '-NoProfile', '-Command', query], capture_output=True, text=True, encoding='utf-8')
    if result.returncode != 0:
        raise SandboxError('Cannot list processes: ' + result.stderr.strip())
    return tree_processes(json.loads(result.stdout or '[]'), root)


def stop_daemon(root):
    for pid in daemon_processes(root):
        subprocess.run(['taskkill', '/PID', str(pid), '/T', '/F'], capture_output=True)


def spawn(root, command):
    flags = subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
    subprocess.Popen(command, cwd=root, env=clean_env(root), creationflags=flags, stdin=subprocess.DEVNULL,
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, close_fds=True)


def listening(port):
    try:
        with socket.create_connection(('127.0.0.1', int(port)), timeout=0.5):
            return True
    except OSError:
        return False


def wait_for(port, seconds, state=True):
    deadline = time.monotonic() + seconds
    while listening(port) != state:
        if time.monotonic() >= deadline:
            return False
        time.sleep(0.25)
    return True


def start_daemon(root):
    """Start the daemon of this sandbox, not elevated, with exactly one data service."""
    if not Path(daemon_exe(root)).is_file():
        raise SandboxError('No do.exe in ' + str(root))
    stop_daemon(root)
    for port in (DAEMON_PORT, DATA_PORT):
        if not wait_for(port, 5, state=False):
            raise SandboxError('Port {} is still taken by a process that is not from {}; nothing started.'.format(port, root))
    spawn(root, [daemon_exe(root), 'daemon', '-port', DAEMON_PORT])
    # The daemon starts the data service itself; only the do.exe of an older image cannot when it is not elevated.
    if not wait_for(DATA_PORT, SERVICE_WAIT):
        spawn(root, [str(TOOLS / 'Python314/python.exe'), str(Path(root) / DATA_SERVICE), 'serve', '--port', DATA_PORT,
                     '--daemon-port', DAEMON_PORT])


def set_awake(root, awake):
    marker = read_marker(root)
    if not marker:
        raise SandboxError('Not a sandbox: ' + str(root))
    if marker.get('awake', False) != awake:
        marker['awake'] = awake
        record(marker, 'awake' if awake else 'sleep')
        write_marker(root, marker)


def sleep(root):
    set_awake(root, False)
    stop_daemon(root)
    say('Sandbox on {} is asleep.'.format(Path(root).drive))


def awake(root, others=None):
    """Make this sandbox the one that answers on the sandbox port; every other one goes to sleep."""
    if not read_marker(root):
        raise SandboxError('Not a sandbox: ' + str(root))
    for other in mounted_sandboxes() if others is None else others:
        if Path(other).resolve() != Path(root).resolve():
            sleep(other)
    set_awake(root, True)
    start_daemon(root)
    say('Sandbox on {} is awake; its daemon answers on port {}.'.format(Path(root).drive, DAEMON_PORT))


# --- shutdown ------------------------------------------------------------------------------------------------

# Loopback pages of a sandbox daemon or data service.
SANDBOX_PAGE = r'^(https?://)?(127\.0\.0\.1|localhost):(' + DAEMON_PORT + '|' + DATA_PORT + r')(/|\?|$)'

CLOSE_IDE = r"""
$procs = Get-CimInstance Win32_Process -Filter "Name='Code - Insiders.exe'" |
  Where-Object {{ $_.CommandLine -like '*{data}*' }}
foreach ($p in $procs) {{
  $window = Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
  if ($window -and $window.MainWindowHandle -ne 0) {{ $null = $window.CloseMainWindow(); "asked $($p.ProcessId)" }}
}}
Start-Sleep -Seconds 8
foreach ($p in $procs) {{
  $window = Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
  if ($window -and $window.MainWindowHandle -ne 0) {{ "open $($window.MainWindowTitle)" }}
}}
"""

# Only the selected tab of a window can be read and closed; a tab is closed only while its window is in front.
CLOSE_PAGES = r"""
Add-Type -AssemblyName UIAutomationClient, UIAutomationTypes, System.Windows.Forms
$members = '[DllImport("user32.dll")] public static extern bool SetForegroundWindow(System.IntPtr h);
[DllImport("user32.dll")] public static extern System.IntPtr GetForegroundWindow();
[DllImport("user32.dll")] public static extern bool ShowWindow(System.IntPtr h, int c);'
Add-Type -Namespace Lcm -Name Win -MemberDefinition $members
$A = [System.Windows.Automation.AutomationElement]
$ids = @(Get-Process zen -ErrorAction SilentlyContinue).Id
$isEdit = [System.Windows.Automation.PropertyCondition]::new($A::ControlTypeProperty,
  [System.Windows.Automation.ControlType]::Edit)
$walk = [System.Windows.Automation.TreeWalker]::ControlViewWalker
function Get-Pages($window) {{
  foreach ($edit in $window.FindAll('Descendants', $isEdit)) {{
    $value = $null
    if (-not $edit.TryGetCurrentPattern([System.Windows.Automation.ValuePattern]::Pattern, [ref]$value)) {{ continue }}
    if ($value.Current.Value -notmatch '{pattern}') {{ continue }}
    $node = $edit
    while ($node -and $node.Current.ClassName -notlike '*browserSidebarContainer*') {{ $node = $walk.GetParent($node) }}
    $selected = [bool]($node -and $node.Current.ClassName -like '*deck-selected*')
    [pscustomobject]@{{ Address = $value.Current.Value; Selected = $selected }}
  }}
}}
foreach ($window in $A::RootElement.FindAll('Children', [System.Windows.Automation.Condition]::TrueCondition)) {{
  if ($window.Current.ProcessId -notin $ids) {{ continue }}
  $handle = [IntPtr]$window.Current.NativeWindowHandle
  foreach ($round in 1..10) {{
    $page = @(Get-Pages $window | Where-Object Selected) | Select-Object -First 1
    if (-not $page) {{ break }}
    $null = [Lcm.Win]::ShowWindow($handle, 9)
    $null = [Lcm.Win]::SetForegroundWindow($handle)
    Start-Sleep -Milliseconds 700
    if ([Lcm.Win]::GetForegroundWindow() -ne $handle) {{ "left $($page.Address) (window not in front)"; break }}
    [System.Windows.Forms.SendKeys]::SendWait('^w')
    "closed $($page.Address)"
    Start-Sleep -Milliseconds 700
  }}
  Get-Pages $window | Where-Object {{ -not $_.Selected }} | ForEach-Object {{ "left $($_.Address) (tab not selected)" }}
}}
"""


def pwsh_lines(script):
    result = subprocess.run(['pwsh.exe', '-NoProfile', '-Command', script], capture_output=True, text=True)
    return [line.strip() for line in result.stdout.splitlines() if line.strip()]


def older_baselines(mounted):
    """Drives to dismount: {drive: (backup time or None, is a sandbox)} -> all but the newest backup.

    A sandbox drive and a drive whose backup time is unknown are never chosen."""
    known = [backup for backup, _ in mounted.values() if backup]
    if not known:
        return []
    newest = max(known)
    return sorted(drive for drive, (backup, boxed) in mounted.items() if backup and backup < newest and not boxed)


def mounted_images(live):
    """{drive: (backup time or None, is a sandbox)} of the mounted trees, from the two mount records."""
    images = {}
    record = live / 'LCM_Inventory/bcr_baselines.json'
    if record.is_file():
        for item in json.loads(record.read_text(encoding='utf-8-sig')).get('Mounts', []):
            images[item['Drive'].upper()] = item.get('ImageFileName')
    record = live / 'LCM_Inventory/data/macrium_mounts.json'
    if record.is_file():
        for drive, item in json.loads(record.read_text(encoding='utf-8-sig')).items():
            images[drive.upper()] = item.get('image')
    paths = {}
    record = live / 'LCM_Inventory/bcr_baselines.json'
    if record.is_file():
        for item in json.loads(record.read_text(encoding='utf-8-sig')).get('Images', []):
            paths[item['ImageFileName']] = Path(item['ImagePath'])
    folders = {path.parent for path in paths.values()}
    mounted = {}
    for letter in 'FGHI':
        drive = letter + ':'
        root = Path(drive + '/Git_Repositories')
        if not root.is_dir():
            continue
        name = images.get(drive)
        files = [paths.get(name)] + [folder / name for folder in folders] if name else []
        backup = next((f.stat().st_mtime for f in files if f and f.is_file()), None)
        mounted[drive] = (backup, (root / MARKER).is_file())
    return mounted


def forget_mount(live, drive):
    """Drop a dismounted drive from the mount record, so live no longer names what is gone."""
    record = live / 'LCM_Inventory/data/macrium_mounts.json'
    if not record.is_file():
        return
    data = json.loads(record.read_text(encoding='utf-8-sig'))
    if data.pop(drive.upper(), None) is not None:
        write_text(record, json.dumps(data, indent=2) + '\n')


def dismount(live, drive, switches):
    tool = live / 'LCM_Inventory/tools/Dismount-MacriumCurrentBaseline.ps1'
    result = subprocess.run(['pwsh.exe', '-NoProfile', '-File', str(tool), '-DriveLetter', drive[0], '-ConfirmDetach']
                            + switches, capture_output=True, text=True)
    gone = not Path(drive + '/').exists()
    if gone:
        forget_mount(live, drive)
    say('{} {}'.format(drive, 'dismounted' if gone else 'NOT dismounted: ' + (result.stdout + result.stderr).strip()[-600:]))


def shutdown(roots, live):
    """Stop what serves the sandboxes, free their drives and dismount older baselines.

    Nothing is written into a sandbox; what exists only there is gone with its drive."""
    for root in roots:
        root = Path(root)
        stop_daemon(root)
        say('Sandbox daemon on {} stopped.'.format(root.drive))
        data = str(root / 'LCM_Inventory/scratch/vscode-data').replace('/', '\\')
        answers = pwsh_lines(CLOSE_IDE.format(data=data))
        for line in answers:
            say('IDE: ' + line)
        if any(line.startswith('open ') for line in answers):
            say('{} stays mounted: close its IDE window, then run shutdown again.'.format(root.drive))
            continue
        query = ("Get-CimInstance Win32_Process | Where-Object {{ $_.ProcessId -ne $PID -and ($_.ExecutablePath -like "
                 "'{0}\\*' -or $_.CommandLine -like '*{0}\\Git_Repositories*') }} | ForEach-Object "
                 "{{ \"$($_.ProcessId) $($_.Name)\" }}")
        left = pwsh_lines(query.format(root.drive))
        for line in left:
            subprocess.run(['taskkill', '/PID', line.split()[0], '/T', '/F'], capture_output=True)
            say('stopped ' + line)
        dismount(live, root.drive, ['-Sandbox', '-Force'])
    for line in pwsh_lines(CLOSE_PAGES.format(pattern=SANDBOX_PAGE)):
        say('browser: ' + line)
    mounted = mounted_images(live)
    for drive in older_baselines(mounted):
        dismount(live, drive, [])
    for drive, (backup, boxed) in sorted(mounted.items()):
        if Path(drive + '/').exists():
            say('{} stays mounted{}{}'.format(drive, ' (sandbox)' if boxed else '',
                                              '' if backup else ' (backup time unknown)'))


# --- review --------------------------------------------------------------------------------------------------

BC_SESSIONS = Path('Scooter Software/Beyond Compare 5/BCSessions.xml')
# Below scratch, which the session filters leave out of the right side.
REVIEW_BASE = 'LCM_Inventory/scratch/sandbox-base/Git_Repositories'


def export_base(root):
    """The tree as init left it, written from the safeguard commits: the quiet left side of a sandbox review."""
    root = Path(root)
    marker = read_marker(root)
    base = root / REVIEW_BASE
    if base.exists():
        clear_tree(base)
    for repo, state in marker['repos'].items():
        raw = git(root / repo, 'archive', '--format=tar', state['safeguard']).stdout
        with tarfile.open(fileobj=io.BytesIO(raw)) as archive:
            # Written one by one: extractall resolves real paths, which a mounted image cannot do.
            for item in archive.getmembers():
                parts = Path(item.name).parts
                if item.isfile() and '..' not in parts and not Path(item.name).anchor:
                    target = base.joinpath(repo, *parts)
                    target.parent.mkdir(parents=True, exist_ok=True)
                    target.write_bytes(archive.extractfile(item).read())
    return base


def write_sessions(path, sides):
    """Beyond Compare sessions of the sandbox, copied from _LCM. An existing one keeps its settings; only its
    two folders are set. _LCM itself is not changed."""
    path = Path(path)
    tree = ElementTree.parse(path)
    parents = {child: parent for parent in tree.iter() for child in parent}
    found = {node.get('Value'): node for node in tree.iter('TDirCompareSession')}
    if '_LCM' not in found:
        raise SandboxError('The _LCM Beyond Compare session is missing in ' + str(path))
    for name, (left, right) in sides.items():
        node = found.get(name)
        if node is None:
            node = ElementTree.fromstring(ElementTree.tostring(found['_LCM']))
            node.set('Value', name)
            parent = parents[found['_LCM']]
            parent.insert(list(parent).index(found['_LCM']) + 1, node)
        node.find('./Specs/Left').set('Value', str(left))
        node.find('./Specs/Right').set('Value', str(right))
    shutil.copy2(path, str(path) + '.before-sandbox-review')
    tree.write(path, encoding='utf-8', xml_declaration=True)


def review(root, live, sessions=None):
    """Prepare the review of a sandbox; runs on live, which owns the Beyond Compare settings."""
    root = check_sandbox_target(root)
    if not read_marker(root):
        raise SandboxError('Not a sandbox: ' + str(root))
    running = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq BCompare.exe'], capture_output=True)
    if b'BCompare.exe' in running.stdout:
        raise SandboxError('Close Beyond Compare first: it overwrites its session file when it closes.')
    base = export_base(root)
    sessions = sessions or Path(os.environ['APPDATA']) / BC_SESSIONS
    write_sessions(sessions, {'_Sandbox': (base, root), '_Sandbox_Live': (live, root)})
    say('Beyond Compare sessions ready: _Sandbox (work done in the sandbox) and _Sandbox_Live (live against '
        'sandbox). Set the live side of _Sandbox_Live to read-only.')


# --- new ------------------------------------------------------------------------------------------------------

def mounted_root(drive):
    return Path(drive[0].upper() + ':/Git_Repositories')


def run_pwsh(script, *args):
    result = subprocess.run(['pwsh.exe', '-NoProfile', '-File', str(script)] + list(args))
    if result.returncode != 0:
        raise SandboxError('{} failed (exit {}).'.format(script.name, result.returncode))


def newest_image(folder, since):
    found = [item for item in Path(folder).glob('*.mrimgx')
             if datetime.date.fromtimestamp(item.stat().st_mtime) >= since]
    if not found:
        raise SandboxError('No image from {} or later in {}.'.format(since, folder))
    return max(found, key=lambda item: item.stat().st_mtime)


def new(get_baseline, live):
    """Provide a mounted image and return its Git_Repositories folder."""
    tools = Path(live) / 'LCM_Inventory/tools'
    if get_baseline and re.fullmatch(r'[A-Za-z]:\\?', get_baseline):
        return check_sandbox_target(mounted_root(get_baseline))
    before = {drive for drive in CANDIDATE_DRIVES if volume(drive)}
    if get_baseline:
        image = newest_image(IMAGE_DIR, datetime.date.fromisoformat(get_baseline))
        say('Mounting ' + str(image))
        run_pwsh(tools / 'Invoke-MacriumBcrReview.ps1', '-Image', str(image), '-NoLaunch')
    else:
        say('Creating a new Macrium increment and mounting it.')
        run_pwsh(tools / 'Start-MacriumDailyBackup.ps1', '-BackupType', 'Inc', '-ForceNewBackup', '-Mount',
                 '-NoLaunchReview')
    added = sorted(drive for drive in CANDIDATE_DRIVES if volume(drive) and drive not in before)
    if len(added) != 1:
        raise SandboxError('Cannot tell which drive was mounted; use -getBaseline <drive:>.')
    return check_sandbox_target(mounted_root(added[0]))


# --- command line ----------------------------------------------------------------------------------------------

def ask(text):
    return input(text + ' [y/N]: ').strip().lower() == 'y'


def parser():
    top = argparse.ArgumentParser(description='LCM sandbox on a mounted Macrium image (CRP-253).')
    commands = top.add_subparsers(dest='command', required=True)
    item = commands.add_parser('new', help='live: create (or take) a baseline, mount it, run init from it')
    item.add_argument('-getBaseline', metavar='DATE|DRIVE:',
                      help='take the newest image of that date (YYYY-MM-DD) or later, or a mounted drive')
    item = commands.add_parser('init', help='make a mounted image a sandbox (refuses the live system)')
    item.add_argument('--root', help='Git_Repositories of the mounted image (default: the tree of this script)')
    commands.add_parser('deinit', help='remove the safeguards from the tree of this script')
    commands.add_parser('saved', help='sandbox: record that the drive is about to be saved (before a reboot)')
    commands.add_parser('status', help='show the state file of the tree of this script')
    commands.add_parser('relocate', help='restored sandbox: move it to the drive it is now on')
    item = commands.add_parser('transfer', help='sandbox: copy Git_Repositories to J:')
    item.add_argument('--target', default=TRANSFER_DIR)
    item = commands.add_parser('review', help='live: set up the Beyond Compare sessions for a mounted sandbox')
    item.add_argument('--root', required=True, help='Git_Repositories of the sandbox')
    for name, text in (('awake', 'the one sandbox whose daemon runs'), ('sleep', 'stop the daemon of a sandbox'),
                       ('shutdown', 'live: stop sandboxes, free their drives, dismount older baselines')):
        item = commands.add_parser(name, help=text)
        item.add_argument('drive', nargs='?', help='drive of the sandbox (default: the tree of this script)')
    item = commands.add_parser('pull', help='live: bring a transfer back')
    item.add_argument('--mode', choices=('merge', 'replace'), required=True)
    item.add_argument('--source', default=TRANSFER_DIR)
    item.add_argument('--dry-run', action='store_true')
    return top


def main(argv=None):
    args = parser().parse_args(argv)
    own = Path(__file__).resolve().parents[2]
    try:
        if args.command == 'new':
            root = new(args.getBaseline, own)
            script = root / SELF
            python = TOOLS / 'Python314/python.exe'
            if not script.is_file() or not python.is_file():
                script, python = Path(__file__).resolve(), Path(sys.executable)
                say('The image has no copy of this script; the live script acts on it.')
            return subprocess.run([str(python), '-I', str(script), 'init', '--root', str(root)],
                                  env=clean_env(root)).returncode
        if args.command == 'init':
            root = check_sandbox_target(args.root or own)
            for name in user_overrides():
                say('WARNING: {} is set in your Claude user settings; the sandbox AI will use that value. '
                    'Keep it as a Windows user variable instead.'.format(name))
            appdata = os.environ.get('APPDATA')
            init(root, profile=Path(appdata) / 'Code - Insiders' if appdata else None,
                 shared=Path.home() / LIVE_SHARED)
            morning(root)
            say('Sandbox ready. Start its IDE with ' + str(root / 'sandbox.cmd'))
        elif args.command == 'review':
            if own.drive.upper() != live_root().drive.upper():
                raise SandboxError('review runs from the live tree.')
            review(args.root, own)
        elif args.command == 'shutdown':
            if own.drive.upper() != live_root().drive.upper():
                raise SandboxError('shutdown runs from the live tree.')
            roots = [check_sandbox_target(mounted_root(args.drive))] if args.drive else mounted_sandboxes()
            shutdown(roots, own)
        elif args.command in ('awake', 'sleep'):
            target = check_sandbox_target(mounted_root(args.drive) if args.drive else own)
            (awake if args.command == 'awake' else sleep)(target)
        elif args.command == 'deinit':
            deinit(own)
        elif args.command in ('saved', 'status'):
            marker = read_marker(own)
            if not marker:
                raise SandboxError('Not a sandbox: ' + str(own))
            if args.command == 'saved':
                record(marker, 'saved', 'saved')
                write_marker(own, marker)
            say(describe(marker))
        elif args.command == 'relocate':
            relocate(check_sandbox_target(own))
        elif args.command == 'transfer':
            marker = read_marker(own)
            if not marker or Path(marker['root']).drive.upper() != own.drive.upper():
                raise SandboxError('transfer runs from inside a sandbox (after a move: relocate first).')
            transfer(own, args.target)
        else:
            if own.drive.upper() != live_root().drive.upper():
                raise SandboxError('pull runs from the live tree.')
            pull(args.source, own, args.mode, ask, dry_run=args.dry_run)
    except SandboxError as error:
        say('[ERROR] ' + str(error))
        return 1
    except (KeyboardInterrupt, EOFError):
        say('Stopped.')
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
