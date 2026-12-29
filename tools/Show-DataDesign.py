#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/Show-DataDesign.py
Purpose: ShowDataDesign Standard Display (CRP-411): per subsystem the live schema of its databases
         (data/**/*.db) as a drill-down tree along the foreign keys (table, sub-tables, column definitions)
         with the descriptions of tools.db schema_descriptions, and its data design documents,
         reached from the "Data design" row of its ShowHome group.
Path: LCM_Inventory/tools/Show-DataDesign.py
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-26 00:00:00
ShortName: ShowDataDesign
Implementation Choices (CRP-411):
  - One registered display (data_design) with the parameters ?subsystem=<name> (without it, all subsystems) and
    ?view=tables (the schema trees) or ?view=docs (the documents, opened); without view, both.
  - Databases are opened read-only; schema and row counts are those at generation time.
  - A repository <Name>_Inventory other than LCM_Inventory belongs to subsystem <Name>.
  - Writes only data/artifacts/SHOW_DATA_DESIGN.html (atomic replace).
"""

import argparse
import datetime
import glob
import html
import os
import re
import sqlite3
import subprocess
import sys
import urllib.request

sys.stdout.reconfigure(encoding='utf-8')

INVENTORY_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
GIT_ROOT = os.path.dirname(INVENTORY_ROOT)
OUT_PATH = os.path.join(INVENTORY_ROOT, 'data', 'artifacts', 'SHOW_DATA_DESIGN.html')
VERSION = '10.8.0'

HELP = """ShowDataDesign (Show-DataDesign.py) v{0} - data design per subsystem (CRP-411)

USAGE:
  ShowDataDesign [--no-launch] [--out <html>] [--root <git root>] [-h]

OPTIONS:
  --no-launch  write data/artifacts/SHOW_DATA_DESIGN.html only (the display renderer uses this)
  --out        output file
  --root       git root to scan (default: the workspace of this tool)
  -h, --help   this help
""".format(VERSION)


def subsystem_of(repo):
    if repo != 'LCM_Inventory' and repo.endswith('_Inventory'):
        return repo[:-len('_Inventory')]
    return repo


def collect(root):
    """Map subsystem -> list of (repository-relative path, text) of its data design documents."""
    found = {}
    for path in sorted(glob.glob(os.path.join(root, '*', 'docs', 'DataDesign*.md'))):
        rel = os.path.relpath(path, root).replace('\\', '/')
        with open(path, encoding='utf-8-sig') as fh:
            found.setdefault(subsystem_of(rel.split('/', 1)[0]), []).append((rel, fh.read()))
    return found


def read_descriptions(root):
    """(table, column) -> description, from tools.db; empty when the store or the table is missing."""
    path = os.path.join(root, 'LCM_Inventory', 'data', 'tools', 'tools.db')
    if not os.path.exists(path):
        return {}
    con = sqlite3.connect('file:' + urllib.request.pathname2url(os.path.abspath(path)) + '?mode=ro', uri=True)
    try:
        return {(r[0], r[1]): r[2] for r in con.execute(
            'SELECT table_name, column_name, description FROM schema_descriptions')}
    except sqlite3.Error:
        return {}
    finally:
        con.close()


def read_schema(path):
    """Tables of one SQLite database, read-only: list of (name, row count, column rows, parent tables)."""
    uri = 'file:' + urllib.request.pathname2url(os.path.abspath(path)) + '?mode=ro'
    con = sqlite3.connect(uri, uri=True)
    try:
        tables = []
        for (name,) in con.execute("SELECT name FROM sqlite_master WHERE type='table' "
                                   "AND name NOT LIKE 'sqlite_%' ORDER BY name").fetchall():
            quoted = '"' + name.replace('"', '""') + '"'
            columns = con.execute('PRAGMA table_info({0})'.format(quoted)).fetchall()
            count = con.execute('SELECT COUNT(*) FROM {0}'.format(quoted)).fetchone()[0]
            keys = con.execute('PRAGMA foreign_key_list({0})'.format(quoted)).fetchall()
            refs = {k[3]: '{0}.{1}'.format(k[2], k[4]) for k in keys}
            parents = sorted({k[2] for k in keys} - {name})
            tables.append((name, count, [(c[1], c[2], 'yes' if c[5] else '', 'yes' if c[3] else '',
                                          refs.get(c[1], '')) for c in columns], parents))
        return tables
    finally:
        con.close()


def collect_databases(root):
    """Map subsystem -> list of (repository-relative path, tables or error text) of its databases."""
    found = {}
    for path in sorted(glob.glob(os.path.join(root, '*', 'data', '**', '*.db'), recursive=True)):
        rel = os.path.relpath(path, root).replace('\\', '/')
        try:
            schema = read_schema(path)
        except sqlite3.Error as exc:
            schema = str(exc)
        found.setdefault(subsystem_of(rel.split('/', 1)[0]), []).append((rel, schema))
    return found


def schema_html(rel, schema, descriptions=None):
    """Drill-down tree of one database: a table opens to its column definitions and its sub-tables (the tables
    that reference it). A table with several parents is shown in full once, then named as "see above"."""
    descriptions = descriptions or {}
    title = '<details class="top db"><summary><strong>Database</strong> <code>{0}</code>'.format(html.escape(rel))
    if isinstance(schema, str):
        return title + '</summary><p>Not readable: {0}</p></details>'.format(html.escape(schema))
    tables = {t[0]: t for t in schema}
    children = {name: [t[0] for t in schema if name in t[3]] for name in tables}
    shown = set()

    def node(name):
        if name in shown:
            return '<div class="li">&#8627; <a href="#{0}"><code>{1}</code></a> (see above)</div>'.format(
                anchor(name), html.escape(name))
        shown.add(name)
        _, count, columns, parents = tables[name]
        rows = ''.join('<tr>' + ''.join('<td>' + html.escape(str(v)) + '</td>' for v in c)
                       + '<td>' + inline(descriptions.get((name, c[0]), '')) + '</td></tr>' for c in columns)
        note = descriptions.get((name, ''), '')
        subs = ''.join(node(child) for child in children[name])
        return ('<details id="{0}"><summary><code>{1}</code> &middot; {2} rows &middot; {3} columns{4}</summary>'
                '{5}<details><summary>Column definitions</summary><table><thead><tr><th>Column</th><th>Type</th>'
                '<th>Key</th><th>Required</th><th>References</th><th>Description</th></tr></thead>'
                '<tbody>{6}</tbody></table></details>{7}</details>').format(
                    anchor(name), html.escape(name), count, len(columns),
                    ' &middot; {0} sub-tables'.format(len(children[name])) if children[name] else '',
                    '<p>' + inline(note) + '</p>' if note else '', rows, subs)

    def anchor(name):
        return html.escape(re.sub(r'\W+', '-', rel + '-' + name))

    roots = sorted((n for n in tables if not tables[n][3] and children[n]), key=lambda n: -len(children[n]))
    out = [title + ' &middot; {0} tables</summary>'.format(len(tables))] + [node(n) for n in roots]
    other = ''.join(node(n) for n in sorted(tables) if n not in shown)
    if other:
        out.append('<details><summary>Tables without relations</summary>' + other + '</details>')
    return '\n'.join(out + ['</details>'])


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'\[([^\]]+)\]\([^)]*\)', r'\1', text)


def cells(line):
    return [c.strip().replace('\\|', '|') for c in re.split(r'(?<!\\)\|', line.strip().strip('|'))]


def to_html(markdown):
    """Headings, fenced code, tables, lists and paragraphs; everything else stays escaped text."""
    out, lines, i = [], markdown.replace('\r\n', '\n').split('\n'), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith('```'):
            end = next((j for j in range(i + 1, len(lines)) if lines[j].startswith('```')), len(lines))
            out.append('<pre>' + html.escape('\n'.join(lines[i + 1:end]), quote=False) + '</pre>')
            i = end + 1
            continue
        if line.startswith('|') and i + 1 < len(lines) and re.match(r'^\|[\s:|-]+\|?$', lines[i + 1]):
            out.append('<table><thead><tr>' + ''.join('<th>' + inline(c) + '</th>' for c in cells(line))
                       + '</tr></thead><tbody>')
            i += 2
            while i < len(lines) and lines[i].startswith('|'):
                out.append('<tr>' + ''.join('<td>' + inline(c) + '</td>' for c in cells(lines[i])) + '</tr>')
                i += 1
            out.append('</tbody></table>')
            continue
        heading = re.match(r'^(#{1,6})\s+(.*)$', line)
        if heading:
            level = min(len(heading.group(1)) + 2, 6)
            out.append('<h{0}>{1}</h{0}>'.format(level, inline(heading.group(2))))
        elif re.match(r'^\s*([-*]|\d+\.)\s+', line):
            out.append('<div class="li">&bull; ' + inline(re.sub(r'^\s*([-*]|\d+\.)\s+', '', line)) + '</div>')
        elif line.strip() and line.strip() != '---':
            out.append('<p>' + inline(line) + '</p>')
        i += 1
    return '\n'.join(out)


PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<title>LCM Data Design</title>
<style>
  body {{ font-family: 'IBM Plex Sans', Segoe UI, sans-serif; background: #edf1ef; color: #172127; margin: 0 24px 40px; }}
  header {{ position: sticky; top: 0; background: #132b33; color: #fff; padding: 10px 16px; margin: 0 -24px; }}
  header a {{ color: #d8a840; margin-right: 14px; }}
  section {{ background: #fff; border: 1px solid #ccd5d1; border-radius: 8px; padding: 6px 18px; margin-top: 18px; }}
  table {{ border-collapse: collapse; margin: 8px 0; }}
  th, td {{ border: 1px solid #ccd5d1; padding: 3px 8px; vertical-align: top; text-align: left; }}
  pre, code {{ font-family: 'IBM Plex Mono', Consolas, monospace; font-size: 12px; background: #f6f8f7; }}
  pre {{ padding: 8px; overflow-x: auto; }}
  .li {{ margin-left: 16px; }}
  details details {{ margin-left: 20px; }}
  summary {{ cursor: pointer; padding: 2px 0; }}
  details.top {{ margin: 6px 0; }}
  section > details.top {{ margin-left: 0; }}
</style>
</head>
<body>
<header><strong>Data Design</strong> &nbsp; <a href="/home">Home</a> {links} <small>generated {generated} &middot; Show-DataDesign.py v{version}</small></header>
{sections}
<script>
  var wanted = new URLSearchParams(location.search).get('subsystem');
  var sections = Array.prototype.slice.call(document.querySelectorAll('section'));
  if (sections.some(function (s) {{ return s.id === wanted; }})) {{
    sections.forEach(function (s) {{ s.hidden = s.id !== wanted; }});
  }}
  var view = new URLSearchParams(location.search).get('view');
  if (view === 'tables' || view === 'docs') {{
    document.querySelectorAll('details.top').forEach(function (d) {{
      d.hidden = !d.classList.contains(view === 'docs' ? 'doc' : 'db');
      if (view === 'docs') d.open = true;
    }});
  }}
</script>
<script src="/assets/lcm-display-nav.js"></script>
</body>
</html>
"""


def render_page(found, databases=None, descriptions=None):
    databases = databases or {}
    subsystems = sorted(set(found) | set(databases))
    links = '<a href="/data_design">All</a> ' + ' '.join(
        '<a href="/data_design?subsystem={0}">{0}</a>'.format(html.escape(s)) for s in subsystems)
    sections = []
    for subsystem in subsystems:
        body = ''.join(schema_html(rel, schema, descriptions) for rel, schema in databases.get(subsystem, []))
        body += ''.join('<details class="top doc"><summary><strong>Document</strong> <code>{0}</code></summary>\n'
                        '{1}</details>'.format(html.escape(rel), to_html(text))
                        for rel, text in found.get(subsystem, []))
        sections.append('<section id="{0}"><h2>{0} <small><a href="/home#{0}">Back to the group</a></small></h2>\n{1}</section>'
                        .format(html.escape(subsystem), body))
    return PAGE.format(links=links, sections='\n'.join(sections) or '<p>No data design document found.</p>',
                       generated=datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), version=VERSION)


def main(argv):
    if any(a in ('-h', '-?', '--help', '/?') for a in argv):
        print(HELP)
        return 0
    parser = argparse.ArgumentParser(add_help=False)
    parser.add_argument('--no-launch', action='store_true')
    parser.add_argument('--out', default=OUT_PATH)
    parser.add_argument('--root', default=GIT_ROOT)
    args = parser.parse_args(argv)
    found = collect(args.root)
    databases = collect_databases(args.root)
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    with open(args.out + '.tmp', 'w', encoding='utf-8', newline='\n') as fh:
        fh.write(render_page(found, databases, read_descriptions(args.root)))
    os.replace(args.out + '.tmp', args.out)
    print('[SUMMARY] Show-DataDesign.py v{0} subsystems={1} documents={2} databases={3} -> {4}'.format(
        VERSION, len(set(found) | set(databases)), sum(len(v) for v in found.values()),
        sum(len(v) for v in databases.values()), args.out))
    if args.no_launch:
        return 0
    module = os.path.join(INVENTORY_ROOT, 'modules', 'LcmStandardDisplay.psm1')
    command = "Import-Module -Name '{0}'; Open-LcmStandardDisplay -DisplayId data_design".format(module.replace("'", "''"))
    return subprocess.call(['pwsh.exe', '-NoProfile', '-Command', command])


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
