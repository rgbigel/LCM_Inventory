"""
# lcm_display_contract_check.py

Module: tools/lcm_display_contract_check.py
Purpose: Checks every registered standard display against the display contract (CRP-390 T3): loads each display page
         through the DO daemon in headless Edge (fresh profile, DOM after the page scripts and the common layer
         lcm-display-nav.js ran) and reports deviations.
Path: LCM_Inventory/tools/lcm_display_contract_check.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Draft
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-390 T3): only Python is a registered runtime (RULE-PY-010) and its standard library has no
  WebSocket client, so the check reads the DOM that headless Edge dumps after loading (--dump-dom; headless Edge as in
  RULE-DSP-007); Edge is found through the Windows App Paths entry. Checked per display: the standard control group
  (.lcm-std-controls) exists, its controls carry the common labels in the order Theme, Print, Refresh, Help, Back,
  Theme and Refresh are present, Back is present on every display but the home page; one theme state (html
  data-theme and the body class agree) and light in a fresh browser (RULE-DSP-002); the data badge
  (#lcm-display-status, RULE-DSP-017); a page title. Readability in both themes, contrast and layout stay a live test
  checklist (the DOM does not show them).
"""

import argparse
import json
import os
import re
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import winreg
from html.parser import HTMLParser

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling module also under -I
import lcm_display_registry as registry  # noqa: E402

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TOOLS_DB = os.path.join(INVENTORY_ROOT, 'data', 'tools', 'tools.db')
DAEMON = 'http://127.0.0.1:9876'
VERSION = '10.8.0'
KINDS = ['theme', 'print', 'refresh', 'help', 'back']
LABELS = {'theme': '\u25d0 Theme', 'print': '\u2399 Print', 'refresh': '\u21bb Refresh', 'help': '? Help',
          'back': '\u2190 Back'}

HELP = """lcm_display_contract_check.py v{0} - standard displays against the display contract (CRP-390 T3)

USAGE:
  python lcm_display_contract_check.py [--display <id>] [--json] [--budget <ms>] [-h]

OPTIONS:
  --display  check only this display id (default: every registered display with a route)
  --json     one JSON document instead of the text report
  --budget   virtual time for the page scripts in ms (default 6000)
  -h, --help this help

Exit code 0 = no finding, 1 = findings, 2 = the check could not run (no daemon, no Edge).
""".format(VERSION)


class DomScan(HTMLParser):
    """Collects the html / body attributes, the title, the standard control group and the data badge."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.html_theme = None
        self.body_classes = []
        self.title = ''
        self.in_title = False
        self.has_badge = False
        self.group_depth = 0
        self.controls = []
        self.current = None

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        classes = (a.get('class') or '').split()
        if tag == 'html':
            self.html_theme = a.get('data-theme')
        elif tag == 'body':
            self.body_classes = classes
        elif tag == 'title':
            self.in_title = True
        if a.get('id') == 'lcm-display-status':
            self.has_badge = True
        if self.group_depth:
            self.group_depth += 1
            if tag in ('button', 'a') and self.current is None:
                self.current = {'tag': tag, 'text': ''}
        elif 'lcm-std-controls' in classes:
            self.group_depth = 1

    def handle_endtag(self, tag):
        if tag == 'title':
            self.in_title = False
        if self.group_depth:
            if tag in ('button', 'a') and self.current is not None and self.current['tag'] == tag:
                self.controls.append(self.current['text'].strip())
                self.current = None
            self.group_depth -= 1

    def handle_data(self, data):
        if self.in_title:
            self.title += data
        if self.current is not None:
            self.current['text'] += data


def find_edge():
    for hive in (winreg.HKEY_LOCAL_MACHINE, winreg.HKEY_CURRENT_USER):
        try:
            with winreg.OpenKey(hive, r'SOFTWARE\Microsoft\Windows\CurrentVersion\App Paths\msedge.exe') as key:
                path = winreg.QueryValue(key, None)
                if path and os.path.isfile(path):
                    return path
        except OSError:
            continue
    return shutil.which('msedge')


def load_displays(only):
    conn = sqlite3.connect('file:' + TOOLS_DB.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        rows = registry.load(conn)
    finally:
        conn.close()
    out = []
    for r in rows:
        if only and r['display_id'] != only:
            continue
        if not r['routes']:
            continue  # e.g. failure-analysis: opened per report through its caller page
        out.append({'id': r['display_id'], 'route': r['routes'][0], 'home': r['display_id'] == registry.HOME_ID})
    return out


def dump_dom(edge, url, budget):
    profile = tempfile.mkdtemp(prefix='lcm_contract_')
    try:
        proc = subprocess.run(
            [edge, '--headless=new', '--disable-gpu', '--dump-dom', '--virtual-time-budget=' + str(budget),
             '--window-size=1600,1000', '--user-data-dir=' + profile, url],
            capture_output=True, timeout=120)
        return proc.stdout.decode('utf-8', errors='replace')
    finally:
        shutil.rmtree(profile, ignore_errors=True)


def check_display(dom, home):
    scan = DomScan()
    scan.feed(dom)
    findings = []
    if not scan.title.strip():
        findings.append('no page title')
    if scan.html_theme not in ('light', 'dark'):
        findings.append('html data-theme missing (common theme state not applied)')
    else:
        light = 'light-theme' in scan.body_classes
        dark = 'dark-theme' in scan.body_classes
        if light == dark or (scan.html_theme == 'light') != light:
            findings.append('theme state differs: html data-theme={0}, body class {1}'.format(
                scan.html_theme, ' '.join(c for c in scan.body_classes if c.endswith('-theme')) or 'none'))
        if scan.html_theme != 'light':
            findings.append('fresh browser not light (RULE-DSP-002): ' + scan.html_theme)
    if not scan.has_badge:
        findings.append('no data badge #lcm-display-status (RULE-DSP-017)')
    if not scan.controls:
        findings.append('no standard control group .lcm-std-controls')
    else:
        by_label = {v: k for k, v in LABELS.items()}
        kinds = []
        for text in scan.controls:
            kind = by_label.get(re.sub(r'\s+', ' ', text))
            if not kind:
                findings.append('control label not in the common set: "{0}"'.format(text))
            else:
                kinds.append(kind)
        if kinds != sorted(kinds, key=KINDS.index):
            findings.append('control order {0}, expected {1}'.format(kinds, [k for k in KINDS if k in kinds]))
        for need in ('theme', 'refresh') + (() if home else ('back',)):
            if need not in kinds:
                findings.append('control missing: ' + LABELS[need])
    return {'controls': scan.controls, 'theme': scan.html_theme, 'findings': findings}


def main(argv):
    if any(a in ('-h', '--help', '-?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--display')
    parser.add_argument('--json', action='store_true')
    parser.add_argument('--budget', type=int, default=6000)
    args = parser.parse_args(argv)
    edge = find_edge()
    if not edge:
        print('[ERROR] headless Edge not found (App Paths msedge.exe)')
        return 2
    displays = load_displays(args.display)
    if not displays:
        print('[ERROR] no registered display with a route' + (' for id ' + args.display if args.display else ''))
        return 2
    results = []
    for d in displays:
        dom = dump_dom(edge, DAEMON + d['route'], args.budget)
        if '<html' not in dom.lower():
            results.append({'id': d['id'], 'route': d['route'], 'controls': [], 'theme': None,
                            'findings': ['page not loaded (daemon on 9876 running?)']})
            continue
        res = check_display(dom, d['home'])
        res.update({'id': d['id'], 'route': d['route']})
        results.append(res)
    total = sum(len(r['findings']) for r in results)
    if args.json:
        print(json.dumps({'version': VERSION, 'displays': results, 'findings': total}, indent=1, ensure_ascii=False))
    else:
        for r in results:
            state = 'OK' if not r['findings'] else 'FINDINGS'
            print('[{0}] {1:<16} {2:<14} theme={3} controls: {4}'.format(
                state, r['id'], r['route'], r['theme'], ' | '.join(r['controls'])))
            for f in r['findings']:
                print('       - ' + f)
        print('[SUMMARY] lcm_display_contract_check.py displays={0} findings={1}'.format(len(results), total))
    return 1 if total else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
