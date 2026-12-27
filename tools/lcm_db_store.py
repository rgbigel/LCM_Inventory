#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_db_store.py
Purpose: Generic store engine of the LCM SQLite stores: publish projection (dump at push), rebuild (restore at pull),
         restructuring backups (before a schema change or a rebuild; purged by COMPLETE) and the consistency check
         between table rows and their text files.
Path: LCM_Inventory/tools/lcm_db_store.py
Authors: Rolf, Claude
Version: 10.8.5
Status: Production Engine
Date: 2026-12-12 18:39:57
Implementation Choices (CRP-358, operator 2026-12-01 option A): one tool for every store replaces the hand-written
proposals dump, the separate strategies.sql, the tools.db dump/restore and tools/lcm_db_backup.py (absorbed). The
projection is generic (every table, index and view of sqlite_master, rows in rowid order, no generation timestamp)
so that an unchanged store gives an unchanged .sql file. Restore builds a new database next to the target, checks
it, writes a restructuring backup of the old one and replaces it atomically. Text files (docs/Proposals/_blobs/) are
internal representations of table columns: committed by the push with the .sql files, exempt from review
(operator 2026-12-01); check verifies both link directions.
Implementation Choices (CRP-358 closing part, 2026-12-09): purge deletes only the backups of the items being completed
(--items CRP-358,BUG-393: label prefix crp358-, bug393-); untagged backups (automatic ones before a schema change or a
rebuild at pull) stay and are reported. Before, every COMPLETE deleted every backup, also those of a restructuring
item that was not completed (CRP-358 dumps deleted by the BUG-395 completion, restored from the baseline).
Implementation Choices (BUG-401 revision, 2026-12-12): the [PURGE] report line moved into the purge branch; it ran
after every action and ended dump/check runs (pre-push SQL projection) with UnboundLocalError.
Implementation Choices (BUG-460): after a git operation changed a projection, `after-git` compares the database with
that file (the local metadata stamp aside). Equal: nothing to do. Different: the operator chooses (rebuild, keep, show
the differences); without a terminal the database is kept and the choices are printed. Nothing is overwritten unasked.
Caveats: the schema dry run of guarded_schema_setup copies the schema only (no rows); a setup step whose schema
effect depends on row content would not be detected (none exists today).
"""

import argparse
import glob
import os
import sqlite3
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WORKSPACE_ROOT = os.path.dirname(REPO_ROOT)
BACKUP_DIR = os.path.join(REPO_ROOT, "scratch", "db-backups")

# Store registry: database, publish projection, a table that must not be empty after a rebuild, and the
# row <-> text-file link (table, key columns, file column, text root relative to the git root).
STORES = {
    "proposals": {
        "db": os.path.join(REPO_ROOT, "data", "proposals", "proposals.db"),
        "sql": os.path.join(REPO_ROOT, "data", "proposals", "proposals.sql"),
        "required_table": "proposals",
        "texts": {
            "table": "proposal_texts",
            "keys": ("crp_id", "column_name"),
            "file_column": "file_path",
            "root": "LCM_Inventory/docs/Proposals/_blobs",
            "frontmatter": ("CRP-ID", "column_name"),
        },
    },
    "tools": {
        "db": os.path.join(REPO_ROOT, "data", "tools", "tools.db"),
        "sql": os.path.join(REPO_ROOT, "data", "tools", "tools.sql"),
        "required_table": "tools",
        "texts": None,
    },
}


# --------------------------------------------------------------------------- restructuring backups

def schema_text(conn):
    """Normalized schema of a database (every object's SQL, ordered)."""
    rows = conn.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' ORDER BY type, name"
    ).fetchall()
    return "\n".join(f"{t}|{n}|{' '.join(s.split())}" for t, n, s in rows)


def schema_only_copy(conn):
    """In-memory database holding the same tables, indexes and views (no rows)."""
    mem = sqlite3.connect(":memory:")
    objects = conn.execute(
        "SELECT type, sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' "
        "ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 WHEN 'view' THEN 2 ELSE 3 END"
    ).fetchall()
    for _, sql in objects:
        mem.execute(sql)
    mem.commit()
    return mem


def write_backup(db_path, label):
    """Writes a full SQL backup of db_path to scratch/db-backups/; raises on any failure (callers stop then)."""
    os.makedirs(BACKUP_DIR, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    target = os.path.join(BACKUP_DIR, f"{label}-{stamp}.sql")
    temp = target + ".tmp"
    conn = sqlite3.connect(db_path)
    try:
        with open(temp, "w", encoding="utf-8", newline="\n") as f:
            for line in conn.iterdump():
                f.write(line + "\n")
    finally:
        conn.close()
    os.replace(temp, target)
    return target


def guarded_schema_setup(db_path, setup_fn, label):
    """Runs setup_fn(conn) on db_path; when it would change the schema, writes a backup first.
    Returns the backup path or None."""
    backup = None
    if os.path.exists(db_path) and os.path.getsize(db_path) > 0:
        real = sqlite3.connect(db_path)
        try:
            before = schema_text(real)
            mem = schema_only_copy(real)
        finally:
            real.close()
        try:
            setup_fn(mem)
            mem.commit()
            after = schema_text(mem)
        finally:
            mem.close()
        if after != before:
            backup = write_backup(db_path, label)
            print(f"[BACKUP] schema change ahead: {backup}", file=sys.stderr)
    conn = sqlite3.connect(db_path)
    try:
        setup_fn(conn)
        conn.commit()
    finally:
        conn.close()
    return backup


def list_backups():
    return sorted(glob.glob(os.path.join(BACKUP_DIR, "*.sql")))


def item_tag(item_id):
    """Backup label prefix of an item: CRP-358 -> crp358-, BUG-393 -> bug393-."""
    return item_id.strip().lower().replace("-", "") + "-"


def purge_backups(items):
    """Deletes the restructuring backups of the given items (called by COMPLETE after a successful completion);
    returns (deleted, kept). Untagged backups and backups of other items are kept."""
    tags = tuple(item_tag(i) for i in items if i.strip())
    deleted, kept = 0, 0
    for f in list_backups():
        if tags and os.path.basename(f).lower().startswith(tags):
            os.remove(f)
            deleted += 1
        else:
            kept += 1
    return deleted, kept


# --------------------------------------------------------------------------- publish projection

def sql_literal(val):
    if val is None:
        return "NULL"
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, (int, float)):
        return repr(val)
    if isinstance(val, bytes):
        return "X'" + val.hex() + "'"
    return "'" + str(val).replace("'", "''") + "'"


def projection_lines(conn, title):
    """Generic, deterministic projection: tables (schema + rows in rowid order), then indexes, views, triggers."""
    lines = [
        f"-- {title}: publish projection (rebuild from the remote; written by tools/lcm_db_store.py)",
        "",
        "PRAGMA foreign_keys=OFF;",
        "BEGIN TRANSACTION;",
        "",
    ]
    objects = conn.execute(
        "SELECT type, name, sql FROM sqlite_master WHERE sql IS NOT NULL AND name NOT LIKE 'sqlite_%' "
        "ORDER BY CASE type WHEN 'table' THEN 0 WHEN 'index' THEN 1 WHEN 'view' THEN 2 ELSE 3 END, name"
    ).fetchall()
    for obj_type, name, sql in objects:
        lines.append(f"-- {obj_type}: {name}")
        lines.append(sql + ";")
        if obj_type == "table":
            cols = [c[1] for c in conn.execute(f'PRAGMA table_info("{name}")')]
            col_list = ", ".join(f'"{c}"' for c in cols)
            for row in conn.execute(f'SELECT {col_list} FROM "{name}" ORDER BY rowid ASC'):
                lines.append(f'INSERT INTO "{name}" ({col_list}) VALUES (' + ", ".join(sql_literal(v) for v in row) + ");")
        lines.append("")
    lines.append("COMMIT;")
    lines.append("")
    return lines


def dump(store, silent=False, db_path=None, sql_path=None):
    """Writes the publish projection of a store (db_path / sql_path override the registry, e.g. for tests)."""
    cfg = dict(STORES[store], db=db_path or STORES[store]["db"], sql=sql_path or STORES[store]["sql"])
    from pathlib import Path
    conn = sqlite3.connect(Path(cfg["db"]).resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    try:
        lines = projection_lines(conn, f"LCM {store} store")
    finally:
        conn.close()
    temp = cfg["sql"] + ".tmp"
    with open(temp, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    os.replace(temp, cfg["sql"])
    if not silent:
        print(f"[DUMP] {store}: {cfg['sql']}")
    return cfg["sql"]


# --------------------------------------------------------------------------- rebuild

def restore(store, silent=False, metadata=None, db_path=None, sql_path=None):
    """Rebuilds the store from its projection: new database next to the target, sanity check, backup of the old
    database, atomic replace. metadata: rows for _lcm_db_metadata (local environment stamp) when that table exists;
    db_path / sql_path override the registry (e.g. for tests)."""
    cfg = dict(STORES[store], db=db_path or STORES[store]["db"], sql=sql_path or STORES[store]["sql"])
    if not os.path.exists(cfg["sql"]):
        raise FileNotFoundError(f"Publish projection not found: {cfg['sql']}")
    with open(cfg["sql"], "r", encoding="utf-8") as f:
        script = f.read()
    temp_path = cfg["db"] + ".restore-tmp"
    if os.path.exists(temp_path):
        os.remove(temp_path)
    conn = sqlite3.connect(temp_path)
    try:
        conn.executescript(script)
        count = conn.execute(f'SELECT COUNT(*) FROM "{cfg["required_table"]}"').fetchone()[0]
        if count == 0:
            raise ValueError(f"restore refused: the projection holds no rows in {cfg['required_table']}")
        has_meta = conn.execute(
            "SELECT 1 FROM sqlite_master WHERE type='table' AND name='_lcm_db_metadata'").fetchone()
        if has_meta:
            stamp = dict(metadata or {})
            stamp["hydrated_at"] = datetime.now().isoformat()
            conn.executemany("INSERT OR REPLACE INTO _lcm_db_metadata (key, value) VALUES (?, ?)", list(stamp.items()))
        conn.commit()
    except Exception:
        conn.close()
        os.remove(temp_path)
        raise
    conn.close()
    if os.path.exists(cfg["db"]) and os.path.getsize(cfg["db"]) > 0:
        write_backup(cfg["db"], f"{store}-before-restore")
    os.replace(temp_path, cfg["db"])
    if not silent:
        print(f"[RESTORE] {store}: {count} {cfg['required_table']} rows from {cfg['sql']}")
    return count


def content_lines(lines):
    """Projection lines without the local metadata stamp, which differs on every machine and rebuild."""
    return [line for line in lines if not line.startswith('INSERT INTO "_lcm_db_metadata"')]


def differences(store, db_path=None, sql_path=None):
    """(lines only in the database, lines only in the projection file)."""
    conn = sqlite3.connect(db_path or STORES[store]["db"])
    try:
        current = content_lines("\n".join(projection_lines(conn, f"LCM {store} store")).splitlines())
    finally:
        conn.close()
    with open(sql_path or STORES[store]["sql"], "r", encoding="utf-8") as handle:
        wanted = content_lines(handle.read().splitlines())
    have, want = set(current), set(wanted)
    return [line for line in current if line not in want], [line for line in wanted if line not in have]


def after_git(store, ask=None, db_path=None, sql_path=None, silent=False):
    """Database against the projection git just changed. ask: function returning the operator's answer, None without
    a terminal. Returns 'same', 'rebuilt' or 'kept'."""
    db = db_path or STORES[store]["db"]

    def rebuild():
        restore(store, silent=silent, db_path=db_path, sql_path=sql_path,
                metadata={"workspace_root": WORKSPACE_ROOT, "workspace_role": "LIVE"})
        return "rebuilt"

    if not os.path.exists(db) or os.path.getsize(db) == 0:
        return rebuild()
    only_db, only_sql = differences(store, db_path, sql_path)
    if not only_db and not only_sql:
        return "same"
    print(f"[WARNING] {store}.db differs from {store}.sql: {len(only_db)} line(s) only in the database, "
          f"{len(only_sql)} only in the file.", file=sys.stderr)
    command = f"python -I tools/lcm_db_store.py --action restore --store {store}"
    consequence = (f"Keeping: {store}.sql stays as it is for now, but the next export (push) overwrites it with the "
                   "database; its content then remains only in git history.")
    print(consequence, file=sys.stderr)
    while ask:
        answer = ask("[R]ebuild the database from the file (a backup is written), [S]how the differences, "
                     "[K]eep the database (default): ").strip().lower()
        if answer == "r":
            return rebuild()
        if answer != "s":
            return "kept"
        for title, lines in (("only in the database", only_db), ("only in the file", only_sql)):
            print(f"--- {title}", file=sys.stderr)
            for line in lines[:20]:
                print("  " + line[:200], file=sys.stderr)
    print(f"[KEPT] {store}.db is unchanged. Your choices: rebuild it from the file ({command}; a backup is written), "
          "or keep it (nothing to do).", file=sys.stderr)
    return "kept"


def terminal_answer(prompt):
    """One answer from the terminal; empty (keep) when none can be read."""
    print(prompt, end="", file=sys.stderr, flush=True)
    try:
        return sys.stdin.readline()
    except (OSError, KeyboardInterrupt):
        return ""


# --------------------------------------------------------------------------- consistency

def read_frontmatter(path):
    """Returns the frontmatter dict of a text file (simple 'key: value' lines between --- fences)."""
    import json
    with open(path, "r", encoding="utf-8", newline="") as f:
        first = f.readline()
        if first != "---\n":
            return None
        meta = {}
        for line in f:
            if line == "---\n":
                return meta
            key, _, value = line.rstrip("\n").partition(": ")
            value = value.strip()
            if value.startswith('"'):
                value = json.loads(value)
            meta[key] = value
    return None


def check(store, silent=False):
    """Row <-> text-file links: every row names an existing file whose frontmatter names the row; every file under
    the text root is named by a row. Returns the list of problems."""
    cfg = STORES[store]
    texts = cfg["texts"]
    problems = []
    if not texts:
        return problems
    conn = sqlite3.connect(cfg["db"])
    try:
        if not conn.execute("SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (texts["table"],)).fetchone():
            return problems
        cols = ", ".join(list(texts["keys"]) + [texts["file_column"]])
        rows = conn.execute(f'SELECT {cols} FROM "{texts["table"]}"').fetchall()
    finally:
        conn.close()
    named = set()
    for row in rows:
        keys, rel = row[:-1], row[-1]
        named.add(os.path.normcase(os.path.normpath(rel)))
        path = os.path.join(WORKSPACE_ROOT, rel)
        if not os.path.exists(path):
            problems.append(f"missing file {rel} for {keys}")
            continue
        meta = read_frontmatter(path) if path.endswith(".md") else None
        if path.endswith(".md"):
            want = dict(zip(texts["frontmatter"], keys))
            if not meta or any(meta.get(k) != v for k, v in want.items()):
                problems.append(f"frontmatter of {rel} does not name {keys}")
    root = os.path.join(WORKSPACE_ROOT, texts["root"])
    if os.path.isdir(root):
        for dirpath, _, files in os.walk(root):
            for name in files:
                rel = os.path.relpath(os.path.join(dirpath, name), WORKSPACE_ROOT)
                if os.path.normcase(os.path.normpath(rel)) not in named:
                    problems.append(f"file {rel.replace(os.sep, '/')} is named by no row")
    if not silent:
        if problems:
            print(f"[CHECK] {store}: {len(problems)} problem(s)")
            for p in problems:
                print(f"  - {p}")
        else:
            print(f"[CHECK] {store}: {len(rows)} text link(s) consistent")
    return problems


def main():
    parser = argparse.ArgumentParser(description="LCM SQLite store engine (CRP-358): dump, restore, check, backups")
    parser.add_argument("--action", required=True, choices=["dump", "restore", "check", "backup", "list", "purge", "after-git"])
    parser.add_argument("--store", choices=sorted(STORES) + ["all"], default="all")
    parser.add_argument("--label", default="manual", help="backup: label of the backup file")
    parser.add_argument("--items", default="", help="purge: comma-separated item IDs whose backups are deleted (CRP-358)")
    parser.add_argument("--ask", action="store_true", help="after-git: ask on the terminal what to do")
    parser.add_argument("--silent", action="store_true")
    args = parser.parse_args()
    stores = sorted(STORES) if args.store == "all" else [args.store]

    if args.action == "dump":
        for s in stores:
            dump(s, silent=args.silent)
    elif args.action == "restore":
        for s in stores:
            restore(s, silent=args.silent, metadata={"workspace_root": WORKSPACE_ROOT, "workspace_role": "LIVE"})
            if check(s, silent=args.silent):
                sys.exit(1)
    elif args.action == "after-git":
        for s in stores:
            after_git(s, ask=terminal_answer if args.ask else None, silent=args.silent)
    elif args.action == "check":
        bad = [s for s in stores if check(s, silent=args.silent)]
        sys.exit(1 if bad else 0)
    elif args.action == "backup":
        for s in stores:
            print(write_backup(STORES[s]["db"], f"{args.label}-{s}"))
    elif args.action == "list":
        for f in list_backups():
            print(f)
    elif args.action == "purge":
        deleted, kept = purge_backups(args.items.split(","))
        # BUG-401 revision: the report belongs to the purge branch; outside it every other action ended with UnboundLocalError
        print(f"[PURGE] {deleted} restructuring backup(s) of {args.items or 'no item'} deleted from {BACKUP_DIR}; {kept} kept")


if __name__ == "__main__":
    main()
