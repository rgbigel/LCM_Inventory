#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Show-LiveReview.py
Purpose: ShowLiveReview Standard Display (CRP-419, CRP-386 option B): the guided operator live review on a page served on
         port 9876; shows the latest run of each item with its steps and records the operator's answers.
Path: LCM_Inventory/tools/Show-LiveReview.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-19 00:00:00
ShortName: ShowLiveReview
Implementation Choices (CRP-419):
  - Live data (RULE-DSP-017): the page is written without data; the revision adapter loads the runs from the daemon
    (/displays/data/live_review, data service view live_review over the tables of tools/lcm_live_review.py).
  - Answers are written only by tools/lcm_live_review.py (launcher DoT/lcmlivereview.cmd), started synchronously
    through the daemon (/api/action); the page reloads its data after the write has completed (read-after-write) and
    shows "writing" meanwhile. Item ids are checked against CRP-nnn / BUG-nnn, results and dispositions are fixed
    words, note text travels Base64-encoded (--note-b64), so no page text reaches the command line as such.
  - Without --no-launch the display opens through Open-LcmStandardDisplay (port 9876, no file fallback).
Caveats: the operator answers each step; the page records only what was clicked (never "passed" on its own).
"""

import argparse
import datetime
import json
import os
import subprocess
import sys

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
OUT_PATH = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'SHOW_LIVE_REVIEW.html')
VERSION = '10.8.0'

HELP = """ShowLiveReview (Show-LiveReview.py) v{0} - guided operator live review (CRP-419)

USAGE:
  ShowLiveReview [--no-launch] [--out <html>] [-h]

OPTIONS:
  --no-launch  write data/artifacts/SHOW_LIVE_REVIEW.html only (the display renderer uses this)
  --out        output file (default LCM_Inventory/data/artifacts/SHOW_LIVE_REVIEW.html)
  -h, --help   this help
""".format(VERSION)

PAGE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="lcm-display-id" content="live_review">
<title>LCM Live Review (LCM-Show: v__VERSION__)</title>
<link rel="stylesheet" href="/assets/standardtabledisplay.css">
<script src="/assets/lcm-display-freshness.js" defer></script>
<style>
  .lr-toolbar { flex: 0 0 auto; display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 8px; font-size: 12px; }
  .lr-toolbar select, .lr-toolbar input { padding: 6px 8px; border-radius: 6px; border: 1px solid var(--border);
    background: var(--bg-primary); color: var(--text-primary); }
  .lr-toolbar input { width: 170px; }
  .lr-btn { padding: 5px 10px; border-radius: 6px; border: 1px solid var(--border); background: var(--bg-secondary);
    color: var(--text-primary); cursor: pointer; font-weight: 600; font-size: 12px; white-space: nowrap; }
  .lr-btn:disabled { opacity: .5; cursor: wait; }
  .lr-pass { border-color: var(--accent-green, #2d764d); }
  .lr-fail { border-color: #a53d36; }
  #lr-msg { font-family: Consolas, 'Cascadia Mono', monospace; }
  #lr-msg.err { color: #a53d36; font-weight: 600; }
  .res { display: inline-block; padding: 1px 8px; border-radius: 10px; font-size: 11px; font-weight: 700; border: 1px solid var(--border); }
  .res-passed { color: #2d764d; } .res-failed { color: #a53d36; } .res-skipped { color: #9a6510; }
  td { vertical-align: top !important; }
  td.answer { min-width: 330px; }
  td.answer input { width: 100%; box-sizing: border-box; margin-bottom: 4px; padding: 4px 6px; border-radius: 5px;
    border: 1px solid var(--border); background: var(--bg-primary); color: var(--text-primary); }
  .note { font-size: 11px; color: var(--text-secondary); }
</style>
</head>
<body class="light-theme">
<div class="container">
  <header>
    <div>
      <h1>LCM Live Review <span id="lr-state" class="res"></span></h1>
      <div class="note">Guided operator live review (CRP-386, CRP-419): run each step in your own environment and answer it
        here; answers are recorded by lcm_live_review.py in proposals.db &middot; generated __GENERATED__ &middot;
        Show-LiveReview.py v__VERSION__</div>
    </div>
    <button class="btn-reset" onclick="document.body.classList.toggle('light-theme'); document.body.classList.toggle('dark-theme')">Theme</button>
  </header>
  <div class="lr-toolbar">
    <label>Item <select id="lr-run" onchange="render()"></select></label>
    <button class="lr-btn" id="lr-render" onclick="writeWalkthrough()" title="Write the run into the Walkthrough section Operator Live Test">Write to Walkthrough</button>
    <span style="flex:1"></span>
    <input id="lr-item" placeholder="CRP-nnn or BUG-nnn" title="Item whose Specification has a Live Test table">
    <button class="lr-btn" onclick="startRun()" title="Start a new run from the Live Test table of the Specification">Start run</button>
  </div>
  <div class="note" id="lr-msg">Ready.</div>
  <div class="table-container">
    <table id="lr-table">
      <thead><tr><th>#</th><th>Action</th><th>Expected</th><th>Gate 0</th><th>Result</th><th>Note</th><th>Answer</th></tr></thead>
      <tbody id="lr-rows"></tbody>
    </table>
  </div>
</div>
<script id="lcm-display-data" type="application/json">__DATA__</script>
<script>
  var LAUNCHER = 'LCM_Inventory\\DoT\\lcmlivereview.cmd';
  var ITEM_RE = /^(CRP|BUG)-\d+$/i;
  var data = JSON.parse(document.getElementById('lcm-display-data').textContent);
  var runs = [];
  var busy = false;
  function esc(s) { return String(s == null ? '' : s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
  function setMsg(text, isError) {
    var el = document.getElementById('lr-msg');
    el.textContent = text;
    el.className = 'note' + (isError ? ' err' : '');
  }
  function fillRuns() {
    var sel = document.getElementById('lr-run'), current = sel.value;
    sel.innerHTML = '';
    runs.forEach(function (r) {
      var done = r.steps.filter(function (s) { return s.result !== 'pending'; }).length;
      var o = document.createElement('option');
      o.value = r.crp_id;
      o.textContent = r.crp_id + ' \u00b7 ' + r.state + ' \u00b7 ' + done + '/' + r.steps.length + ' answered \u00b7 run ' + r.run_id;
      sel.appendChild(o);
    });
    var pick = runs.some(function (r) { return r.crp_id === current; }) ? current : '';
    if (!pick) {
      var open = runs.filter(function (r) { return r.state === 'open' || r.state === 'failed'; })[0];
      pick = open ? open.crp_id : (runs[0] ? runs[0].crp_id : '');
    }
    sel.value = pick;
  }
  function currentRun() {
    var id = document.getElementById('lr-run').value;
    return runs.filter(function (r) { return r.crp_id === id; })[0] || null;
  }
  function render() {
    var run = currentRun();
    var state = document.getElementById('lr-state');
    state.textContent = run ? run.crp_id + ' ' + run.state : 'no run';
    state.className = 'res res-' + (run ? (run.state === 'passed' || run.state === 'dispositioned' ? 'passed' : run.state === 'failed' ? 'failed' : 'skipped') : 'skipped');
    var rows = run ? run.steps : [];
    document.getElementById('lr-rows').innerHTML = rows.length ? rows.map(function (s) {
      var res = '<span class="res res-' + esc(s.result) + '">' + esc(s.result) + (s.disposition ? ' (' + esc(s.disposition) + ')' : '') + '</span>' +
        (s.recorded_at ? '<div class="note">' + esc(s.recorded_at) + '</div>' : '');
      var answer = '<input id="note-' + s.step_no + '" placeholder="note (optional)">' +
        '<button class="lr-btn lr-pass" onclick="answer(' + s.step_no + ', \'passed\')">Passed</button> ' +
        '<button class="lr-btn lr-fail" onclick="answer(' + s.step_no + ', \'failed\')">Failed</button> ' +
        '<button class="lr-btn" onclick="answer(' + s.step_no + ', \'skipped\')">Skipped</button>';
      if (s.result === 'failed' && !s.disposition) {
        answer += '<div style="margin-top:4px">Disposition: ' +
          '<button class="lr-btn" onclick="dispose(' + s.step_no + ', \'continue\')">Continue</button> ' +
          '<button class="lr-btn" onclick="dispose(' + s.step_no + ', \'fix_now\')">Fix now</button> ' +
          '<button class="lr-btn" onclick="dispose(' + s.step_no + ', \'defer\')">Defer</button></div>';
      }
      return '<tr><td class="mono">' + s.step_no + '</td><td>' + esc(s.action) + '</td><td>' + esc(s.expected) + '</td>' +
        '<td class="note">' + esc(s.gate0_clause || '') + '</td><td>' + res + '</td><td class="note">' + esc(s.note || '') + '</td>' +
        '<td class="answer">' + answer + '</td></tr>';
    }).join('') : '<tr><td colspan="7" class="note">No live review run. Start one for an item whose Specification has a Live Test table.</td></tr>';
    setBusy(busy);
  }
  function setBusy(on) {
    busy = on;
    Array.prototype.forEach.call(document.querySelectorAll('.lr-btn'), function (b) { b.disabled = on; });
  }
  function b64(text) {
    var bytes = new TextEncoder().encode(text), bin = '';
    for (var i = 0; i < bytes.length; i++) bin += String.fromCharCode(bytes[i]);
    return btoa(bin);
  }
  function noteArg(step) {
    var el = document.getElementById('note-' + step);
    var text = el ? el.value.trim() : '';
    return text ? ' --note-b64 ' + b64(text) : '';
  }
  // Read-after-write (RULE-DSP-017): the tool runs synchronously, then the page reloads its data.
  function runTool(args, label) {
    if (busy) return;
    setBusy(true);
    setMsg(label + ': writing ...');
    fetch('/api/action', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ action: 'DO', target: 'live review', command: LAUNCHER + ' ' + args,
        options: { sync: true, timeoutMs: 60000 }, caller: 'LiveReview' })
    }).then(function (res) { return res.json(); }).then(function (res) {
      if (res.error || res.status === 'ERROR') throw new Error(res.error || (res.stderr || res.stdout || 'failed').trim());
      var lines = String(res.stdout || '').trim().split(/\r?\n/);
      setMsg(label + ': ' + lines[lines.length - 1]);
      setBusy(false);
      if (window.LcmDisplay && typeof window.LcmDisplay.refresh === 'function') return window.LcmDisplay.refresh();
    }).catch(function (err) {
      setBusy(false);
      setMsg(label + ' failed (data unchanged or stale; check the item): ' + (err.message || err), true);
    });
  }
  function itemOfRun() {
    var run = currentRun();
    return run && ITEM_RE.test(run.crp_id) ? run.crp_id : '';
  }
  function answer(step, result) {
    var item = itemOfRun();
    if (!item) return setMsg('No run selected.', true);
    runTool('record ' + item + ' ' + Number(step) + ' ' + result + noteArg(step), item + ' step ' + step + ' ' + result);
  }
  function dispose(step, disposition) {
    var item = itemOfRun();
    if (!item) return setMsg('No run selected.', true);
    runTool('dispose ' + item + ' ' + Number(step) + ' ' + disposition + noteArg(step), item + ' step ' + step + ' ' + disposition);
  }
  function startRun() {
    var item = document.getElementById('lr-item').value.trim().toUpperCase();
    if (!ITEM_RE.test(item)) return setMsg('Item id must be CRP-nnn or BUG-nnn.', true);
    document.getElementById('lr-run').value = item;
    runTool('start ' + item, item + ' start');
  }
  function writeWalkthrough() {
    var item = itemOfRun();
    if (!item) return setMsg('No run selected.', true);
    runTool('render ' + item, item + ' Walkthrough');
  }
  function setData(d) {
    runs = (d && d.runs) || [];
    fillRuns();
    render();
  }
  setData(data);
  // CRP-419: live data; the revision adapter (lcm-display-freshness.js) hands over the data service payload
  window.LcmDisplayApply = function (html) {
    var node = new DOMParser().parseFromString(html, 'text/html').querySelector('script#lcm-display-data');
    var payload = node ? JSON.parse(node.textContent) : {};
    if (!payload.live_review || !Array.isArray(payload.live_review.runs)) throw new Error('Live review payload is malformed.');
    setData(payload.live_review);
  };
</script>
</body>
</html>
"""


def render_page():
    page = PAGE.replace('__DATA__', json.dumps({'runs': []}))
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
    command = "Import-Module -Name '{0}'; Open-LcmStandardDisplay -DisplayId live_review".format(module.replace("'", "''"))
    return subprocess.call(['pwsh.exe', '-NoProfile', '-Command', command])


def main(argv):
    if any(a in ('-h', '-?', '--help', '/?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--no-launch', action='store_true')
    parser.add_argument('--out', default=OUT_PATH)
    args = parser.parse_args(argv)
    write_atomic(args.out, render_page())
    print('[SUMMARY] Show-LiveReview.py v{0} data=live -> {1}'.format(VERSION, args.out))
    if args.no_launch:
        return 0
    return open_display()


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
