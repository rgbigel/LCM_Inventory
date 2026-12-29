#!/usr/bin/env python3
"""
Module: tools/build_do.py
Purpose: Builds DoT/do.exe from src/do with the PE version resource taken from the one version constant
         (src/do/version.go): go-winres writes the .syso, go vet / go test / go build follow; --deploy replaces
         DoT/do.exe and restarts the DO daemon, then checks FileVersion, ProductVersion and the /status version.
Path: LCM_Inventory/tools/build_do.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-430, operator 2026-12-24): go-winres (`simply`, manifest none, so the binary keeps its
         execution behaviour) is the resource tool; go and go-winres are requisite entries of the tools.db table
         runtimes (RULE-PY-010 lookup, no PATH guess). The .syso (rsrc_windows_amd64.syso) is kept in src/do so a
         plain `go build` also embeds the version. Deploy: a running exe can be renamed but not overwritten, so the
         old binary becomes do.exe.old before the copy; the daemon is stopped with POST /stop and started again
         through its logon task (LCM_DesktopDaemon_<user>).
Caveats: the daemon is unreachable for a few seconds during --deploy; a do.exe.old that is still locked stays and is
         removed by the next deploy.
Usage:
  build_do.py [--deploy] [--skip-tests] [-h]
PREREQUISITES:
  runtimes go and go-winres in LCM_Inventory/data/tools/tools.db (Get-LcmRuntime.py list).
"""

import argparse
import ctypes
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

# RULE-PY-007: workspace root = two levels above this file (LCM_Inventory/tools/).
ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / 'LCM_Inventory'
SRC = INVENTORY / 'src' / 'do'
TARGET = INVENTORY / 'DoT' / 'do.exe'
BUILD_DIR = INVENTORY / 'scratch' / 'do-build'
VERSION_RE = re.compile(r'(?m)^const Version = "(\d+\.\d+\.\d+)"')
PRODUCT_RE = re.compile(r'(?m)^const ProductName = "([^"]+)"')
PORT = int(os.environ.get('LCM_DAEMON_PORT', '9876'))


def runtime(key: str) -> str:
    """Executable path of a requisite runtime from tools.db (RULE-PY-010)."""
    db = INVENTORY / 'data' / 'tools' / 'tools.db'
    con = sqlite3.connect('file:' + db.as_posix() + '?mode=ro', uri=True)
    try:
        row = con.execute('SELECT executable_path FROM runtimes WHERE runtime_key = ?', (key,)).fetchone()
    finally:
        con.close()
    if row is None or not Path(row[0]).is_file():
        sys.exit('[ERROR] runtime ' + key + ' missing in tools.db or not on disk (Get-LcmRuntime.py list)')
    return row[0]


def source_identity() -> tuple[str, str]:
    text = (SRC / 'version.go').read_text(encoding='utf-8')
    version, product = VERSION_RE.search(text), PRODUCT_RE.search(text)
    if version is None or product is None:
        sys.exit('[ERROR] src/do/version.go has no Version / ProductName constant')
    return version.group(1), product.group(1)


def run(args: list[str]) -> None:
    print('[RUN] ' + ' '.join(Path(args[0]).name if i == 0 else a for i, a in enumerate(args)))
    result = subprocess.run(args, cwd=SRC)
    if result.returncode != 0:
        sys.exit('[ERROR] exit ' + str(result.returncode))


def file_versions(path: Path) -> tuple[str, str]:
    """(FileVersion, ProductVersion) strings of the PE version resource, empty when there is none."""
    ver = ctypes.windll.version
    size = ver.GetFileVersionInfoSizeW(str(path), None)
    if not size:
        return '', ''
    data = ctypes.create_string_buffer(size)
    ver.GetFileVersionInfoW(str(path), 0, size, data)
    values = []
    for name in ('FileVersion', 'ProductVersion'):
        ptr, length = ctypes.c_void_p(), ctypes.c_uint()
        found = ver.VerQueryValueW(data, '\\StringFileInfo\\040904b0\\' + name, ctypes.byref(ptr), ctypes.byref(length))
        values.append(ctypes.wstring_at(ptr, length.value).rstrip('\x00') if found and length.value else '')
    return values[0], values[1]


def daemon_status() -> dict | None:
    try:
        with urllib.request.urlopen('http://127.0.0.1:' + str(PORT) + '/status', timeout=2) as resp:
            return json.loads(resp.read().decode('utf-8'))
    except (OSError, ValueError):
        return None


def daemon_headers() -> dict:
    """Content type and daemon key (LcmDoClient.psm1 verifies the listener before it gives the key)."""
    module = INVENTORY / 'modules' / 'LcmDoClient.psm1'
    script = ("Import-Module -Name '" + str(module) + "'; (Get-LcmDaemonHeaders -Port " + str(PORT) + ")['X-LCM-Key']")
    key = subprocess.run(['pwsh.exe', '-NoProfile', '-Command', script], capture_output=True, text=True).stdout.strip()
    headers = {'Content-Type': 'application/json'}
    if key:
        headers['X-LCM-Key'] = key
    return headers


def deploy(built: Path, version: str) -> None:
    # Before the binary is replaced: afterwards the running daemon no longer matches DoT/do.exe.
    headers = daemon_headers()
    old = TARGET.with_name('do.exe.old')
    if old.exists():
        try:
            old.unlink()
        except OSError:
            old = TARGET.with_name('do.exe.old-' + time.strftime('%Y%m%d%H%M%S'))
    if TARGET.exists():
        TARGET.rename(old)
    shutil.copy2(built, TARGET)
    print('[DEPLOY] ' + str(TARGET.relative_to(ROOT)) + ' replaced (previous binary: ' + old.name + ')')
    request = urllib.request.Request('http://127.0.0.1:' + str(PORT) + '/stop', data=b'{}', method='POST',
                                     headers=headers)
    try:
        urllib.request.urlopen(request, timeout=3).read()
    except OSError:
        print('[DEPLOY] daemon did not answer /stop (not running)')
    for _ in range(20):
        if daemon_status() is None:
            break
        time.sleep(0.5)
    task = 'LCM_DesktopDaemon_' + os.environ.get('USERNAME', '')
    subprocess.run(['schtasks', '/Run', '/TN', task], check=False, capture_output=True)
    for _ in range(30):
        status = daemon_status()
        if status is not None:
            print('[DEPLOY] daemon ' + str(status.get('status')) + ', /status version ' + str(status.get('version')))
            if status.get('version') != version:
                sys.exit('[ERROR] /status version differs from the source version ' + version)
            return
        time.sleep(0.5)
    sys.exit('[ERROR] daemon did not come back (task ' + task + ')')


def main() -> int:
    parser = argparse.ArgumentParser(description='Build DoT/do.exe with the PE version resource from src/do/version.go.')
    parser.add_argument('--deploy', action='store_true', help='replace DoT/do.exe and restart the DO daemon')
    parser.add_argument('--skip-tests', action='store_true', help='skip go vet and go test')
    args = parser.parse_args()
    version, product = source_identity()
    go, winres = runtime('go'), runtime('go-winres')
    print('[BUILD] ' + product + ' ' + version)
    run([winres, 'simply', '--arch', 'amd64', '--out', 'rsrc', '--manifest', 'none',
         '--product-version', version, '--file-version', version, '--product-name', product,
         '--file-description', 'LCM DO gateway and desktop daemon', '--original-filename', 'do.exe',
         '--copyright', 'Rolf'])
    if not args.skip_tests:
        run([go, 'vet', './...'])
        run([go, 'test', './...'])
    BUILD_DIR.mkdir(parents=True, exist_ok=True)
    built = BUILD_DIR / 'do.exe'
    run([go, 'build', '-o', str(built), '.'])
    file_version, product_version = file_versions(built)
    print('[CHECK] FileVersion ' + (file_version or '-') + ', ProductVersion ' + (product_version or '-'))
    if not file_version.startswith(version) or not product_version.startswith(version):
        sys.exit('[ERROR] version resource does not carry ' + version)
    if args.deploy:
        deploy(built, version)
        file_version, _ = file_versions(TARGET)
        print('[CHECK] deployed FileVersion ' + file_version)
    return 0


if __name__ == '__main__':
    sys.exit(main())
