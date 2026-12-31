"""Operator elevation permissions and agent activation (CRP-511).

Module: tools/lcm_elevation.py
Purpose: Keep the permanent permissions (script and file hash) and the activation of agents in tools.db, then export
    the DO elevation policy. Every change needs an elevated process; list does not.
Path: LCM_Inventory/tools/lcm_elevation.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-31 21:00:00
Usage: lcm_elevation.py list
       lcm_elevation.py grant --script <root-relative> --sha256 <hex>
       lcm_elevation.py revoke --script <root-relative>
       lcm_elevation.py activate --name <agent> [--dialog] [--use]
       lcm_elevation.py deactivate --name <agent>
"""

import argparse
import ctypes
import datetime
import getpass
import os
import sqlite3
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

TOOLS = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(TOOLS, '..', 'data', 'tools', 'tools.db')
AGENTS = (('Claude Code', 'claude.exe'), ('GitHub Copilot', 'copilot-runtime.exe'), ('Antigravity', 'agy.exe;antigravity.exe;antigravity ide.exe'))


def connect(path):
    con = sqlite3.connect(path)
    con.execute('CREATE TABLE IF NOT EXISTS operator_grants (script TEXT PRIMARY KEY, sha256 TEXT NOT NULL, '
                'granted_at TEXT NOT NULL, granted_by TEXT NOT NULL)')
    con.execute('CREATE TABLE IF NOT EXISTS agents (name TEXT PRIMARY KEY, program TEXT NOT NULL, '
                'may_dialog INTEGER NOT NULL DEFAULT 0, may_use INTEGER NOT NULL DEFAULT 0, changed_at TEXT)')
    con.executemany('INSERT OR IGNORE INTO agents (name, program) VALUES (?, ?)', AGENTS)
    # the program names of a known agent follow this file; its activation stays
    con.executemany('UPDATE agents SET program = ? WHERE name = ?', [(p, n) for n, p in AGENTS])
    return con


def script_key(path):
    return path.replace('\\', '/').strip().lower()


def change(con, args):
    """Apply one change; returns the message, raises ValueError when it cannot apply."""
    now = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    if args.action == 'grant':
        key = script_key(args.script)
        known = {script_key(r[0]) for r in con.execute('SELECT relative_path FROM tools')}
        if key == 'lcm_inventory/tools/set-lcmelevationgrant.ps1':
            raise ValueError('the permission script itself is never kept')
        if key not in known:
            raise ValueError('not a catalogued script: ' + args.script)
        if len(args.sha256) != 64:
            raise ValueError('sha256 must have 64 characters')
        con.execute('INSERT OR REPLACE INTO operator_grants VALUES (?, ?, ?, ?)',
                    (key, args.sha256.lower(), now, getpass.getuser()))
        return 'permission kept: ' + key
    if args.action == 'revoke':
        if not con.execute('DELETE FROM operator_grants WHERE script = ?', (script_key(args.script),)).rowcount:
            raise ValueError('no permission for ' + args.script)
        return 'permission removed: ' + args.script
    dialog, use = (args.dialog, args.use) if args.action == 'activate' else (False, False)
    if not con.execute('UPDATE agents SET may_dialog = ?, may_use = ?, changed_at = ? WHERE name = ?',
                       (int(dialog), int(use), now, args.name)).rowcount:
        raise ValueError('unknown agent: ' + args.name)
    return '{0}: dialog {1}, use {2}'.format(args.name, dialog, use)


def main(argv):
    parser = argparse.ArgumentParser(description='Elevation permissions and agent activation (CRP-511).')
    parser.add_argument('action', choices=['list', 'grant', 'revoke', 'activate', 'deactivate'])
    parser.add_argument('--script', default='')
    parser.add_argument('--sha256', default='')
    parser.add_argument('--name', default='')
    parser.add_argument('--dialog', action='store_true', help='may open the elevation dialog')
    parser.add_argument('--use', action='store_true', help='may use permanent permissions')
    parser.add_argument('--db', default=DB_PATH)
    args = parser.parse_args(argv)
    if args.action != 'list' and args.db == DB_PATH and not ctypes.windll.shell32.IsUserAnAdmin():
        print('[ELEVATION] a change needs an elevated process')
        return 1
    con = connect(args.db)
    try:
        if args.action == 'list':
            for row in con.execute('SELECT script, sha256, granted_at, granted_by FROM operator_grants'):
                print('permission  {0}  {1}  {2}  {3}'.format(row[0], row[1][:12], row[2], row[3]))
            for row in con.execute('SELECT name, may_dialog, may_use FROM agents ORDER BY name'):
                print('agent       {0}  dialog={1}  use={2}'.format(*row))
        else:
            try:
                print('[ELEVATION] ' + change(con, args))
            except ValueError as error:
                print('[ELEVATION] ' + str(error))
                return 1
        con.commit()
    finally:
        con.close()
    if args.action != 'list' and args.db == DB_PATH:
        export = os.path.join(TOOLS, 'Export-LcmElevationPolicy.py')
        return subprocess.run([sys.executable, '-I', export], check=False).returncode
    return 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
