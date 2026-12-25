#!/usr/bin/env python3
"""
Module: tools/lcm_scratch_cleanup.py
Purpose: Removes temporary items of LCM_Inventory/scratch (temp session folders, build output, loose code files) that are
         older than the age limit and have no remaining user, together with what only they reference.
Path: LCM_Inventory/tools/lcm_scratch_cleanup.py
Authors: Rolf, Claude
Version: 10.8.0
Status: Production Engine
Date: 2026-12-24
Implementation Choices (CRP-448, operator 2026-12-24):
  - Unit of removal: a direct child of scratch; in BC_Review one review folder; in claude one session folder
    (claude/<project>/<session>) or loose file. Age = newest file time inside the unit (never a folder's modification
    time, which is operator-owned); an empty folder counts by its creation time.
  - Always kept: claude/bundled-skills; all BC_Review folders while Beyond Compare runs; every cohort review folder
    (BC_Review/BCR-Cohort-*, COH-*) while any cohort is open (their names carry no item number).
  - Never removed, whatever the age: what an unfinished proposal refers to (ledger row, bundle documents, item texts)
    or what is named after it; unfinished is every state except pushed, rejected, withdrawn and superseded.
  - Temporary by definition (operator 2026-12-24): a backup copy (db-backups, db-dumps) is removed once a push
    happened after it was made, a unit named after a pushed proposal at once; both without waiting for the age limit.
  - A user keeps a unit: a scheduled task naming a path inside it, or a link from anywhere below the workspace root
    that points into it, unless that link lies in a unit that is removed too.
  - Referenced items: a scratch unit that only removed units link to is removed with them, whatever its age; links are
    removed as links and never followed; targets outside scratch are never removed; a git worktree entry is dropped
    only when its folder lay inside a removed item (no general prune, locked entries stay).
  - Inventory administration data (ledger, tool catalog, inventory, review receipts, logs, SQL projections) is never
    deleted or changed; the databases are opened read-only and the only write is the own log file.
Caveats: a file held open stays and is reported; the next run removes it.
Usage:
  lcm_scratch_cleanup.py [--apply] [--days N] [--root ROOT] [-h]      without --apply nothing is changed
"""

import argparse
import os
import re
import shutil
import sqlite3
import stat
import subprocess
import sys
import time
from pathlib import Path

sys.stdout.reconfigure(encoding='utf-8')

KEEP = ('claude/bundled-skills',)
BACKUP_FOLDERS = ('db-backups', 'db-dumps')
NO_LINK_SCAN = ('.git', 'node_modules', '.venv')
FINISHED = ('pushed', 'rejected', 'withdrawn', 'superseded')


def default_root() -> Path:
    # RULE-PY-007: workspace root = two levels above this file (LCM_Inventory/tools/).
    return Path(__file__).resolve().parents[2]


def is_link(path: str) -> bool:
    return os.path.islink(path) or os.path.isjunction(path)


def norm(path: str) -> str:
    text = os.path.normcase(os.path.abspath(path))
    return text[4:] if text.startswith('\\\\?\\') else text


def inside(path: str, folder: str) -> bool:
    return path == folder or path.startswith(folder + os.sep)


def units(scratch: Path) -> list[Path]:
    """The removable items below scratch (see Implementation Choices)."""
    found = []
    for child in sorted(scratch.iterdir()):
        if is_link(str(child)) or not child.is_dir() or child.name not in ('claude', 'BC_Review') + BACKUP_FOLDERS:
            found.append(child)
            continue
        for item in sorted(child.iterdir()):
            expand = (child.name == 'claude' and item.is_dir() and not is_link(str(item))
                      and item.name != 'bundled-skills' and any(item.iterdir()))
            found.extend(sorted(item.iterdir()) if expand else [item])
    return found


def newest_time(path: Path) -> float:
    if is_link(str(path)) or path.is_file():
        return os.lstat(path).st_mtime
    newest = 0.0
    for folder, subfolders, files in os.walk(path):
        subfolders[:] = [s for s in subfolders if not is_link(os.path.join(folder, s))]
        for name in files:
            if is_link(os.path.join(folder, name)):  # a link's own time is not content
                continue
            try:
                newest = max(newest, os.lstat(os.path.join(folder, name)).st_mtime)
            except OSError:
                return time.time()
    return newest or os.lstat(path).st_birthtime


def links_below(root: Path) -> list[tuple[str, str]]:
    """(link path, target path) of every link below root; links are not followed."""
    links = []
    for folder, subfolders, files in os.walk(root):
        follow = []
        for name in subfolders + files:
            path = os.path.join(folder, name)
            if is_link(path):
                try:
                    target = os.readlink(path)
                except OSError:
                    continue
                if target.startswith('\\\\?\\'):
                    target = target[4:]
                links.append((norm(path), norm(os.path.join(folder, target))))
            elif name in subfolders and name not in NO_LINK_SCAN:
                follow.append(name)
        subfolders[:] = follow
    return links


def scheduled_task_text() -> str:
    """The scheduled task definitions as one lower-case text; empty when they cannot be read."""
    result = subprocess.run(['schtasks', '/Query', '/XML'], capture_output=True)
    return os.path.normcase(result.stdout.decode('mbcs', errors='replace')) if result.returncode == 0 else ''


def process_running(image: str) -> bool:
    result = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq ' + image, '/NH'], capture_output=True)
    return image.lower() in result.stdout.decode('mbcs', errors='replace').lower()


def plan(root: Path, days: float, tasks: str, review_open: bool,
         items: list[tuple[str, str]], pushed: set[str] = frozenset(),
         pushed_at: float = 0.0, cohort_open: bool = False) -> tuple[list[Path], list[tuple[Path, str]]]:
    """(units to remove, [(old unit kept, reason)])."""
    scratch = root / 'LCM_Inventory' / 'scratch'
    all_units = units(scratch)
    keys = {unit: norm(str(unit)) for unit in all_units}
    links = links_below(root)
    limit = time.time() - days * 86400
    remove, kept = set(), []
    for unit in all_units:
        rel = unit.relative_to(scratch).as_posix()
        item = referring_item(unit, scratch, items)
        if item:
            kept.append((unit, 'referred to by unfinished ' + item))
            continue
        name = re.search(r'(?<![a-z])(?:crp|bug)-?(\d+)', unit.name.lower())
        if rel.split('/')[0] in BACKUP_FOLDERS:
            expired = newest_time(unit) < pushed_at
        else:
            expired = newest_time(unit) < limit or bool(name and name.group(1) in pushed)
        if not expired:
            continue
        if rel in KEEP:
            kept.append((unit, 'always kept'))
        elif cohort_open and rel.startswith(('BC_Review/BCR-Cohort-', 'BC_Review/COH-')):
            kept.append((unit, 'a cohort is open'))
        elif review_open and rel.startswith('BC_Review/'):
            kept.append((unit, 'Beyond Compare is running'))
        elif keys[unit] + os.sep in tasks or keys[unit] + '"' in tasks or keys[unit] + '<' in tasks:
            kept.append((unit, 'used by a scheduled task'))
        else:
            remove.add(unit)

    def linking_units(unit):
        """Units (or None for a place outside scratch) holding a link into unit."""
        users = set()
        for link, target in links:
            if inside(target, keys[unit]) and not inside(link, keys[unit]):
                users.add(next((u for u in all_units if inside(link, keys[u])), None))
        return users

    changed = True
    while changed:
        changed = False
        for unit in all_units:
            users = linking_units(unit)
            if unit in remove and users - remove:
                remove.discard(unit)
                kept.append((unit, 'a remaining link points into it'))
                changed = True
            elif (unit not in remove and users and not users - remove and unit.relative_to(scratch).as_posix() not in KEEP
                  and not any(u == unit for u, _ in kept)):
                remove.add(unit)
                changed = True
    return sorted(remove), kept


def open_item_texts(root: Path) -> list[tuple[str, str]]:
    """(ID, lower-case text with forward slashes) of every unfinished proposal: its ledger row, its bundle documents in
    any repository and its item texts. Every state except FINISHED counts as unfinished."""
    inventory = root / 'LCM_Inventory'
    con = sqlite3.connect('file:' + (inventory / 'data' / 'proposals' / 'proposals.db').as_posix() + '?mode=ro', uri=True)
    con.row_factory = sqlite3.Row
    try:
        rows = [dict(row) for row in con.execute('SELECT * FROM proposals')]
    finally:
        con.close()
    repositories = [p for p in root.iterdir() if p.is_dir() and not is_link(str(p))]
    items = []
    for row in rows:
        if str(row.get('state')).lower() in FINISHED:
            continue
        number = '{0:03d}_'.format(int(row['id']))
        texts = [str(value) for value in row.values() if value is not None]
        folders = [f for repo in repositories for f in (repo / 'docs' / 'Proposals').glob(number + '*')]
        folders += list((inventory / 'docs' / 'Proposals' / '_blobs').glob(number + '*'))
        for folder in folders:
            texts += [p.read_text(encoding='utf-8', errors='replace') for p in folder.rglob('*.md')]
        items.append((str(row.get('crp_id') or 'CRP-' + number[:-1]), slashed('\n'.join(texts))))
    return items


def slashed(text: str) -> str:
    return re.sub(r'\\+', '/', text).lower()


def pushed_items(root: Path) -> set[str]:
    """Numbers of the proposals that are pushed."""
    db = root / 'LCM_Inventory' / 'data' / 'proposals' / 'proposals.db'
    con = sqlite3.connect('file:' + db.as_posix() + '?mode=ro', uri=True)
    try:
        return {str(row[0]) for row in con.execute("SELECT id FROM proposals WHERE lower(state) = 'pushed'")}
    finally:
        con.close()


def open_cohort(root: Path) -> bool:
    """True while a review cohort is not closed."""
    db = root / 'LCM_Inventory' / 'data' / 'proposals' / 'proposals.db'
    con = sqlite3.connect('file:' + db.as_posix() + '?mode=ro', uri=True)
    try:
        return con.execute("SELECT count(*) FROM review_cohorts WHERE lower(state) <> 'closed'").fetchone()[0] > 0
    finally:
        con.close()


def last_push_time(root: Path) -> float:
    """Time of the last executed push from the CM activity log; 0 when none is recorded."""
    log = root / 'LCM_Inventory' / 'logs' / 'cm_activity.log'
    if not log.is_file():
        return 0.0
    stamps = re.findall(r'(?m)^\[(\d{4}-\d\d-\d\d \d\d:\d\d:\d\d)\].*PUSH_EXECUTED', log.read_text(encoding='utf-8', errors='replace'))
    return time.mktime(time.strptime(max(stamps), '%Y-%m-%d %H:%M:%S')) if stamps else 0.0


def referring_item(unit: Path, scratch: Path, items: list[tuple[str, str]]) -> str | None:
    """ID of an unfinished proposal that refers to the unit: by its path below scratch, by the file name of a loose
    file, or because the unit is named after it."""
    rel = slashed(unit.relative_to(scratch).as_posix())
    patterns = [r'scratch/' + re.escape(rel) + r'(?![\w-])']
    if unit.is_file():
        patterns.append(r'(?<![\w.-])' + re.escape(unit.name.lower()) + r'(?![\w-])')
    name = unit.name.lower()
    for item_id, text in items:
        number = item_id.rsplit('-', 1)[-1]
        named_after = re.search(r'(?<![a-z])(crp|bug)-?' + number + r'(?!\d)', name)
        if named_after or any(re.search(pattern, text) for pattern in patterns):
            return item_id
    return None


def size_of(path: Path) -> int:
    if is_link(str(path)):
        return 0
    if path.is_file():
        return path.stat().st_size
    total = 0
    for folder, subfolders, files in os.walk(path):
        subfolders[:] = [s for s in subfolders if not is_link(os.path.join(folder, s))]
        total += sum(os.lstat(os.path.join(folder, n)).st_size for n in files)
    return total


def writable_retry(function, path, _error):
    os.chmod(path, stat.S_IWRITE)
    function(path)


def delete(path: Path) -> None:
    if os.path.isjunction(path) or (os.path.islink(path) and os.path.isdir(path)):
        os.rmdir(path)
    elif os.path.islink(path) or path.is_file():
        if not os.path.islink(path):
            os.chmod(path, stat.S_IWRITE)
        path.unlink()
    else:
        shutil.rmtree(path, onexc=writable_retry)


def drop_worktree_entries(root: Path, removed: list[Path]) -> list[str]:
    """Removes the git worktree entries whose folder lay inside a removed item; every other entry stays."""
    folders = [norm(str(p)) for p in removed]
    dropped = []
    for repo in [root] + [p for p in root.iterdir() if p.is_dir() and not is_link(str(p))]:
        entries = repo / '.git' / 'worktrees'
        for entry in sorted(entries.iterdir()) if entries.is_dir() else []:
            gitdir = entry / 'gitdir'
            if (entry / 'locked').exists() or not gitdir.is_file():
                continue
            target = gitdir.read_text(encoding='utf-8').strip()
            place = norm(os.path.join(str(entry), target))
            if any(inside(place, folder) for folder in folders) and not os.path.exists(place):
                shutil.rmtree(entry, onexc=writable_retry)
                dropped.append(repo.name + '/' + entry.name)
    return dropped


def main() -> int:
    parser = argparse.ArgumentParser(description='Remove old, unused temporary items of LCM_Inventory/scratch.')
    parser.add_argument('--apply', action='store_true', help='remove; without it only the plan is printed')
    parser.add_argument('--days', type=float, default=7, help='age limit in days (default 7)')
    parser.add_argument('--root', type=Path, default=default_root(), help='workspace root')
    args = parser.parse_args()
    root = args.root.resolve()
    scratch = root / 'LCM_Inventory' / 'scratch'
    if not scratch.is_dir():
        print('[OK] no scratch folder')
        return 0
    tasks = scheduled_task_text()
    if not tasks:
        print('[ERROR] scheduled tasks cannot be read; nothing removed')
        return 1
    remove, kept = plan(root, args.days, tasks, process_running('BCompare.exe'), open_item_texts(root),
                        pushed_items(root), last_push_time(root), open_cohort(root))
    lines = ['{0} (age limit {1:g} days): {2} item(s)'.format('Removing' if args.apply else 'Would remove', args.days,
                                                             len(remove))]
    total, failed, gone = 0, 0, []
    for unit in remove:
        size = size_of(unit)
        state = 'removed' if args.apply else 'remove'
        if args.apply:
            try:
                delete(unit)
                gone.append(unit)
            except OSError as error:
                state, size, failed = 'FAILED (' + str(error.strerror) + ')', 0, failed + 1
        total += size
        lines.append('  {0}: {1}'.format(state, unit.relative_to(scratch).as_posix()))
    lines += ['  kept: {0} ({1})'.format(u.relative_to(scratch).as_posix(), why) for u, why in kept]
    lines.append('[SUMMARY] lcm_scratch_cleanup 10.8.0: {0} item(s), {1:.1f} MB, {2} failed'.format(
        len(remove), total / 1048576, failed))
    if args.apply:
        lines += ['  git worktree entry dropped: ' + e for e in drop_worktree_entries(root, gone)]
        log_dir = root / 'LCM_Inventory' / 'data' / 'logs' / 'lcm'
        log_dir.mkdir(parents=True, exist_ok=True)
        log = log_dir / ('lcm_scratch_cleanup-' + time.strftime('%Y%m%d_%H%M%S') + '.log')
        log.write_text('\n'.join(lines) + '\n', encoding='utf-8', newline='\n')
        lines.append('Log: ' + log.relative_to(root).as_posix())
    print('\n'.join(lines))
    return 1 if failed else 0


if __name__ == '__main__':
    sys.exit(main())
