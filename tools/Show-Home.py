#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Show-Home.py
Purpose: ShowHome Standard Display (CRP-410): the master home page of all standard displays, grouped by subsystem and
         ordered by significance, with title, technical name, App, predecessor (Back target) and call-up; displays that
         need outside settings first open their caller page (failure analysis: the list of retained reports).
Path: LCM_Inventory/tools/Show-Home.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-381, operator live test 2026-12-20): Open on the home page opens the display in a new
tab; the home page stays (before, the display replaced the home tab).
ShortName: ShowHome
Implementation Choices (CRP-410):
  - Data: tools.db table standard_displays (lcm_display_registry.load: subsystem, Back URL), App catalog table
    app_constituents of proposals.db (App of a display = constituent whose repository/path is the renderer), retained
    failure-analysis reports (data/artifacts/failure-analysis/<id>/report.json; no table holds them).
  - Groups: one per subsystem, ordered by the lowest significance in the group; anchor id = subsystem name, the Back
    target of top-level displays (/home#<subsystem>). The home row itself is not listed.
  - Reads both databases read-only; writes only data/artifacts/SHOW_HOME.html (atomic replace).
  - Without --no-launch the display opens through Open-LcmStandardDisplay (port 9876, no file fallback).
  - Each subsystem group ends with a "Data design" row (CRP-411): it calls up the display data_design with
    ?subsystem=<name>. Its home number is <group>-0; it is not counted.
  - The top part (title, filters) stays frozen while the page scrolls, the column headers stick below it
    (operator live test 2026-12-18, RULE-DSP-004); Refresh comes from lcm-display-nav.js like on every display.
Implementation Choices (CRP-382 S4): live data. The page is written without rows; the revision adapter loads displays
  and reports from the daemon (/displays/data/home, data service view home = build_rows / load_snapshots) at load and
  on a change of tools.db, proposals.db or the report folder (LcmDisplayApply -> setData); filters keep their choice.
"""

import argparse
import datetime
import json
import os
import sqlite3
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling module also under -I
import lcm_display_registry as registry  # noqa: E402

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
TOOLS_DB = os.path.join(INVENTORY_ROOT, 'data', 'tools', 'tools.db')
PROPOSALS_DB = os.path.join(INVENTORY_ROOT, 'data', 'proposals', 'proposals.db')
SNAPSHOT_ROOT = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'failure-analysis')
OUT_PATH = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'SHOW_HOME.html')
VERSION = '10.8.3'

HELP = """ShowHome (Show-Home.py) v{0} - master home page of the standard displays (CRP-410)

USAGE:
  ShowHome [--no-launch] [--out <html>] [-h]

OPTIONS:
  --no-launch  write data/artifacts/SHOW_HOME.html only (the display renderer uses this)
  --out        output file (default LCM_Inventory/data/artifacts/SHOW_HOME.html)
  -h, --help   this help
""".format(VERSION)


def open_ro(path):
    return sqlite3.connect('file:' + path.replace('\\', '/') + '?mode=ro', uri=True)


def load_apps(path):
    """Map 'repo/path' (lower case) to App titles from app_constituents; empty when the catalog has none."""
    apps = {}
    if not os.path.exists(path):
        return apps
    conn = open_ro(path)
    try:
        titles = {(r, n): (a or t or '') for r, n, a, t in conn.execute('SELECT repo, number, app_id, title FROM apps')}
        for repo, number, rel in conn.execute('SELECT repo, number, path FROM app_constituents'):
            key = (str(repo) + '/' + str(rel or '')).replace('\\', '/').lower()
            apps.setdefault(key, []).append(str(titles.get((repo, number), 'App ' + str(number))))
    finally:
        conn.close()
    return apps


def load_snapshots(root):
    """Retained failure-analysis reports, newest first."""
    items = []
    if not os.path.isdir(root):
        return items
    for name in os.listdir(root):
        folder = os.path.join(root, name)
        if not os.path.isfile(os.path.join(folder, 'index.html')):
            continue
        created = datetime.datetime.fromtimestamp(os.path.getmtime(os.path.join(folder, 'index.html')))
        title = ''
        report = os.path.join(folder, 'report.json')
        if os.path.isfile(report):
            try:
                with open(report, encoding='utf-8') as fh:
                    doc = json.load(fh)
                if isinstance(doc, dict):
                    title = str(doc.get('title') or doc.get('anchor') or doc.get('scope') or '')
            except (OSError, ValueError):
                title = ''
        items.append({'id': name, 'created': created.strftime('%Y-%m-%d %H:%M:%S'), 'title': title})
    return sorted(items, key=lambda s: s['created'], reverse=True)


def build_rows(tools_db, proposals_db):
    conn = open_ro(tools_db)
    try:
        rows = registry.load(conn)
    finally:
        conn.close()
    apps = load_apps(proposals_db)
    by_id = {r['display_id']: r for r in rows}
    result = []
    for r in rows:
        if not r['listed']:
            continue
        parent = by_id.get(r['parent_display_id']) if r['parent_display_id'] else None
        result.append({
            'sig': r['number'], 'group': r['group_no'], 'id': r['display_id'], 'title': r['title'], 'macro': r['macro'] or '',
            'template': r['template'] or '', 'sub': r['subsystem'],
            'apps': apps.get((r['renderer_path'] or '').lower(), []),
            'route': r['routes'][0] if r['routes'] else None,
            'parent': parent['display_id'] if parent else None,
            'parent_title': parent['title'] if parent else None, 'parent_macro': parent['macro'] if parent else None,
            'back': r['back_url'], 'caller': r['caller_anchor'] if r['caller_display_id'] == registry.HOME_ID else None,
        })
    return result


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="lcm-display-id" content="home">
<title>LCM Home (LCM-Show: v__VERSION__)</title>
<link rel="stylesheet" href="/assets/standardtabledisplay.css">
<script src="/assets/lcm-display-freshness.js" defer></script>
<style>
  html { overflow: auto !important; height: auto !important; }
  body { overflow: visible !important; height: auto !important; max-height: none !important; }
  .container { height: auto !important; max-height: none !important; overflow: visible !important; }
  .frozen { position: sticky; top: 0; z-index: 60; background: var(--bg-primary); padding-bottom: 2px; }
  .frozen header { margin-bottom: 6px; }
  .group { scroll-margin-top: var(--frozen-h, 0px); }
  .table-container { overflow: visible !important; }
  #home-table-area thead, #home-table-area th { top: var(--frozen-h, 0px) !important; }
  .toolbar { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 10px; font-size: 12px; }
  .toolbar select { padding: 5px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg-primary); color: var(--text-primary); }
  .group { margin-bottom: 18px; }
  .group h2 { font-size: 15px; margin: 6px 0 6px; }
  .table-container { max-height: none !important; }
  #home-table-area table { min-width: 0 !important; }
  td { vertical-align: top !important; }
  .mono { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 12px; }
  .sig { font-weight: 700; text-align: right; width: 48px; }
  .title { font-weight: 700; }
  .title a, .title a:visited { color: var(--accent); }
  .callup a { display: inline-block; padding: 4px 10px; border-radius: 6px; border: 1px solid var(--accent); color: var(--accent); text-decoration: none; font-weight: 600; white-space: nowrap; }
  .callup a:hover { background: var(--accent); color: #fff; }
  .note { font-size: 11px; color: var(--text-secondary); margin-top: 3px; font-weight: 400; }
  .app { display: inline-block; padding: 1px 7px; border-radius: 10px; border: 1px solid var(--border); font-size: 11px; margin: 0 3px 3px 0; }
  tr.placeholder td { opacity: .6; font-style: italic; }
  .tree { font-family: Consolas, 'Cascadia Mono', monospace; font-size: 13px; line-height: 1.7; padding: 10px 16px; }
</style>
</head>
<body class="light-theme">
<div class="container" id="home-table-area">
  <div class="frozen" id="frozen">
  <header>
    <div>
      <h1>LCM Home <span id="count" style="font-size:12px"></span></h1>
      <div class="note">ShowHome &middot; display id <span class="mono">home</span> &middot; routes <span class="mono">/</span>, <span class="mono">/home</span> &middot; root of the display hierarchy &middot; generated __GENERATED__ &middot; Show-Home.py v__VERSION__</div>
    </div>
    <button class="btn-reset" onclick="window.LcmDisplay ? window.LcmDisplay.refresh() : location.reload()">Refresh</button>
    <button class="btn-reset" onclick="document.body.classList.toggle('light-theme');document.body.classList.toggle('dark-theme')">Theme</button>
  </header>
  <div class="toolbar">
    <label>Subsystem <select id="fsub" onchange="render()"><option value="">All subsystems</option></select></label>
    <label>App <select id="fapp" onchange="render()"><option value="">All Apps</option><option value="-">(no App)</option></select></label>
  </div>
  </div>
  <div id="groups"></div>
  <div id="snapshots" class="group">
    <h2>Failure Analysis - choose a retained report <span class="note">(caller page of ShowFailureAnalysis)</span></h2>
    <div class="table-container"><table>
      <thead><tr><th>Report</th><th>Title</th><th>Created</th><th>Call-up</th></tr></thead>
      <tbody id="snaprows"></tbody>
    </table></div>
  </div>
  <div class="group">
    <h2>Display hierarchy <span class="note">(Back leads one level up; top-level displays back to their subsystem group)</span></h2>
    <div class="table-container"><div class="tree" id="tree"></div></div>
  </div>
</div>
<script id="lcm-display-data" type="application/json">__DATA__</script>
<script>
  var data = JSON.parse(document.getElementById('lcm-display-data').textContent);
  var displays = [], byId = {}, subs = [], appNames = [];
  function esc(s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function fillSelect(id, keep, values) {
    var sel = document.getElementById(id), current = sel.value;
    while (sel.options.length > keep) sel.remove(keep);
    values.forEach(function (v) { var o = document.createElement('option'); o.value = v; o.textContent = v; sel.appendChild(o); });
    if (Array.prototype.some.call(sel.options, function (o) { return o.value === current; })) sel.value = current;
  }
  // CRP-382 S4: one entry point for the template data and the live data
  function setData(d) {
    data = d;
    displays = d.displays || [];
    byId = {};
    displays.forEach(function (x) { byId[x.id] = x; });
    subs = [];
    displays.forEach(function (x) { if (subs.indexOf(x.sub) < 0) subs.push(x.sub); });
    appNames = [];
    displays.forEach(function (x) { x.apps.forEach(function (a) { if (appNames.indexOf(a) < 0) appNames.push(a); }); });
    fillSelect('fsub', 1, subs);
    fillSelect('fapp', 2, appNames.slice().sort());
    renderSnapshots();
    renderTree();
    render();
  }
  function predecessor(d) {
    if (!d.parent_title) return 'Subsystem group ' + esc(d.sub) + ' <span class="note mono">(' + esc(d.back) + ')</span>';
    return esc(d.parent_title) + ' <span class="note mono">(' + esc(d.parent_macro || '') + ')</span>';
  }
  // CRP (2026-12-27): the display name opens what its call-up opens
  function nameLink(d) {
    if (d.caller) return '<a href="#' + esc(d.caller) + '">' + esc(d.title) + '</a>';
    if (d.route) return '<a href="' + esc(d.route) + '" target="_blank">' + esc(d.title) + '</a>';
    return esc(d.title);
  }
  function callup(d) {
    if (d.caller) return '<a href="#' + esc(d.caller) + '">Choose report</a><div class="note">needs a report first: opens the caller page</div>';
    if (d.route) return '<a href="' + esc(d.route) + '" target="_blank">Open</a><div class="note mono">' + esc(d.route) + '</div>';
    return '<span class="note">no route</span>';
  }
  function render() {
    var fsub = document.getElementById('fsub').value;
    var fapp = document.getElementById('fapp').value;
    var shown = 0;
    document.getElementById('groups').innerHTML = subs.filter(function (s) { return !fsub || s === fsub; }).map(function (s) {
      var rows = displays.filter(function (d) {
        return d.sub === s && (!fapp || (fapp === '-' ? d.apps.length === 0 : d.apps.indexOf(fapp) >= 0));
      });
      if (!rows.length) return '';
      shown += rows.length;
      return '<div class="group" id="' + esc(s) + '"><h2>' + esc(s) + ' <span class="note">subsystem &middot; ' + rows.length + ' display(s)</span></h2>' +
        '<div class="table-container"><table><thead><tr><th>Sig.</th><th>Display</th><th>Technical name</th><th>App</th><th>Predecessor (Back goes to)</th><th>Call-up</th></tr></thead><tbody>' +
        rows.map(function (d) {
          return '<tr><td class="sig">' + d.sig + '</td><td><div class="title">' + nameLink(d) + '</div></td>' +
            '<td class="mono">' + esc(d.macro) + '<div class="note">id ' + esc(d.id) + ' &middot; ' + esc(d.template) + '</div></td>' +
            '<td>' + (d.apps.length ? d.apps.map(function (a) { return '<span class="app">' + esc(a) + '</span>'; }).join('') : '<span class="note">-</span>') + '</td>' +
            '<td>' + predecessor(d) + '</td><td class="callup">' + callup(d) + '</td></tr>';
        }).join('') +
        '<tr><td class="sig">' + displays.filter(function (d) { return d.sub === s; })[0].group + '-0' + '</td><td><div class="title"><a href="/data_design?subsystem=' + encodeURIComponent(s) + '&view=tables" target="_blank">Data design</a></div></td>' +
        '<td class="mono">ShowDataDesign<div class="note">data design documents of ' + esc(s) + '</div></td><td><span class="note">-</span></td>' +
        '<td>Subsystem group ' + esc(s) + '</td><td class="callup"><a href="/data_design?subsystem=' + encodeURIComponent(s) + '&view=tables" target="_blank">Tables</a> ' +
        '<a href="/data_design?subsystem=' + encodeURIComponent(s) + '&view=docs" target="_blank">Documents</a></td></tr>' +
        '</tbody></table></div></div>';
    }).join('');
    document.getElementById('count').textContent = shown + ' / ' + displays.length + ' displays';
  }
  function renderSnapshots() {
  document.getElementById('snaprows').innerHTML = (data.snapshots || []).length ? data.snapshots.map(function (s) {
    return '<tr><td class="mono">' + esc(s.id) + '</td><td>' + esc(s.title || '-') + '</td><td class="mono">' + esc(s.created) + '</td>' +
      '<td class="callup"><a href="/failure-analysis/' + esc(s.id) + '/index.html" target="_blank">Open</a></td></tr>';
  }).join('') : '<tr><td colspan="4" class="note">No retained report. Run AnalyzeFailures first.</td></tr>';
  }
  function branch(parentId, sub, depth) {
    return displays.filter(function (d) {
      return parentId ? d.parent === parentId : (!d.parent && d.sub === sub);
    }).map(function (d) {
      return '<div style="padding-left:' + (depth * 28) + 'px">&#9492;&#9472; ' + d.sig + ' ' + esc(d.title) + ' <span class="note">(' + esc(d.macro) + ')</span></div>' + branch(d.id, sub, depth + 1);
    }).join('');
  }
  function renderTree() {
  document.getElementById('tree').innerHTML = '<div><strong>LCM Home (ShowHome)</strong></div>' + subs.map(function (s) {
    return '<div style="padding-left:28px">&#9500;&#9472; <strong>' + esc(s) + '</strong> <span class="note">(subsystem group)</span></div>' + branch(null, s, 2);
  }).join('');
  }
  function frozenHeight() {
    document.documentElement.style.setProperty('--frozen-h', document.getElementById('frozen').offsetHeight + 'px');
  }
  frozenHeight();
  window.addEventListener('resize', frozenHeight);
  if (window.ResizeObserver) new ResizeObserver(frozenHeight).observe(document.getElementById('frozen'));
  var hashPending = !!location.hash;
  function scrollToHash() {
    if (!hashPending) return;
    var t = document.getElementById(decodeURIComponent(location.hash.slice(1)));
    if (t) { t.scrollIntoView(); hashPending = false; }
  }
  setData(data);
  scrollToHash();
  // CRP-382 S4: live data; the revision adapter (lcm-display-freshness.js) hands over the data service payload
  window.LcmDisplayApply = function (html) {
    var node = new DOMParser().parseFromString(html, 'text/html').querySelector('script#lcm-display-data');
    var payload = node ? JSON.parse(node.textContent) : {};
    if (!payload.home || !Array.isArray(payload.home.displays)) throw new Error('Home payload is malformed.');
    setData(payload.home);
    scrollToHash();
  };
</script>
</body>
</html>
"""


def render_page(rows, snapshots):
    data = json.dumps({'displays': rows, 'snapshots': snapshots}, ensure_ascii=False).replace('<', '\\u003c')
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
    module = os.path.join(INVENTORY_ROOT, 'modules', 'LcmStandardDisplay.psm1')
    command = "Import-Module -Name '{0}'; Open-LcmStandardDisplay -DisplayId home".format(module.replace("'", "''"))
    return subprocess.call(['pwsh.exe', '-NoProfile', '-Command', command])


def main(argv):
    if any(a in ('-h', '-?', '--help', '/?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--no-launch', action='store_true')
    parser.add_argument('--out', default=OUT_PATH)
    args = parser.parse_args(argv)
    rows = build_rows(os.environ.get('LCM_TOOLS_DB_PATH') or TOOLS_DB, PROPOSALS_DB)
    snapshots = load_snapshots(SNAPSHOT_ROOT)
    write_atomic(args.out, render_page([], []))  # CRP-382 S4: data-free template, rows come from the data service
    print('[SUMMARY] Show-Home.py v{0} displays={1} subsystems={2} reports={3} -> {4}'.format(
        VERSION, len(rows), len({r['sub'] for r in rows}), len(snapshots), args.out))
    if args.no_launch:
        return 0
    return open_display()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
