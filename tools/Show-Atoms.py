#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Show-Atoms.py
Purpose: ShowAtoms Standard Display (CRP-363 T3): one row per atom of the tool store (tools.db view v_atoms) with
         elevation, owning tool and its level as text, intent keys, permitted callers, the callers found by the
         call scan (table atom_calls) and open consistency conflicts. Served on port 9876 (display id atoms).
Path: LCM_Inventory/tools/Show-Atoms.py
Authors: Rolf, Claude
Version: 10.8.1
Date: 2026-12-25 00:00:00
ShortName: ShowAtoms
Implementation Choices (CRP-363 T3):
  - Reads tools.db read-only (mode=ro); writes only data/artifacts/SHOW_ATOMS.html (atomic replace).
  - Conflicts are the CRP-427 rules applied to the stored data: an elevated atom no eligible tool lists, and a
    scanned call of an elevated atom by a tool that is not eligible (tools.admin no) or does not list it.
  - Without --no-launch the display opens through Open-LcmStandardDisplay (port 9876, no file fallback).
Implementation Choices (CRP-382 S4): live data. The page is written without rows; the revision adapter loads them from
  the daemon (/displays/data/atoms, data service view atoms = load_atoms) at load and when tools.db changes
  (LcmDisplayApply). The renderer runs only on a format change; its summary line still counts the rows.
Caveats: the callers are those found by the call scan of the last store write (tools/lcm_atom_calls.py).
"""

import argparse
import datetime
import json
import os
import sqlite3
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
DB_PATH = os.path.join(INVENTORY_ROOT, 'data', 'tools', 'tools.db')
OUT_PATH = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'SHOW_ATOMS.html')
VERSION = '10.8.1'
LEVEL_TEXT = {0: 'no', 1: 'yes'}

HELP = """ShowAtoms (Show-Atoms.py) v{0} - atoms of the tool store (CRP-363)

USAGE:
  ShowAtoms [--no-launch] [--db <tools.db>] [--out <html>] [-h]

OPTIONS:
  --no-launch  write data/artifacts/SHOW_ATOMS.html only (the display renderer uses this)
  --db         tools.db to read (read-only; default LCM_Inventory/data/tools/tools.db)
  --out        output file (default LCM_Inventory/data/artifacts/SHOW_ATOMS.html)
  -h, --help   this help
""".format(VERSION)


def load_atoms(db_path):
    """Return the display rows: one per active atom with callers and conflicts."""
    conn = sqlite3.connect('file:' + db_path.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        levels = {tid: int(adm or 0) for tid, adm in conn.execute('SELECT id, admin FROM tools')}
        paths = {tid: rel for tid, rel in conn.execute('SELECT id, relative_path FROM tools')}
        permitted = {}
        for tool_id, atom_id in conn.execute(
                "SELECT t.id, i.atom_id FROM tool_atom_permissions p "
                "JOIN tool_intents i ON lower(i.intent_key) = lower(p.intent_key) "
                "JOIN tools t ON lower(replace(t.relative_path, char(92), '/')) = "
                "lower(replace(p.tool_relative_path, char(92), '/')) WHERE i.atom_id IS NOT NULL"):
            permitted.setdefault(atom_id, set()).add(tool_id)
        calls = {}
        for caller_id, atom_id, source_path, line in conn.execute(
                'SELECT caller_tool_id, atom_id, source_path, source_line FROM atom_calls ORDER BY source_path, source_line'):
            calls.setdefault(atom_id, []).append((caller_id, source_path, line))
        rows = []
        for (atom_id, script, entry, elevated, switch, runtime, owner, level, level_text, keys) in conn.execute(
                'SELECT atom_id, script_path, entry_point, elevated, required_switch, runtime_key, owning_tool, '
                'tool_level, tool_level_text, intent_keys FROM v_atoms WHERE archived_at IS NULL ORDER BY script_path'):
            conflicts = []
            if elevated == 1 and not any(levels.get(t) == 1 for t in permitted.get(atom_id, set())):
                conflicts.append('elevated atom, no eligible tool lists it')
            callers = []
            for caller_id, source_path, line in calls.get(atom_id, []):
                caller_level = levels.get(caller_id, 0)
                callers.append({'tool': paths.get(caller_id, '?'), 'level': LEVEL_TEXT.get(caller_level, 'no'),
                                'line': line})
                if elevated == 1 and not (caller_level == 1 and caller_id in permitted.get(atom_id, set())):
                    conflicts.append('{0} (admin {1}) calls it, line {2}'.format(
                        source_path, LEVEL_TEXT.get(caller_level, 'no'), line))
            rows.append({
                'atom_id': atom_id,
                'script': script,
                'entry_point': entry or '',
                'elevated': elevated == 1,
                'required_switch': switch or '',
                'runtime': runtime or '',
                'owner': owner or '',
                'repository': (owner or script or '').replace('\\', '/').split('/', 1)[0],
                'level': int(level or 0),
                'level_text': level_text or 'no',
                'intent_keys': keys or '',
                'permitted': sorted(paths.get(t, '?') for t in permitted.get(atom_id, set())),
                'callers': callers,
                'conflicts': conflicts,
            })
    finally:
        conn.close()
    return rows


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="lcm-display-id" content="atoms">
<title>LCM Atoms Explorer</title>
<link rel="stylesheet" href="/assets/standardtabledisplay.css">
<script src="/assets/lcm-display-freshness.js" defer></script>
<style>
  .atoms-toolbar { flex: 0 0 auto; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; }
  .atoms-toolbar input[type=text] { flex: 1 1 260px; padding: 7px 10px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--bg-primary); color: var(--text-primary); }
  .atoms-toolbar select, .atoms-toolbar label { font-size: 12px; color: var(--text-primary); }
  .atoms-toolbar select { padding: 6px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg-primary); }
  td.mono { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 12px; }
  .lvl { white-space: nowrap; display: inline-block; padding: 1px 7px; border-radius: 10px; font-size: 11px; font-weight: 700; border: 1px solid var(--border); }
  .lvl-yes { color: #f85149; border-color: rgba(248,81,73,.5); }
  .lvl-no { color: #3fb950; border-color: rgba(63,185,80,.5); }
  .conflict { color: #f85149; font-weight: 600; }
  .caller { white-space: nowrap; }
  td ul { margin: 0; padding-left: 14px; }
  #atoms-table td { vertical-align: top; }
  #atoms-table td.list { min-width: 340px; word-break: normal; overflow-wrap: normal; }
  #atoms-table td.keys { min-width: 200px; word-break: normal; overflow-wrap: anywhere; }
  #atoms-table td.path { min-width: 260px; word-break: normal; overflow-wrap: anywhere; }
</style>
</head>
<body class="light-theme">
<div class="container">
  <header>
    <div>
      <h1>LCM Atoms Explorer <span id="atom-count" class="lvl"></span></h1>
      <div style="font-size:12px;color:var(--text-secondary)">tools.db: atoms, atom_permissions, atom_calls (CRP-363) &middot; generated __GENERATED__ &middot; Show-Atoms.py v__VERSION__</div>
    </div>
    <button class="btn-reset" onclick="document.body.classList.toggle('light-theme'); document.body.classList.toggle('dark-theme')">Theme</button>
  </header>
  <div class="atoms-toolbar">
    <input type="text" id="q" placeholder="Search script, owning tool, intent keys, callers (!term negates)" oninput="render()">
    <select id="repo" onchange="render()"><option value="">All repositories</option></select>
    <select id="level" onchange="render()"><option value="">Admin: all</option><option>yes</option><option>no</option></select>
    <label><input type="checkbox" id="elev" onchange="render()"> elevated only</label>
    <label><input type="checkbox" id="conf" onchange="render()"> conflicts only</label>
    <label><input type="checkbox" id="called" onchange="render()"> called only</label>
  </div>
  <div class="table-container">
    <table id="atoms-table">
      <thead><tr>
        <th>Atom</th><th>Script</th><th>Owning tool</th><th>Level</th><th>Elevated</th><th>Required switch</th>
        <th>Intent keys</th><th>Permitted callers</th><th>Callers (scan)</th><th>Conflicts</th>
      </tr></thead>
      <tbody id="rows"></tbody>
    </table>
  </div>
</div>
<script id="lcm-display-data" type="application/json">__DATA__</script>
<script>
  var atoms = JSON.parse(document.getElementById('lcm-display-data').textContent);
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;'); }
  function matches(text, query) {
    var tokens = query.toLowerCase().split(/\\s+/).filter(Boolean);
    for (var i = 0; i < tokens.length; i++) {
      var neg = tokens[i].charAt(0) === '!';
      var t = neg ? tokens[i].slice(1) : tokens[i];
      if (!t) continue;
      var hit = text.indexOf(t) >= 0;
      if (neg === hit) return false;
    }
    return true;
  }
  function initRepos() {
    var seen = {};
    atoms.forEach(function (a) { seen[a.repository] = true; });
    var sel = document.getElementById('repo');
    var current = sel.value;
    while (sel.options.length > 1) sel.remove(1);
    Object.keys(seen).sort().forEach(function (r) { var o = document.createElement('option'); o.value = r; o.textContent = r; sel.appendChild(o); });
    if (current && seen[current]) sel.value = current;
  }
  initRepos();
  (function initAnchor() {
    var anchor = (location.search.match(/[?&]atom=(\\d+)/) || [])[1];
    if (anchor) { document.getElementById('q').value = 'atom:' + anchor; }
  })();
  function render() {
    var q = document.getElementById('q').value.trim();
    var repo = document.getElementById('repo').value;
    var level = document.getElementById('level').value;
    var elev = document.getElementById('elev').checked;
    var conf = document.getElementById('conf').checked;
    var called = document.getElementById('called').checked;
    var html = [];
    var shown = 0;
    atoms.forEach(function (a) {
      var hay = ('atom:' + a.atom_id + ' ' + a.script + ' ' + a.owner + ' ' + a.intent_keys + ' ' + a.permitted.join(' ') + ' ' +
                 a.callers.map(function (c) { return c.tool; }).join(' ')).toLowerCase();
      if (q && !matches(hay, q)) return;
      if (repo && a.repository !== repo) return;
      if (level && a.level_text !== level) return;
      if (elev && !a.elevated) return;
      if (conf && a.conflicts.length === 0) return;
      if (called && a.callers.length === 0) return;
      shown++;
      html.push('<tr id="atom-' + a.atom_id + '">' +
        '<td class="mono">' + a.atom_id + '</td>' +
        '<td class="mono path">' + esc(a.script) + (a.entry_point ? ' :: ' + esc(a.entry_point) : '') + '</td>' +
        '<td class="mono path">' + esc(a.owner) + '</td>' +
        '<td><span class="lvl lvl-' + a.level_text + '">' + a.level + ' ' + a.level_text + '</span></td>' +
        '<td>' + (a.elevated ? '<span class="conflict">yes</span>' : 'no') + '</td>' +
        '<td class="mono">' + esc(a.required_switch || '-') + '</td>' +
        '<td class="mono keys">' + esc(a.intent_keys || '-') + '</td>' +
        '<td class="mono">' + (a.permitted.length ? esc(a.permitted.join(', ')) : '-') + '</td>' +
        '<td class="mono list">' + (a.callers.length ? '<ul>' + a.callers.map(function (c) {
            return '<li class="caller">' + esc(c.tool) + ' (' + c.level + ', line ' + c.line + ')</li>'; }).join('') + '</ul>' : '-') + '</td>' +
        '<td class="list">' + (a.conflicts.length ? '<ul>' + a.conflicts.map(function (c) { return '<li class="conflict">' + esc(c) + '</li>'; }).join('') + '</ul>' : '-') + '</td>' +
        '</tr>');
    });
    document.getElementById('rows').innerHTML = html.join('');
    document.getElementById('atom-count').textContent = shown + ' / ' + atoms.length + ' atoms';
  }
  render();
  // CRP-382 S4: live data; the revision adapter (lcm-display-freshness.js) hands over the data service payload
  window.LcmDisplayApply = function (html) {
    var node = new DOMParser().parseFromString(html, 'text/html').querySelector('script#lcm-display-data');
    var payload = node ? JSON.parse(node.textContent) : {};
    if (!Array.isArray(payload.atoms)) throw new Error('Atoms payload is malformed.');
    atoms = payload.atoms;
    initRepos();
    render();
  };
</script>
</body>
</html>
"""


def render_page(rows):
    data = json.dumps(rows, ensure_ascii=False).replace('<', '\\u003c')
    page = PAGE.replace('__DATA__', data)
    page = page.replace('__GENERATED__', datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'))
    return page.replace('__VERSION__', VERSION)


def write_atomic(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(text)
    os.replace(tmp, path)


def open_display():
    """Open through the port 9876 daemon (Open-LcmStandardDisplay); no file fallback."""
    module = os.path.join(INVENTORY_ROOT, 'modules', 'LcmStandardDisplay.psm1')
    command = "Import-Module -Name '{0}'; Open-LcmStandardDisplay -DisplayId atoms".format(module.replace("'", "''"))
    return subprocess.call(['pwsh.exe', '-NoProfile', '-Command', command])


def main(argv):
    if any(a in ('-h', '-?', '--help', '/?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--no-launch', action='store_true')
    parser.add_argument('--db', default=DB_PATH)
    parser.add_argument('--out', default=OUT_PATH)
    args = parser.parse_args(argv)
    rows = load_atoms(args.db)
    write_atomic(args.out, render_page([]))  # CRP-382 S4: data-free template, rows come from the data service
    conflicts = sum(1 for r in rows if r['conflicts'])
    print('[SUMMARY] Show-Atoms.py v{0} atoms={1} elevated={2} called={3} with_conflicts={4} -> {5}'.format(
        VERSION, len(rows), sum(1 for r in rows if r['elevated']), sum(1 for r in rows if r['callers']), conflicts,
        args.out))
    if args.no_launch:
        return 0
    return open_display()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
