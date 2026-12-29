"""
# lcm_browser_extension.py

Module: tools/lcm_browser_extension.py
Purpose: Builds, installs, removes and checks the LCM Display Tabs browser extension (CRP-414) for the Windows
         default browser.
Path: LCM_Inventory/tools/lcm_browser_extension.py
Authors: Rolf, Claude
Version: 10.8.0
Status: Draft
Date: 2026-12-20 00:00:00
Implementation Choices (CRP-414):
  - The browser is the Windows default browser (UserChoice ProgId of http -> its open command); LCM never chooses
    one (CRP-381 T4). A Firefox-based browser (omni.ja with the enterprise policy engine) gets the extension
    through distribution/policies.json of its install folder (operator 2026-12-20): ExtensionSettings
    force_installed from the built file, and xpinstall.signatures.required = false (locked) while the extension is
    not signed (allowed where MOZ_REQUIRE_SIGNING is false, e.g. Zen 1.27b). Other entries of an existing policy
    file are kept; the file before the first change is saved as policies.json.lcm-backup.
  - Chromium browsers (Edge, Chrome) allow off-store extensions only on managed machines or as "Load unpacked" in
    developer mode; the tool prints those one-time steps (install/Installation.md) and changes nothing.
  - status: installed and active in the browser's default profile (extensions.json of the profile named in
    profiles.ini [Install<hash>]), and connected (DO daemon GET /ext/status). Exit 0 installed, 1 not installed /
    not active, 2 the check could not run.
  - The built file goes to data/artifacts/extensions/ (git-ignored, auto-accepted mechanical artifact, RULE-EFF-001).
  - Edge (operator 2026-12-20): when Edge is the default browser or has an open window, status also checks Edge: the
    Chromium build (Manifest V3, data/artifacts/extensions/chromium/lcm-display-tabs/, same background script) must
    be loaded and enabled in an Edge profile (Preferences / Secure Preferences, extensions.settings entry whose path
    is that folder). Off-store extensions cannot be installed into Edge by a tool on an unmanaged machine, so
    install --browser edge builds the folder and prints the one-time "Load unpacked" steps.
"""

import argparse
import configparser
import csv
import ctypes
import ctypes.wintypes
import io
import json
import os
import re
import shlex
import shutil
import subprocess
import sys
import urllib.request
import winreg
import zipfile

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
SOURCE_DIR = os.path.join(INVENTORY_ROOT, 'extensions', 'lcm-display-tabs')
BUILD_DIR = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'extensions')
XPI_PATH = os.path.join(BUILD_DIR, 'lcm-display-tabs.xpi')
CHROMIUM_DIR = os.path.join(BUILD_DIR, 'chromium', 'lcm-display-tabs')
CHROMIUM_MANIFEST = 'manifest.chromium.json'
EDGE_USER_DATA = os.path.join(os.environ.get('LOCALAPPDATA', ''), 'Microsoft', 'Edge', 'User Data')
EXTENSION_ID = 'lcm-display-tabs@lcm.local'
SIGNING_PREF = 'xpinstall.signatures.required'
DAEMON = 'http://127.0.0.1:9876'
VERSION = '10.8.0'

HELP = """lcm_browser_extension.py v{0} - LCM Display Tabs browser extension (CRP-414)

USAGE:
  python lcm_browser_extension.py browser                 the Windows default browser and its kind
  python lcm_browser_extension.py pack                    build data/artifacts/extensions/lcm-display-tabs.xpi
                                                          and the Chromium folder .../chromium/lcm-display-tabs
  python lcm_browser_extension.py install --confirm       pack and register the extension (Firefox-based:
                                                          distribution/policies.json; restart the browser after)
  python lcm_browser_extension.py install --browser edge  pack and print the one-time Edge steps (Load unpacked)
  python lcm_browser_extension.py uninstall --confirm     remove the LCM entries from the policy file
  python lcm_browser_extension.py status [--quiet]        installed / active in the default browser's profile and,
                                                          when Edge is the default or has an open window, in Edge
  -h, --help                                              this help

Exit codes: 0 ok, 1 not installed / not active (status) or refused, 2 could not run.
""".format(VERSION)


def default_browser():
    """Return (exe path, progid) of the Windows default browser for http."""
    key_path = r'Software\Microsoft\Windows\Shell\Associations\UrlAssociations\http\UserChoice'
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path) as key:
        progid = winreg.QueryValueEx(key, 'ProgId')[0]
    with winreg.OpenKey(winreg.HKEY_CLASSES_ROOT, progid + r'\shell\open\command') as key:
        command = winreg.QueryValue(key, None)
    exe = shlex.split(command, posix=False)[0].strip('"')
    return exe, progid


def browser_kind(exe):
    """firefox-based (policy engine in omni.ja), chromium or unknown."""
    folder = os.path.dirname(exe)
    omni = os.path.join(folder, 'omni.ja')
    if os.path.isfile(omni):
        try:
            with zipfile.ZipFile(omni) as z:
                names = set(z.namelist())
                constants = z.read('modules/AppConstants.sys.mjs').decode('utf-8', 'replace')
        except (OSError, KeyError, zipfile.BadZipFile):
            return 'unknown', {}
        app = re.search(r'MOZ_APP_NAME:\s*"([^"]+)"', constants)
        signing = re.search(r'MOZ_REQUIRE_SIGNING:\s*(\w+)', constants)
        info = {'app_name': app.group(1) if app else '', 'require_signing': signing.group(1) if signing else '',
                'policies': 'modules/EnterprisePolicies.sys.mjs' in names}
        return 'firefox-based', info
    name = os.path.basename(exe).lower()
    if name in ('msedge.exe', 'chrome.exe', 'brave.exe', 'vivaldi.exe'):
        return 'chromium', {}
    return 'unknown', {}


def pack():
    manifest_path = os.path.join(SOURCE_DIR, 'manifest.json')
    with open(manifest_path, encoding='utf-8') as fh:
        manifest = json.load(fh)
    os.makedirs(BUILD_DIR, exist_ok=True)
    tmp = XPI_PATH + '.tmp'
    with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
        for name in sorted(os.listdir(SOURCE_DIR)):
            full = os.path.join(SOURCE_DIR, name)
            if os.path.isfile(full) and name != CHROMIUM_MANIFEST:
                info = zipfile.ZipInfo(name, date_time=(2026, 1, 1, 0, 0, 0))  # deterministic archive
                info.compress_type = zipfile.ZIP_DEFLATED
                with open(full, 'rb') as fh:
                    z.writestr(info, fh.read())
    os.replace(tmp, XPI_PATH)
    print('[INFO] built {0} (version {1})'.format(XPI_PATH, manifest.get('version')))
    # Chromium build: same files, manifest.chromium.json as manifest.json (Manifest V3)
    os.makedirs(CHROMIUM_DIR, exist_ok=True)
    for name in sorted(os.listdir(SOURCE_DIR)):
        full = os.path.join(SOURCE_DIR, name)
        if not os.path.isfile(full) or name == 'manifest.json':
            continue
        target = 'manifest.json' if name == CHROMIUM_MANIFEST else name
        shutil.copyfile(full, os.path.join(CHROMIUM_DIR, target))
    print('[INFO] built {0} (Chromium, Manifest V3)'.format(CHROMIUM_DIR))
    return manifest.get('version')


def visible_window_processes():
    """Image names (lower case) of processes that own a visible top-level window with a title."""
    user32 = ctypes.windll.user32
    pids = set()

    @ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.wintypes.HWND, ctypes.wintypes.LPARAM)
    def callback(hwnd, _lparam):
        if user32.IsWindowVisible(hwnd) and user32.GetWindowTextLengthW(hwnd) > 0:
            pid = ctypes.wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
            pids.add(pid.value)
        return True

    user32.EnumWindows(callback, 0)
    proc = subprocess.run(['tasklist', '/FO', 'CSV', '/NH'], capture_output=True, text=True, timeout=30)
    names = set()
    for row in csv.reader(io.StringIO(proc.stdout)):
        if len(row) >= 2 and row[1].isdigit() and int(row[1]) in pids:
            names.add(row[0].lower())
    return names


def edge_extension_state():
    """(installed, enabled, profile) of the Chromium build in any Edge profile."""
    want = os.path.normcase(os.path.abspath(CHROMIUM_DIR))
    if not os.path.isdir(EDGE_USER_DATA):
        return False, False, ''
    for profile in sorted(os.listdir(EDGE_USER_DATA)):
        if profile != 'Default' and not profile.startswith('Profile '):
            continue
        for prefs_name in ('Secure Preferences', 'Preferences'):
            prefs = os.path.join(EDGE_USER_DATA, profile, prefs_name)
            if not os.path.isfile(prefs):
                continue
            try:
                with open(prefs, encoding='utf-8') as fh:
                    settings = json.load(fh).get('extensions', {}).get('settings', {})
            except (OSError, ValueError):
                continue
            for entry in settings.values():
                path = entry.get('path') if isinstance(entry, dict) else None
                if path and os.path.normcase(os.path.abspath(path)) == want:
                    enabled = not entry.get('disable_reasons') and entry.get('state', 1) != 0
                    return True, enabled, profile
    return False, False, ''


def edge_steps():
    print('[ACTION] Edge, one time (off-store extensions cannot be installed by a tool on an unmanaged machine):')
    print('         1. open edge://extensions   2. switch on "Developer mode"   3. "Load unpacked" and choose')
    print('         ' + CHROMIUM_DIR)
    print('         Check afterwards: lcm_browser_extension.py status')


def file_url(path):
    return 'file:///' + path.replace('\\', '/')


def policy_path(exe):
    return os.path.join(os.path.dirname(exe), 'distribution', 'policies.json')


def read_policies(path):
    if not os.path.isfile(path):
        return {'policies': {}}
    with open(path, encoding='utf-8') as fh:
        doc = json.load(fh)
    doc.setdefault('policies', {})
    return doc


def write_policies(path, doc):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    backup = path + '.lcm-backup'
    if os.path.isfile(path) and not os.path.isfile(backup):
        shutil.copy2(path, backup)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(doc, fh, indent=2, ensure_ascii=False)
        fh.write('\n')
    os.replace(tmp, path)


def install(exe, kind, info):
    if kind == 'chromium':
        pack()
        edge_steps()
        return 0
    if kind != 'firefox-based' or not info.get('policies'):
        print('[ERROR] default browser {0}: no supported install route (kind {1})'.format(exe, kind))
        return 1
    pack()
    path = policy_path(exe)
    doc = read_policies(path)
    pol = doc['policies']
    pol.setdefault('ExtensionSettings', {})[EXTENSION_ID] = {
        'installation_mode': 'force_installed', 'install_url': file_url(XPI_PATH)}
    if info.get('require_signing') == 'false':
        pol.setdefault('Preferences', {})[SIGNING_PREF] = {'Value': False, 'Status': 'locked'}
    write_policies(path, doc)
    print('[ACTION] policy written: {0} (extension {1} force-installed from {2})'.format(path, EXTENSION_ID, XPI_PATH))
    print('[ACTION] restart the browser once; then: lcm_browser_extension.py status')
    return 0


def uninstall(exe):
    path = policy_path(exe)
    if not os.path.isfile(path):
        print('[INFO] no policy file: ' + path)
        return 0
    doc = read_policies(path)
    pol = doc['policies']
    pol.get('ExtensionSettings', {}).pop(EXTENSION_ID, None)
    pol.get('Preferences', {}).pop(SIGNING_PREF, None)
    for key in ('ExtensionSettings', 'Preferences'):
        if key in pol and not pol[key]:
            del pol[key]
    write_policies(path, doc)
    print('[ACTION] LCM entries removed from ' + path + '; restart the browser')
    return 0


def default_profile(app_name, progid):
    """Profile folder of the browser installation (profiles.ini [Install<hash>], hash = ProgId suffix)."""
    base = os.path.join(os.environ.get('APPDATA', ''), app_name)
    ini = os.path.join(base, 'profiles.ini')
    if not os.path.isfile(ini):
        return None
    cfg = configparser.ConfigParser(interpolation=None, strict=False)
    cfg.optionxform = str
    cfg.read(ini, encoding='utf-8')
    install_hash = progid.rsplit('-', 1)[-1]
    section = 'Install' + install_hash
    if cfg.has_section(section) and cfg.get(section, 'Default', fallback=''):
        return os.path.join(base, cfg.get(section, 'Default').replace('/', os.sep))
    return None


def daemon_status():
    try:
        with urllib.request.urlopen(DAEMON + '/ext/status', timeout=3) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except (OSError, ValueError):
        return None


def status(exe, progid, kind, info, quiet):
    result = {'browser': exe, 'kind': kind, 'installed': False, 'active': False, 'version': '', 'connected': None}
    if kind == 'firefox-based':
        profile = default_profile(info.get('app_name', ''), progid)
        result['profile'] = profile
        ext_json = os.path.join(profile, 'extensions.json') if profile else ''
        if ext_json and os.path.isfile(ext_json):
            with open(ext_json, encoding='utf-8') as fh:
                addons = json.load(fh).get('addons', [])
            for addon in addons:
                if addon.get('id') == EXTENSION_ID:
                    result.update(installed=True, active=bool(addon.get('active')), version=addon.get('version', ''))
    elif kind == 'chromium' and os.path.basename(exe).lower() == 'msedge.exe':
        installed, enabled, profile = edge_extension_state()
        result.update(installed=installed, active=enabled, profile=profile)
    daemon = daemon_status()
    if daemon is not None:
        result['connected'] = bool(daemon.get('connected'))
    ok = result['installed'] and result['active']
    messages = []
    if not ok:
        messages.append('not installed or not active in the default browser ({0}); run lcm_browser_extension.py '
                        'install --confirm{1}'.format(os.path.basename(exe), '' if kind == 'chromium'
                                                      else ' and restart the browser'))
    # Edge as the active browser (operator 2026-12-20): an open Edge window while Edge is not the default
    edge_default = os.path.basename(exe).lower() == 'msedge.exe'
    if not edge_default and 'msedge.exe' in visible_window_processes():
        installed, enabled, profile = edge_extension_state()
        result['edge'] = {'open_window': True, 'installed': installed, 'active': enabled, 'profile': profile}
        if not (installed and enabled):
            ok = False
            messages.append('Edge has an open window but the extension is not loaded and enabled there; run '
                            'lcm_browser_extension.py install --browser edge')
    if not quiet:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        print('[{0}] LCM Display Tabs: {1}'.format(
            'OK' if ok else 'ATTENTION',
            'installed and active (version {0})'.format(result['version']) if ok else '; '.join(messages)))
    return 0 if ok else 1


def main(argv):
    if not argv or any(a in ('-h', '--help', '-?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('action', choices=['browser', 'pack', 'install', 'uninstall', 'status'])
    parser.add_argument('--confirm', action='store_true')
    parser.add_argument('--browser', choices=['default', 'edge'], default='default')
    parser.add_argument('--quiet', action='store_true')
    args = parser.parse_args(argv)
    if args.action == 'pack':
        pack()
        return 0
    try:
        exe, progid = default_browser()
    except OSError as e:
        print('[ERROR] default browser not readable: {0}'.format(e))
        return 2
    kind, info = browser_kind(exe)
    if args.action == 'browser':
        print(json.dumps({'exe': exe, 'progid': progid, 'kind': kind, 'info': info}, indent=2))
        return 0
    if args.action == 'status':
        return status(exe, progid, kind, info, args.quiet)
    if args.action == 'install' and args.browser == 'edge':
        pack()
        edge_steps()
        return 0
    if not args.confirm:
        print('[ERROR] {0} changes the browser installation; add --confirm'.format(args.action))
        return 1
    if args.action == 'install':
        return install(exe, kind, info)
    return uninstall(exe)


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
