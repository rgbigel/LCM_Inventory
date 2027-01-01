#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_display_registry.py
Purpose: Registry of the standard displays (CRP-410): table standard_displays of tools.db (schema, seed rows,
         consistency check) and its export data/tools/standard_displays.json for the DO daemon and the PowerShell
         display modules (they have no SQLite access of their own).
Path: LCM_Inventory/tools/lcm_display_registry.py
Authors: Rolf, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-410):
  - The table is owned by the database (like runtimes): seed rows are inserted only when a display id is missing,
    existing rows are never overwritten; rows are never deleted (archived_at).
  - Paths are relative to the git root with forward slashes (CRP-371); routes are a comma-separated list, the first
    route is the canonical one; display_aliases names further display ids (e.g. intents for tool_intents).
  - parent_display_id NULL = top-level display of its subsystem group on the home page; its Back leads to
    /home#<subsystem>. The subsystem is the one of the renderer's tools row (tools.subsystem).
  - caller_display_id / caller_anchor: the display needs outside settings first; the home page opens the caller page
    instead (failure-analysis: the report list of the home page, operator Q3 a).
  - The export is a generated artifact (RULE-EFF-001 class), rewritten on every store write and by --action export.
Implementation Choices (CRP-382 S2):
  - Column data_views (comma-separated, like routes) names the data service views a display reads; a display with
    data views is live: the daemon renders it only on a format change and serves its data from the service. The
    column is added with the views of hub and dates (DATA_VIEWS) when it is missing; later values are the table's.
  - The export carries template_path: the file named after ' / ' in the template column, below the assets folder
    of the renderer's repository, when it exists (the daemon compares it with the artifact for a format change).
Implementation Choices (CRP-382 S4):
  - Every store write fills data_views of the live displays (DATA_VIEWS) where it is NULL; a value set in the table,
    also an empty one (display not live), is never overwritten.
  - format_paths (export only, FORMAT_SOURCES): further files whose change is a format change, e.g. the module that
    builds the Tool Explorer page; renderer and template are compared anyway. A renderer that holds its page itself
    (Show-Home.py, Show-Atoms.py, Show-ToolIntents.ps1) has no template file.
Implementation Choices (CRP-416): the Supervision Hub is live (data view supervision of the supervision inventory).
Implementation Choices (CRP-419): seed row live_review (ShowLiveReview, parent hub, significance 13, live data view
  live_review).
Caveats: check() returns findings; it does not repair the table.
"""

import json
import os
import sqlite3
import sys

GIT_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
EXPORT_PATH = os.path.join(GIT_ROOT, 'LCM_Inventory', 'data', 'tools', 'standard_displays.json')
HOME_ID = 'home'

SCHEMA = """
CREATE TABLE IF NOT EXISTS standard_displays (
    display_id TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    macro TEXT,
    renderer_path TEXT NOT NULL,
    render_arguments TEXT,
    template TEXT,
    artifact_path TEXT,
    routes TEXT,
    display_aliases TEXT,
    significance INTEGER NOT NULL UNIQUE,
    parent_display_id TEXT,
    caller_display_id TEXT,
    caller_anchor TEXT,
    listed INTEGER NOT NULL DEFAULT 1 CHECK (listed IN (0, 1)),
    renderable INTEGER NOT NULL DEFAULT 1 CHECK (renderable IN (0, 1)),
    data_views TEXT,
    archived_at TEXT,
    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
    group_no INTEGER,
    position INTEGER
)
"""

INV = 'LCM_Inventory/'
ART = 'LCM_Inventory/data/artifacts/'
# (display_id, title, macro, renderer, render_arguments, template, artifact, routes, aliases, significance, parent,
#  caller_display_id, caller_anchor, listed, renderable)
SEED = [
    ('home', 'LCM Home', 'ShowHome', INV + 'tools/Show-Home.py', None, 'Show-Home.py / SHOW_HOME.html',
     ART + 'SHOW_HOME.html', '/home', None, 0, None, None, None, 0, 1),
    ('tools', 'Tool Explorer', 'ShowTools', INV + 'tools/Show-ToolsExplorer.ps1', None,
     'Show-ToolsExplorer.ps1 / SHOW_TOOLS.html', ART + 'SHOW_TOOLS.html', '/tools,/show_tools,/show_tools.html',
     None, 1, None, None, None, 1, 1),
    ('hub', 'Control Hub', 'ShowCM', INV + 'tools/Show-LcmControl.ps1', None,
     'Show-LcmControl.ps1 / CM_CONTROL_HUB.html', ART + 'CM_CONTROL_HUB.html',
     '/hub,/control,/control_hub,/cm_control_hub.html', None, 2, None, None, None, 1, 1),
    ('rules', 'Rules Explorer', 'ShowRules', INV + 'tools/Show-Rules.ps1', None, 'Show-Rules.ps1 / SHOW_RULES.html',
     ART + 'SHOW_RULES.html', '/rules,/show_rules,/show_rules.html', None, 3, None, None, None, 1, 1),
    ('tool_intents', 'Tool Intents Explorer', 'ShowToolIntents', INV + 'tools/Show-ToolIntents.ps1', None,
     'Show-ToolIntents.ps1 / SHOW_TOOL_INTENTS.html', ART + 'SHOW_TOOL_INTENTS.html',
     '/tool_intents,/toolintents,/show_tool_intents,/show_tool_intents.html,/intents', 'intents', 4, 'tools',
     None, None, 1, 1),
    ('atoms', 'Atoms Explorer', 'ShowAtoms', INV + 'tools/Show-Atoms.py', None, 'Show-Atoms.py / SHOW_ATOMS.html',
     ART + 'SHOW_ATOMS.html', '/atoms,/show_atoms,/show_atoms.html', None, 5, 'tool_intents', None, None, 1, 1),
    ('dates', 'CRP Dates', 'ShowCM -DatesMode', INV + 'tools/Show-LcmControl.ps1', '-DatesMode',
     'Show-LcmControl.ps1 / CM_CRP_DATES_READONLY.html', ART + 'CM_CRP_DATES.html',
     '/dates,/cm_crp_dates,/cm_crp_dates.html', None, 6, 'hub', None, None, 1, 1),
    ('strategies', 'Strategy Engine', 'ShowStrategies', INV + 'tools/Show-Strategies.ps1', None,
     'Show-Strategies.ps1 / ShowStrategies.html', ART + 'ShowStrategies.html', '/strategies,/show_strategies',
     None, 7, 'hub', None, None, 1, 1),
    ('inventory', 'Workspace Inventory', 'ShowLCMInventoryApp', INV + 'tools/Show-LCM_InventoryApp.ps1', None,
     'Show-LCM_InventoryApp.ps1 / LCM_INVENTORY_VIEWER.html', ART + 'LCM_INVENTORY_VIEWER.html', '/inventory',
     None, 8, None, None, None, 1, 1),
    ('readiness', 'Readiness Explorer', 'ShowLCMReadiness', INV + 'tools/Show-LCM_Readiness.ps1', '-Html',
     'Show-LCM_Readiness.ps1 / LCM_READINESS.html', ART + 'LCM_READINESS.html', '/readiness,/show_readiness',
     None, 9, 'inventory', None, None, 1, 1),
    ('failure-analysis', 'Failure Analysis', 'ShowFailureAnalysis', INV + 'tools/Show-FailureAnalysis.ps1', None,
     'Show-FailureAnalysis.ps1 / failure-analysis/<id>/index.html', None, None, None, 10, 'hub', 'home',
     'snapshots', 1, 0),
    ('supervision', 'Supervision Hub', 'ShowSupervision', 'LCM_Supervision/tools/Show-Supervision.ps1', None,
     'Show-Supervision.ps1 / SUPERVISION_HUB.html', 'LCM_Supervision/data/artifacts/SUPERVISION_HUB.html',
     '/supervision,/show_supervision', None, 11, None, None, None, 1, 1),
    ('ha_inventory', 'HaSSD06 Inventory', 'ShowHaInventoryApp', 'HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1',
     None, 'Show-HaInventoryApp.ps1 / SHOW_HA_INVENTORY.html', 'HaSSD06_Inventory/data/artifacts/SHOW_HA_INVENTORY.html',
     '/ha_inventory,/show_ha_inventory', None, 12, None, None, None, 1, 1),
    ('data_design', 'Data Design', 'ShowDataDesign', INV + 'tools/Show-DataDesign.py', None,
     'Show-DataDesign.py / SHOW_DATA_DESIGN.html', ART + 'SHOW_DATA_DESIGN.html', '/data_design,/datadesign', None, 14,
     None, None, None, 0, 1),
    ('live_review', 'Live Review', 'ShowLiveReview', INV + 'tools/Show-LiveReview.py', None,
     'Show-LiveReview.py / SHOW_LIVE_REVIEW.html', ART + 'SHOW_LIVE_REVIEW.html', '/live_review,/livereview', None, 13,
     'hub', None, None, 1, 1),
    ('review_table', 'Review Table', 'ShowReviewTable', INV + 'assets/lcm-review-table.html', None,
     'static / lcm-review-table.html', INV + 'assets/lcm-review-table.html', '/review_table', None, 15,
     'hub', None, None, 0, 0),
]

# CRP-411: home number <group>-<position> of a display (operator 2026-12-26). A number is assigned once, stays with
# its display and is not reused. Groups: 0 home, 1 LCM_Inventory, 2 LCM_Supervision, 3 HaSSD06. Position 0 of a group
# is its data design.
NUMBERS = {
    'home': (0, 0), 'data_design': (1, 0), 'tools': (1, 1), 'hub': (1, 2), 'rules': (1, 3), 'tool_intents': (1, 4),
    'atoms': (1, 5), 'dates': (1, 6), 'strategies': (1, 7), 'inventory': (1, 8), 'readiness': (1, 9),
    'failure-analysis': (1, 10), 'live_review': (1, 11), 'review_table': (1, 12), 'supervision': (2, 1), 'ha_inventory': (3, 1),
}

# CRP-382: views of the live displays, written where data_views is NULL (S2: hub, dates; S4: tool and strategy displays).
DATA_VIEWS = {'hub': 'proposals,documents', 'dates': 'proposals', 'tools': 'tool_catalog', 'tool_intents': 'intents',
              'atoms': 'atoms', 'home': 'home', 'strategies': 'strategies,proposals', 'live_review': 'live_review',
              'supervision': 'supervision'}  # CRP-416: tasks and runs of the supervision inventory
# CRP-382 S4: further format sources besides renderer and template (git-root relative).
FORMAT_SOURCES = {'tools': ('LCM_Inventory/modules/LcmToolCatalog.psm1',)}

COLUMNS = ('display_id', 'title', 'macro', 'renderer_path', 'render_arguments', 'template', 'artifact_path', 'routes',
           'display_aliases', 'significance', 'parent_display_id', 'caller_display_id', 'caller_anchor', 'listed',
           'renderable')


def _norm(path):
    return str(path or '').replace('\\', '/').strip().lower()


def ensure_schema(conn):
    """Create the table when missing; add the data_views column (CRP-382) with the views of the live displays."""
    conn.execute(SCHEMA)
    columns = [c[1] for c in conn.execute('PRAGMA table_info(standard_displays)')]
    if 'data_views' not in columns:
        conn.execute('ALTER TABLE standard_displays ADD COLUMN data_views TEXT')
        for display_id, views in DATA_VIEWS.items():
            conn.execute('UPDATE standard_displays SET data_views = ? WHERE display_id = ?', (views, display_id))
    for column in ('group_no', 'position'):  # CRP-411
        if column not in columns:
            conn.execute('ALTER TABLE standard_displays ADD COLUMN {0} INTEGER'.format(column))
    conn.execute('CREATE UNIQUE INDEX IF NOT EXISTS idx_displays_number ON standard_displays(group_no, position)')


def ensure_seed(conn, now_iso):
    """Insert the seed rows whose display id is missing; never overwrite an existing row."""
    placeholders = ', '.join('?' for _ in COLUMNS)
    for row in SEED:
        conn.execute('INSERT OR IGNORE INTO standard_displays ({0}, updated_at) VALUES ({1}, ?)'.format(
            ', '.join(COLUMNS), placeholders), tuple(row) + (now_iso,))
    for display_id, views in DATA_VIEWS.items():  # CRP-382: only where no value is set
        conn.execute('UPDATE standard_displays SET data_views = ? WHERE display_id = ? AND data_views IS NULL',
                     (views, display_id))
    for display_id, number in NUMBERS.items():  # CRP-411: only where no number is set
        conn.execute('UPDATE standard_displays SET group_no = ?, position = ? WHERE display_id = ? '
                     'AND group_no IS NULL', number + (display_id,))


def load(conn):
    """Return the active displays as dicts with subsystem and Back URL resolved."""
    subsystems = {_norm(p): s for p, s in conn.execute('SELECT relative_path, subsystem FROM tools')}
    rows = []
    for values in conn.execute('SELECT {0}, data_views, group_no, position FROM standard_displays '
                               'WHERE archived_at IS NULL ORDER BY group_no, position, significance'.format(
                                   ', '.join(COLUMNS))):
        item = dict(zip(COLUMNS + ('data_views', 'group_no', 'position'), values))
        item['number'] = None if item['group_no'] is None else '{0}-{1}'.format(item['group_no'], item['position'])
        item['data_views'] = [v.strip() for v in (item['data_views'] or '').split(',') if v.strip()]
        item['template_path'] = template_path(item)
        item['format_paths'] = list(FORMAT_SOURCES.get(item['display_id'], ()))
        item['subsystem'] = subsystems.get(_norm(item['renderer_path'])) or item['renderer_path'].split('/', 1)[0]
        item['routes'] = [r.strip() for r in (item['routes'] or '').split(',') if r.strip()]
        item['display_aliases'] = [a.strip() for a in (item['display_aliases'] or '').split(',') if a.strip()]
        item['listed'] = item['listed'] == 1
        item['renderable'] = item['renderable'] == 1
        rows.append(item)
    by_id = {r['display_id']: r for r in rows}
    for item in rows:
        item['back_url'] = back_url(item, by_id)
    return rows


def template_path(item):
    """Git-root relative template file of a display ('<renderer repo>/assets/<name after ' / '>'), None if absent."""
    parts = str(item.get('template') or '').split(' / ', 1)
    if len(parts) != 2 or '/' in parts[1] or '<' in parts[1]:
        return None
    rel = item['renderer_path'].split('/', 1)[0] + '/assets/' + parts[1].strip()
    return rel if os.path.isfile(os.path.join(GIT_ROOT, *rel.split('/'))) else None


def back_url(item, by_id):
    """Back target: the parent display's canonical route; a top-level display goes to its subsystem group."""
    if item['display_id'] == HOME_ID:
        return None
    parent = by_id.get(item['parent_display_id']) if item['parent_display_id'] else None
    if parent is not None and parent['routes']:
        return parent['routes'][0]
    return '/home#' + item['subsystem']


def check(rows):
    """Return findings: unknown parent or caller, hierarchy cycle, duplicate route or alias, missing home row."""
    findings = []
    by_id = {r['display_id']: r for r in rows}
    if HOME_ID not in by_id:
        findings.append('home display row missing')
    for r in rows:
        for ref in ('parent_display_id', 'caller_display_id'):
            if r[ref] and r[ref] not in by_id:
                findings.append('{0}: {1} {2} unknown'.format(r['display_id'], ref, r[ref]))
        seen, cur = set(), r
        while cur is not None and cur['parent_display_id']:
            if cur['display_id'] in seen:
                findings.append('{0}: parent cycle'.format(r['display_id']))
                break
            seen.add(cur['display_id'])
            cur = by_id.get(cur['parent_display_id'])
        if r.get('number') is None:
            findings.append('{0}: no home number'.format(r['display_id']))
        if r['renderable'] and not r['artifact_path']:
            findings.append('{0}: renderable without artifact_path'.format(r['display_id']))
        for rel in r.get('format_paths') or []:
            if not os.path.isfile(os.path.join(GIT_ROOT, *rel.split('/'))):
                findings.append('{0}: format source missing: {1}'.format(r['display_id'], rel))
    owners = {}
    for r in rows:
        for key in r['routes'] + ['id:' + a for a in r['display_aliases'] + [r['display_id']]]:
            if key in owners and owners[key] != r['display_id']:
                findings.append('{0}: {1} also used by {2}'.format(r['display_id'], key, owners[key]))
            owners[key] = r['display_id']
    return findings


def export(conn, path=EXPORT_PATH):
    """Write the registry export (atomic replace); returns the number of displays."""
    rows = load(conn)
    doc = {
        'generator': 'LCM_Inventory/tools/lcm_display_registry.py',
        'source': 'LCM_Inventory/data/tools/tools.db (standard_displays)',
        'displays': rows,
    }
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + '.tmp'
    with open(tmp, 'w', encoding='utf-8', newline='\n') as fh:
        json.dump(doc, fh, indent=2)
        fh.write('\n')
    os.replace(tmp, path)
    return len(rows)


def refresh(conn, now_iso, path=EXPORT_PATH):
    """Store-write hook: schema, missing seed rows, export."""
    ensure_schema(conn)
    ensure_seed(conn, now_iso)
    return export(conn, path)


def main(argv):
    sys.stdout.reconfigure(encoding='utf-8')
    db = os.environ.get('LCM_TOOLS_DB_PATH') or os.path.join(GIT_ROOT, 'LCM_Inventory', 'data', 'tools', 'tools.db')
    conn = sqlite3.connect('file:' + db.replace('\\', '/') + '?mode=ro', uri=True)
    try:
        rows = load(conn)
    finally:
        conn.close()
    findings = check(rows)
    if argv[:1] == ['list']:
        for r in rows:
            print('{0:>4} {1:<17} {2:<24} parent={3} back={4}'.format(
                r['number'] or '-', r['display_id'], r['macro'] or '-', r['parent_display_id'] or '-', r['back_url']))
    for f in findings:
        print('[FINDING] ' + f)
    print('[SUMMARY] lcm_display_registry.py displays={0} findings={1}'.format(len(rows), len(findings)))
    return 1 if findings else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
