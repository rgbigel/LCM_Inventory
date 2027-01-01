"""Module: tools/lcm_tool_actions.py
Purpose: The Tool Explorer actions the DO daemon calls: add option, delete short name, cleanup, archive, rename
    (CRP-529).
Path: LCM_Inventory/tools/lcm_tool_actions.py
Authors: Rolf, Claude (Anthropic)
Version: 11.0.0
Date: 2027-01-01 10:00:00

Implementation Choices (CRP-529, operator 2027-01-01 "build as B with the stepper"): archive and rename first list
what refers to the script (repository files, scheduled tasks, URL handlers, FileMenu commands). With references
nothing changes; a review table is written, stepped through with lcm_review_table.py and carried out by "apply".
"force" proceeds and leaves every reference as it is. Catalog changes go into config/tool_catalog_overrides.json,
then the catalog build runs. Cleanup deletes only files named <tool>-*.

Usage: python -I lcm_tool_actions.py <action> --request <request.json>
       python -I lcm_tool_actions.py apply --table <review table.md> [--yes]
Actions: query_cleanup, cleanup, add_option, delete_short_name, archive, unarchive, rename. Output: one JSON object.
"""

import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')
sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
NAME_RE = re.compile(r'^[A-Za-z0-9@_+.\- ]+$')
TEXT_SUFFIXES = {'.ps1', '.psm1', '.psd1', '.py', '.cmd', '.bat', '.go', '.js', '.cjs', '.ahk', '.reg', '.json',
                 '.md', '.txt', '.xml', '.vbs', '.yaml', '.yml', '.toml', '.sh'}
SKIP_DIRS = {'.git', 'data', 'logs', 'scratch', 'out', 'node_modules', '.agents', 'Proposals',
             'reference', 'archive'}
GENERATED = {'LCM_Inventory/docs/README.md', 'LCM_Inventory/config/tool_catalog_overrides.json',
             'LCM_Inventory/config/tool_explorer_options.json', 'LCM_Inventory/docs/INVENTORY_DASHBOARD.md'}
COPIED_FIELDS = ('Audience', 'Role', 'Category', 'Description', 'Example', 'Group', 'Domain', 'Subsystem', 'Admin',
                 'NoExit')
OPTION_FIELDS = {'Subsys': 'Subsystems', 'Subsystem': 'Subsystems', 'Subsystems': 'Subsystems', 'Group': 'Subsystems',
                 'Role': 'Roles', 'Roles': 'Roles', 'Category': 'Categories', 'Categories': 'Categories'}


class Refused(Exception):
    """The request is not carried out; nothing was changed."""


class Workspace:
    """The files and system readers an action works on; tests replace the catalog, build and system readers."""

    def __init__(self, root=ROOT, catalog=None, build=None, system=None):
        self.root = Path(root)
        self.inventory = self.root / 'LCM_Inventory'
        self._catalog = catalog
        self.build = build or self.run_build
        self.system = system or system_references

    def catalog(self):
        if self._catalog is None:
            import sync_tool_catalog_db as store
            document = store.export_catalog(str(self.inventory / 'data' / 'tools' / 'tools.db'))
            self._catalog = json.loads(document) if isinstance(document, str) else document
        return self._catalog

    def run_build(self):
        script = self.inventory / 'tools' / 'Update-ToolCatalog.ps1'
        done = subprocess.run(['pwsh', '-NoProfile', '-NonInteractive', '-File', str(script), '-Silent'],
                              capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
        if done.returncode:
            raise Refused('the change was made, but the catalog build failed: ' + done.stderr.strip()[-400:])

    def entry(self, request):
        """The catalog entry of the requested tool, by relative path, else by a unique file name."""
        path = str(request.get('relativePath') or '').replace('\\', '/').lower()
        name = str(request.get('toolName') or request.get('oldName') or request.get('targetScript') or '').lower()
        entries = [e for e in self.catalog()
                   if path and str(e.get('RelativePath', '')).replace('\\', '/').lower() == path]
        entries = entries or [e for e in self.catalog() if str(e.get('Name', '')).lower() == name]
        if len(entries) != 1:
            raise Refused('the tool is not identified ({0} catalog entries)'.format(len(entries)))
        return entries[0]

    def source(self, entry):
        path = (self.root / str(entry['RelativePath'])).resolve()
        if self.root.resolve() not in path.parents or not path.is_file():
            raise Refused('no such script below the git root: ' + str(entry['RelativePath']))
        return path

    def override(self, entry, fields, drop_key=None):
        """Merge fields into the override of the tool; the key is the file name when it is unique, else the path."""
        path = self.inventory / 'config' / 'tool_catalog_overrides.json'
        stored = json.loads(path.read_text(encoding='utf-8-sig')) if path.is_file() else {}
        same = [e for e in self.catalog() if str(e.get('Name', '')).lower() == str(entry['Name']).lower()]
        key = str(entry['Name']) if len(same) < 2 else str(entry['RelativePath'])
        if drop_key:
            stored.pop(drop_key, None)
        stored.setdefault(key, {}).update(fields)
        write_json(path, stored)


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_name(path.name + '.tmp')
    temporary.write_text(json.dumps(value, indent=2, ensure_ascii=False) + '\n', encoding='utf-8', newline='\n')
    os.replace(temporary, path)


def short_names(entry):
    names = [entry.get('ShortName')] + list(entry.get('Aliases') or [])
    found = []
    for name in names:
        for part in re.split(r'[,;]', str(name or '')):
            if part.strip() and part.strip().lower() not in [n.lower() for n in found]:
                found.append(part.strip())
    return found


# ------------------------------------------------------------------------------------------------- references

def system_references():
    """(where, text) of every scheduled task, URL handler and FileMenu command of this machine."""
    found = []
    command = ['pwsh', '-NoProfile', '-NonInteractive', '-Command',
               "Get-ScheduledTask | ForEach-Object { $t = $_; $_.Actions | ForEach-Object { "
               "'{0}{1}|{2} {3}' -f $t.TaskPath, $t.TaskName, $_.Execute, $_.Arguments } }"]
    done = subprocess.run(command, capture_output=True, text=True, encoding='utf-8', errors='replace', check=False)
    for line in done.stdout.splitlines():
        where, _, text = line.partition('|')
        found.append(('scheduled task ' + where, text))
    import winreg

    def walk(hive, key, label):
        try:
            with winreg.OpenKey(hive, key) as handle:
                subkeys, values, _ = winreg.QueryInfoKey(handle)
                for index in range(values):
                    name, value, _ = winreg.EnumValue(handle, index)
                    if isinstance(value, str):
                        found.append(('{0} {1} [{2}]'.format(label, key, name or 'default'), value))
                for index in range(subkeys):
                    walk(hive, key + '\\' + winreg.EnumKey(handle, index), label)
        except OSError:
            return

    walk(winreg.HKEY_CURRENT_USER, r'Software\LopeSoft\FileMenu Tools\Commands', 'FileMenu')
    try:
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r'Software\Classes') as classes:
            names = [winreg.EnumKey(classes, i) for i in range(winreg.QueryInfoKey(classes)[0])]
    except OSError:
        names = []
    for name in names:
        walk(winreg.HKEY_CURRENT_USER, r'Software\Classes\{0}\shell\open\command'.format(name), 'URL handler')
    return found


def references(workspace, entry):
    """[{'where', 'line', 'text', 'file'}] of everything that names the script or one of its launchers."""
    source = workspace.source(entry)
    needles = [source.name] + [n + '.cmd' for n in short_names(entry)]
    # a VS Code task names its tool without extension: -Tool "<name>" (CRP-516)
    bare = '-Tool["\', ]+' + re.escape(source.stem)
    pattern = re.compile('(?<![A-Za-z0-9_-])(' + '|'.join([bare] + list(map(re.escape, needles)))
                         + ')(?![A-Za-z0-9_-])', re.IGNORECASE)
    own = {(workspace.inventory / 'DoT' / (n + '.cmd')).resolve() for n in short_names(entry)}
    found = []
    for folder, folders, files in os.walk(workspace.root):
        folders[:] = [f for f in folders if f not in SKIP_DIRS and not os.path.islink(os.path.join(folder, f))]
        for file in files:
            path = Path(folder, file)
            relative = path.relative_to(workspace.root).as_posix()
            hook = path.parent.name == '.githooks'  # hooks have no suffix and call tools (CRP-516)
            if (path.suffix.lower() not in TEXT_SUFFIXES and not hook) or relative in GENERATED or path.resolve() in own | {source}:
                continue
            try:
                lines = path.read_text(encoding='utf-8-sig').splitlines()
            except (OSError, UnicodeError):
                continue
            for number, line in enumerate(lines, 1):
                if pattern.search(line):
                    found.append({'where': relative, 'line': number, 'text': line.strip()[:90], 'file': relative})
    for where, text in workspace.system():
        if pattern.search(text):
            found.append({'where': where, 'line': 0, 'text': text.strip()[:90], 'file': ''})
    return found


def choices_for(action, reference, workspace):
    """(suggestion, choices) of one reference."""
    suffix = Path(reference['file']).suffix.lower()
    if not reference['file'] or suffix in ('.md', '.txt'):
        return 'K', '**L** leave it - **K** keep open, change by hand'
    if action == 'rename':
        return 'U', '**U** update the reference - **L** leave it - **K** keep open, change by hand'
    known = any(str(e.get('RelativePath', '')).replace('\\', '/').lower() == reference['file'].lower()
                for e in workspace.catalog())
    if known:
        return 'K', '**A** archive the referring script too - **L** leave it - **K** keep open, change by hand'
    return 'K', '**L** leave it - **K** keep open, change by hand'


def write_table(workspace, action, request, entry, found):
    stamp = datetime.datetime.now()
    folder = workspace.inventory / 'data' / 'tool_actions'
    folder.mkdir(parents=True, exist_ok=True)
    stem = Path(str(entry['Name'])).stem
    table = folder / '{0}-{1}-{2:%Y%m%d_%H%M%S}.md'.format(action, stem, stamp)
    lines = ['# References to {0} before {1}'.format(entry['Name'], action), '',
             'Date: {0:%Y-%m-%d %H:%M:%S}'.format(stamp), '',
             '| # | Where | Line | Text | File | Choices | Sugg. | Decision |',
             '|:--|:--|:--|:--|:--|:--|:--|:--|']
    for number, reference in enumerate(found, 1):
        suggestion, choices = choices_for(action, reference, workspace)
        cells = [str(number), reference['where'], str(reference['line'] or ''), reference['text'], reference['file'],
                 choices, suggestion, '']
        lines.append('| ' + ' | '.join(c.replace('|', '/') for c in cells) + ' |')
    table.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
    write_json(table.with_suffix('.json'), {'action': action, 'request': request})
    return table


def gate(workspace, action, request, entry):
    """None to proceed; else the answer that lists the references."""
    if request.get('force'):
        return None
    found = references(workspace, entry)
    if not found:
        return None
    table = write_table(workspace, action, request, entry, found)
    relative = table.relative_to(workspace.root).as_posix()
    return {'status': 'REFERENCES', 'count': len(found), 'table': relative, 'step': 'step ' + relative,
            'message': '{0} places refer to {1}; nothing was changed.'.format(len(found), entry['Name'])}


# ---------------------------------------------------------------------------------------------------- actions

def add_option(workspace, request):
    group = OPTION_FIELDS.get(str(request.get('field', '')))
    value = str(request.get('value', '')).strip()
    if not group or not value or not NAME_RE.match(value):
        raise Refused('a Subsystem, Role or Category with a plain text value is required')
    path = workspace.inventory / 'config' / 'tool_explorer_added_options.json'
    stored = json.loads(path.read_text(encoding='utf-8-sig')) if path.is_file() else {}
    stored[group] = sorted(set(stored.get(group, [])) | {value})
    write_json(path, stored)
    return {'status': 'OK', 'field': group, 'value': value}


def delete_short_name(workspace, request):
    entry = workspace.entry(request)
    wanted = str(request.get('shortName', '')).strip()
    wanted = wanted[:-4] if wanted.lower().endswith('.cmd') else wanted
    names = short_names(entry)
    keep = [n for n in names if n.lower() != wanted.lower()]
    if len(keep) == len(names):
        raise Refused('{0} is not a short name of {1}'.format(wanted, entry['Name']))
    if not keep:
        raise Refused('the last short name cannot be deleted')
    primary = str(entry.get('ShortName') or '')
    primary = primary if primary.lower() != wanted.lower() else keep[0]
    workspace.override(entry, {'ShortName': primary, 'Aliases': [n for n in keep if n != primary]})
    workspace.build()
    return {'status': 'OK', 'deleted': wanted, 'remaining': keep}


def cleanup_files(workspace, request):
    """(log files, retired snapshots) of one tool: only names that start with <tool>- ."""
    entry = workspace.entry(request)
    stems = {Path(str(entry['Name'])).stem.lower()} | {n.lower() for n in short_names(entry)}
    logs = []
    for folder in ('data/logs/lcm', 'data/logs/lcm-internal', 'data/logs', 'logs'):
        directory = workspace.inventory / folder
        if directory.is_dir():
            logs += [p for p in directory.iterdir()
                     if p.is_file() and any(p.name.lower().startswith(s + '-') for s in stems)]
    retired = workspace.inventory / 'data' / 'retired_tools' / Path(str(entry['Name'])).stem
    return logs, [p for p in retired.rglob('*') if p.is_file()] if retired.is_dir() else []


def query_cleanup(workspace, request):
    logs, retired = cleanup_files(workspace, request)
    return {'status': 'OK', 'logCount': len(logs), 'logBytes': sum(p.stat().st_size for p in logs),
            'archiveCount': len(retired), 'archiveBytes': sum(p.stat().st_size for p in retired)}


def cleanup(workspace, request):
    logs, retired = cleanup_files(workspace, request)
    chosen = (logs if request.get('purgeLogs') else []) + (retired if request.get('purgeArchive') else [])
    freed = deleted = 0
    for path in chosen:
        size = path.stat().st_size
        path.unlink()
        freed += size
        deleted += 1
    return {'status': 'CLEANED', 'deletedCount': deleted, 'freedBytes': freed}


def move_to_retired(workspace, source):
    folder = workspace.inventory / 'data' / 'retired_tools' / source.stem
    folder.mkdir(parents=True, exist_ok=True)
    target = folder / '{0:%Y%m%d_%H%M%S}_{1}'.format(datetime.datetime.now(), source.name)
    shutil.move(str(source), str(target))
    return target.relative_to(workspace.root).as_posix()


def archive(workspace, request):
    entry = workspace.entry(request)
    source = workspace.source(entry)
    answer = gate(workspace, 'archive', request, entry)
    if answer:
        return answer
    target = move_to_retired(workspace, source)
    workspace.build()
    return {'status': 'ARCHIVED', 'archiveTarget': target}


def unarchive(workspace, request):
    """Move the newest archived copy of a script back to its place and rebuild launchers and catalog (CRP-516)."""
    relative = str(request.get('relativePath') or '').replace('\\', '/')
    target = (workspace.root / relative).resolve()
    if not relative or workspace.root.resolve() not in target.parents:
        raise Refused('no path below the git root: ' + relative)
    if target.exists():
        raise Refused('the script exists already: ' + relative)
    folder = workspace.inventory / 'data' / 'retired_tools' / target.stem
    copies = sorted(p for p in folder.glob('*') if p.is_file() and p.name[16:] == target.name)  # date_time_name
    if not copies:
        raise Refused('no archived copy of ' + target.name)
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.move(str(copies[-1]), str(target))
    workspace.build()
    return {'status': 'UNARCHIVED', 'restored': relative}


def rename_target(workspace, request):
    entry = workspace.entry(request)
    source = workspace.source(entry)
    name = str(request.get('newName', '')).strip()
    short = str(request.get('newShortName', '')).strip()
    if not NAME_RE.match(name) or not NAME_RE.match(short) or Path(name).suffix.lower() != source.suffix.lower():
        raise Refused('a plain new file name with the same extension and a plain short name are required')
    target = source.with_name(name)
    if target.name != source.name and target.exists() and name.lower() != source.name.lower():
        raise Refused('a file named {0} exists already'.format(name))
    for other in workspace.catalog():
        if other is not entry and short.lower() in [n.lower() for n in short_names(other)]:
            raise Refused('the short name {0} belongs to {1}'.format(short, other.get('Name')))
    return entry, source, target, short


def rename(workspace, request):
    entry, source, target, short = rename_target(workspace, request)
    if target.name != source.name:
        answer = gate(workspace, 'rename', request, entry)
        if answer:
            return answer
        source.rename(target)
    aliases = [a for a in (request.get('aliases') or entry.get('Aliases') or [])
               if str(a).lower() not in (short.lower(), str(entry.get('ShortName', '')).lower())]
    fields = {k: entry[k] for k in COPIED_FIELDS if entry.get(k) not in (None, '')}
    fields.update({'ShortName': short, 'Aliases': aliases})
    relative = target.relative_to(workspace.root.resolve()).as_posix()
    moved = dict(entry, Name=target.name, RelativePath=relative)
    workspace.override(moved, fields, drop_key=str(entry['Name']) if target.name != source.name else None)
    workspace.build()
    return {'status': 'RENAMED', 'newName': target.name, 'newShortName': short, 'aliases': aliases}


ACTIONS = {'add_option': add_option, 'delete_short_name': delete_short_name, 'query_cleanup': query_cleanup,
           'cleanup': cleanup, 'archive': archive, 'unarchive': unarchive, 'rename': rename}


# ------------------------------------------------------------------------------------------------------ apply

def apply_table(workspace, table, confirmed):
    """Carry out a closed reference table: the decisions, then the action itself."""
    from lcm_review_table import Table
    parsed = Table(table)
    if not parsed.is_closed():
        raise Refused('the table is not closed; step through it first')
    stored = json.loads(Path(table).with_suffix('.json').read_text(encoding='utf-8'))
    if stored.get('applied'):
        raise Refused('the table was applied on ' + stored['applied'])
    action, request = stored['action'], stored['request']
    rows = [parsed.row(n) for n in sorted(parsed.rows)]
    updates = [r for r in rows if r['Decision'].startswith('U')]
    archives = sorted({r['File'] for r in rows if r['Decision'].startswith('A')})
    plan = ['update {0}:{1}'.format(r['File'], r['Line']) for r in updates]
    plan += ['archive referring script ' + f for f in archives]
    plan.append('{0} {1}'.format(action, request.get('oldName') or request.get('toolName')))
    if not confirmed:
        return {'status': 'PLAN', 'plan': plan, 'message': 'Nothing was changed; repeat with --yes.'}
    skipped = []
    if action == 'rename':
        _, source, target, _ = rename_target(workspace, request)
        word = re.compile('(?<![A-Za-z0-9_-])' + re.escape(source.name) + '(?![A-Za-z0-9_-])', re.IGNORECASE)
        for row in updates:
            path = workspace.root / row['File']
            lines = path.read_bytes().split(b'\n')
            index = int(row['Line']) - 1
            line = lines[index].decode('utf-8')
            if not word.search(line):
                skipped.append('{0}:{1} no longer names the script'.format(row['File'], row['Line']))
                continue
            lines[index] = word.sub(lambda _: target.name, line).encode('utf-8')
            path.write_bytes(b'\n'.join(lines))
    for file in archives:
        answer = archive(workspace, {'relativePath': file})
        if answer['status'] == 'REFERENCES':
            skipped.append('{0} has references of its own: {1}'.format(file, answer['step']))
    result = ACTIONS[action](workspace, dict(request, force=True))
    stored['applied'] = datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    write_json(Path(table).with_suffix('.json'), stored)
    result.update({'done': plan, 'skipped': skipped})
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description='Tool Explorer actions (CRP-529).')
    parser.add_argument('action', choices=sorted(ACTIONS) + ['apply'])
    parser.add_argument('--request', help='JSON file with the request body')
    parser.add_argument('--table', help='review table to apply')
    parser.add_argument('--yes', action='store_true', help='apply: carry out')
    args = parser.parse_args(argv)
    workspace = Workspace()
    try:
        if args.action == 'apply':
            result = apply_table(workspace, workspace.root / args.table, args.yes)
        else:
            request = json.loads(Path(args.request).read_text(encoding='utf-8-sig'))
            result = ACTIONS[args.action](workspace, request)
    except (Refused, OSError, ValueError, KeyError) as error:
        print(json.dumps({'status': 'ERROR', 'error': str(error)}))
        return 1
    print(json.dumps(result))
    return 0


if __name__ == '__main__':
    sys.exit(main())
