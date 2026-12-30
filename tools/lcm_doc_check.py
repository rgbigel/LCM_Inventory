#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_doc_check.py
Purpose: Documentation check of the governed repositories (BUG-403): finds every discrepancy between the main
         documentation and the functional code (audit), and refuses a completion whose functional code changes have
         no matching main-documentation change (gate, called by Complete-Review.ps1).
Path: LCM_Inventory/tools/lcm_doc_check.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-30 20:13:51
Implementation Choices (CRP-434): a subsystem keeps its own proposal store (RULE-SUB-008, e.g.
SystemConfiguration/docs/Proposals); the bundle of an item is looked up in LCM_Inventory/docs/Proposals first,
then in every <repository>/docs/Proposals below the git root (ledger IDs are unique across repositories).
Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
Implementation Choices (BUG-403, operator 2026-12-12 Q1 A / Q2 A and scope remark): main documentation =
Architecture.md, Requirements.md, Implementation.md, README.md, Installation.md and DataDesign*.md of a repository
(App sub-folders included, docs/Proposals excluded). Functional code = scripts, modules and assets under tools/,
modules/, assets/, src/, Source/, cmd/, hooks/, .githooks/ (and top-level scripts), tests excluded (*_test.go,
*.Tests.ps1, test_*.py). Not documentation subjects:
runtime (DoT/ launchers), administration data (data/, logs/, scratch/), tests/ and proposal bundles. Links
(reparse points) are never followed. The audit reports UNDOCUMENTED (no main document names the file) and STALE
(the file was committed after every main document that names it). The gate passes a repository when its working
tree changes no functional code, or also changes a main document beyond its header stamps (Date, Updated,
Version, Status; e.g. the push stamp of docs/README.md does not count), or one of the items' bundle documents states
"Documentation impact: none (<reason>)".
Implementation Choices (CRP-506): an App folder (docs/App#*) lists its files in its Constituent Manifest. A change of
a listed file needs a change of that App's documents (or the statement); when an App is touched, each of its
requirements must be in the "Requirements and tests" table and each test named there must exist. Apps that are
sections inside the root documents are not covered.
Caveats: "names the file" is a text match of the file stem; a description under another name is not recognised,
and a generic stem can match by accident. STALE uses commit times; an uncommitted edit is judged by the gate only.
STALE is a lower bound: a document committed for an unrelated reason (e.g. the push stamping docs/README.md) hides
older code changes it names. A main document changed in the working tree beyond its header stamps counts as newer
than every commit (local disk first). Mechanical rewrites of code (e.g. the BUG-365 line-ending normalisation) are
reported as STALE although the behaviour is unchanged; the review confirms them.
"""
import argparse
import json
import re
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

WORKSPACE_ROOT = Path(__file__).resolve().parents[2]
GOVERNED = ['LCM_AI', 'LCM_Inventory', 'LCM_Shared', 'LCM_Supervision', 'LCM_Supervision_Inventory', 'General_Tools']
PROPOSALS_DIR = WORKSPACE_ROOT / 'LCM_Inventory' / 'docs' / 'Proposals'
CODE_EXT = {'.ps1', '.psm1', '.psd1', '.py', '.go', '.cmd', '.bat', '.js', '.css', '.html', '.ahk'}
CODE_DIRS = ('tools/', 'modules/', 'assets/', 'src/', 'Source/', 'cmd/', 'hooks/', '.githooks/')
NOT_SUBJECT = ('DoT/', 'data/', 'logs/', 'scratch/', 'tests/', 'docs/Proposals/', '.agents/', '.claude/', '.venv/', 'node_modules/')
MAIN_DOC_NAMES = {'Architecture.md', 'Requirements.md', 'Implementation.md', 'README.md', 'Installation.md'}
NO_IMPACT = re.compile(r'Documentation impact:\s*none\b\s*\(([^)]+)\)', re.IGNORECASE)


def is_link(path):
    return path.is_symlink() or path.is_junction()


def repo_path(repo):
    return WORKSPACE_ROOT if repo == 'Git_Repositories' else WORKSPACE_ROOT / repo


def norm(path):
    return path.replace('\\', '/').strip().strip('"')


def is_main_doc(path):
    p = norm(path)
    if p.startswith(NOT_SUBJECT):
        return False
    name = p.rsplit('/', 1)[-1]
    return name in MAIN_DOC_NAMES or (name.startswith('DataDesign') and name.endswith('.md'))


def is_functional_code(path):
    p = norm(path)
    if p.startswith(NOT_SUBJECT):
        return False
    if Path(p).suffix.lower() not in CODE_EXT:
        return False
    name = p.rsplit('/', 1)[-1]
    if name.endswith(('_test.go', '.Tests.ps1')) or (name.startswith('test_') and name.endswith('.py')):
        return False
    return p.startswith(CODE_DIRS) or '/' not in p


def git(repo, *args):
    result = subprocess.run(['git', '-C', str(repo_path(repo))] + list(args), capture_output=True, text=True,
                            encoding='utf-8', errors='replace')
    return result.stdout


def nested_repo_prefixes(repo):
    """Top-level folders of the root container that are repositories of their own (checked separately)."""
    if repo != 'Git_Repositories':
        return ()
    prefixes = []
    for entry in WORKSPACE_ROOT.iterdir():
        if entry.is_dir() and not is_link(entry) and (entry / '.git').exists():
            prefixes.append(entry.name + '/')
    return tuple(prefixes)


def tracked_files(repo):
    nested = nested_repo_prefixes(repo)
    files = []
    for f in git(repo, 'ls-files').splitlines() + git(repo, 'ls-files', '--others', '--exclude-standard').splitlines():
        f = norm(f)
        if not f or (nested and f.startswith(nested)):
            continue
        full = repo_path(repo) / f
        parents = [repo_path(repo) / q for q in Path(f).parents if str(q) != '.']
        if not full.is_file() or is_link(full) or any(is_link(p) for p in parents):
            continue
        files.append(f)
    return sorted(set(files))


def last_commit_times(repo):
    """Newest commit time per path (one pass over the history)."""
    times = {}
    current = None
    for line in git(repo, 'log', '--name-only', '--format=@@%ct').splitlines():
        if line.startswith('@@'):
            current = int(line[2:])
        elif line.strip() and current is not None:
            times.setdefault(norm(line), current)
    return times


def audit(repo):
    files = tracked_files(repo)
    code = [f for f in files if is_functional_code(f)]
    docs = [f for f in files if is_main_doc(f)]
    texts = {}
    for d in docs:
        try:
            texts[d] = (repo_path(repo) / d).read_text(encoding='utf-8', errors='replace')
        except OSError:
            texts[d] = ''
    times = last_commit_times(repo)
    # local disk first: a main document whose content changed in the working tree is newer than every commit
    now = int(time.time())
    for changed in changed_paths(repo):
        if is_main_doc(changed) and doc_content_changed(repo, changed):
            times[changed] = now
    undocumented, stale = [], []
    for f in code:
        stem = Path(f).stem
        naming = [d for d in docs if re.search(r'(?<![\w-])' + re.escape(stem) + r'(?![\w-])', texts[d])]
        if not naming:
            undocumented.append({'file': f})
            continue
        code_time = times.get(f)
        doc_time = max((times.get(d, 0) for d in naming), default=0)
        if code_time and doc_time and code_time > doc_time:
            stale.append({'file': f, 'code_committed': code_time, 'newest_naming_doc_committed': doc_time,
                          'documents': naming})
    return {'repository': repo, 'functional_code_files': len(code), 'main_documents': docs,
            'undocumented': undocumented, 'stale': stale}


def changed_paths(repo):
    paths = []
    for line in git(repo, 'status', '--porcelain', '--untracked-files=all').splitlines():
        if len(line) > 3:
            path = line[3:]
            if ' -> ' in path:
                path = path.split(' -> ', 1)[1]
            paths.append(norm(path))
    nested = nested_repo_prefixes(repo)
    return [p for p in paths if not (nested and p.startswith(nested))]


HEADER_ONLY = re.compile(r'^\s*(?:\*\*)?(?:Date|Updated|Last Updated|Version|Status)(?:\*\*)?\s*:', re.IGNORECASE)


def doc_content_changed(repo, path):
    """True when a main document changed beyond its header stamps (Date, Updated, Version, Status); new files count."""
    tracked = git(repo, 'ls-files', '--', path).strip()
    if not tracked:
        return True
    diff = git(repo, 'diff', 'HEAD', '-U0', '--', path)
    for line in diff.splitlines():
        if line.startswith(('+++', '---')) or not line.startswith(('+', '-')):
            continue
        body = line[1:]
        if body.strip() and not HEADER_ONLY.match(body):
            return True
    return False


def app_folders(repo):
    docs = repo_path(repo) / 'docs'
    return sorted(p for p in docs.glob('App#*') if p.is_dir()) if docs.is_dir() else []


def read(path):
    return path.read_text(encoding='utf-8', errors='replace') if path.is_file() else ''


def section(text, heading):
    match = re.search(r'(?ms)^##\s+' + re.escape(heading) + r'\s*$(.*?)(?=^##\s|\Z)', text)
    return match.group(1) if match else ''


def constituents(app):
    files = set()
    for line in section(read(app / 'Implementation.md'), 'Constituent Manifest').splitlines():
        cell = line.split('|')[1].strip() if line.startswith('|') else ''
        files.update(norm(f) for f in cell.split(',') if '/' in f)
    return files


def table_findings(repo, app):
    """Requirements of the App without a table row, and tests named in the table that no test file holds."""
    required = re.findall(r'(?m)^(?:- \*\*|###\s+)(REQ-[A-Z]+-\d+)', read(app / 'Requirements.md'))
    table = section(read(app / 'Implementation.md'), 'Requirements and tests')
    rows = dict(re.findall(r'(?m)^\|\s*(REQ-[A-Z]+-\d+)[^|]*\|([^|]*)\|', table))
    findings = ['{0} is not in the requirements-and-tests table'.format(r) for r in required if r not in rows]
    named = sorted({n for cell in rows.values() for n in re.findall(r'\bTest[A-Z]\w*', cell)})
    if named:
        sources = ''.join(read(repo_path(repo) / f) for f in tracked_files(repo)
                          if f.endswith(('_test.go', '.Tests.ps1')) or (f.rsplit('/', 1)[-1].startswith('test_') and f.endswith('.py')))
        findings += ['test {0} named in the table does not exist'.format(n) for n in named
                     if not re.search(r'\b' + n + r'\b', sources)]
    return findings


def app_refusals(repo, changed, statement):
    refusals = []
    for app in app_folders(repo):
        prefix = 'docs/' + app.name + '/'
        touched = sorted(set(changed) & constituents(app))
        documented = any(p.startswith(prefix) and doc_content_changed(repo, p) for p in changed)
        if touched and not documented:
            if statement:
                print('[DOC-GATE] {0} {1}: changed without the App documents; accepted by the bundle statement ({2}).'.format(
                    repo, app.name, statement))
            else:
                refusals.append('{0} {1}: {2} changed but no document of the App'.format(repo, app.name, ', '.join(touched[:5])))
        if touched or documented:
            refusals += ['{0} {1}: {2}'.format(repo, app.name, f) for f in table_findings(repo, app)]
    return refusals


def bundle_statement(items):
    for item in items:
        number = re.sub(r'^(CRP|BUG)-', '', item.strip(), flags=re.IGNORECASE)
        if not number.isdigit():
            continue
        stores = [PROPOSALS_DIR] + sorted(p for p in WORKSPACE_ROOT.glob('*/docs/Proposals') if p != PROPOSALS_DIR)  # CRP-434
        for bundle in [b for store in stores for b in store.glob('{0:03d}_*'.format(int(number)))]:
            for doc in bundle.glob('*.md'):
                match = NO_IMPACT.search(doc.read_text(encoding='utf-8', errors='replace'))
                if match:
                    return '{0}: {1}'.format(doc.name, match.group(1).strip())
    return ''


def gate(repos, items):
    refusals = []
    statement = bundle_statement(items)
    for repo in repos:
        if not (repo_path(repo) / '.git').exists():
            continue
        changed = changed_paths(repo)
        refusals += app_refusals(repo, changed, statement)  # CRP-506
        code = [p for p in changed if is_functional_code(p)]
        if not code:
            continue
        if any(is_main_doc(p) and doc_content_changed(repo, p) for p in changed):
            continue
        if statement:
            print('[DOC-GATE] {0}: functional code changed without a main-document change; accepted by the bundle '
                  'statement ({1}).'.format(repo, statement))
            continue
        refusals.append('{0}: functional code changed ({1}{2}) but no main document (Architecture, Requirements, '
                        'Implementation, README, Installation, DataDesign) changed'.format(
                            repo, ', '.join(code[:5]), ' ...' if len(code) > 5 else ''))
    for r in refusals:
        print('[DOC-GATE] ' + r)
    if refusals:
        print('[DOC-GATE] Update the main documentation, or state "Documentation impact: none (<reason>)" in the '
              'bundle of {0} (RULE-DOC-011, BUG-403).'.format(', '.join(items) or 'the item'))
        return 1
    return 0


def main():
    parser = argparse.ArgumentParser(description='Documentation check of the governed repositories (BUG-403).')
    sub = parser.add_subparsers(dest='action', required=True)
    a = sub.add_parser('audit', help='list documentation discrepancies (UNDOCUMENTED, STALE)')
    a.add_argument('--repo', action='append', help='repository (repeatable); default: the governed LCM repositories')
    a.add_argument('--json', action='store_true', help='JSON output')
    a.add_argument('--strict', action='store_true', help='exit 1 when discrepancies exist')
    g = sub.add_parser('gate', help='completion gate: refuse code changes without a main-document change')
    g.add_argument('--repo', action='append', required=True, help='repository being committed (repeatable)')
    g.add_argument('--items', default='', help='comma-separated item IDs (CRP-nnn, BUG-nnn) whose bundles may state "Documentation impact: none (<reason>)"')
    args = parser.parse_args()

    if args.action == 'gate':
        items = [i.strip() for i in args.items.split(',') if i.strip()]
        sys.exit(gate(args.repo, items))

    repos = args.repo or GOVERNED
    reports = [audit(r) for r in repos if (repo_path(r) / '.git').exists()]
    if args.json:
        print(json.dumps(reports, indent=2))
    else:
        for rep in reports:
            print('== {0}: {1} functional code files; UNDOCUMENTED {2}; STALE {3}'.format(
                rep['repository'], rep['functional_code_files'], len(rep['undocumented']), len(rep['stale'])))
            for u in rep['undocumented']:
                print('   UNDOCUMENTED ' + u['file'])
            for s in rep['stale']:
                print('   STALE        {0} (code after {1})'.format(s['file'], ', '.join(s['documents'])))
    total = sum(len(r['undocumented']) + len(r['stale']) for r in reports)
    if not args.json:
        print('== TOTAL discrepancies: {0}'.format(total))
    sys.exit(1 if (args.strict and total) else 0)


if __name__ == '__main__':
    main()
