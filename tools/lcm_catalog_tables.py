#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_catalog_tables.py
Purpose: Governance catalog tables of proposals.db that ProposalManager formerly held as code: item kinds (CRP / BUG
         defaults), document templates (Markdown files linked both ways with document_templates) and the App catalog
         (apps, app_constituents, app_contracts; replaces data/catalog/apps.json). Export for the PowerShell accessors,
         import of item kinds and of an App scan, and the two-way template link check.
Path: LCM_Inventory/tools/lcm_catalog_tables.py
Authors: Rolf, Claude
Version: 10.8.1
Status: Production Engine
Date: 2026-12-14 13:20:00
Implementation Choices (CRP-398 T2-T4): storage rules of CRP-358: no blobs in tables, texts as files linked both ways
(document_templates row -> file; file frontmatter template_id + kind -> row), schema changes behind the restructuring
backup (lcm_db_store.guarded_schema_setup), no column dropped. Template files live in
LCM_Inventory/docs/DataDesign-Proposals/blobs/templates/<template_id>.md (storage rule 3, texts not tied to an item);
the body is the text after the frontmatter without the final newline (same convention as docs/Proposals/_blobs/), so
leading and trailing blank lines of a template are kept exactly. An App scan replaces the rows of the scanned
repositories only; the other repositories keep their rows (apps.json kept only the last scan).
Caveats: --db-path selects another database (sandbox workspaces, tests); templates always come from this repository.
"""

import argparse
import json
import os
import sqlite3
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helper also under -I
from lcm_db_store import STORES, WORKSPACE_ROOT, guarded_schema_setup  # noqa: E402

DB_PATH = STORES["proposals"]["db"]
TEMPLATE_ROOT = "LCM_Inventory/docs/DataDesign-Proposals/blobs/templates"  # relative to the git root
DOC_LAYOUTS = ("MasterRoot", "Directory", "InDocument")

SCHEMA = """
CREATE TABLE IF NOT EXISTS item_kinds (
    kind             TEXT PRIMARY KEY,
    id_prefix        TEXT NOT NULL UNIQUE,
    default_priority INTEGER NOT NULL CHECK (default_priority BETWEEN 0 AND 10),
    flow_mode        TEXT NOT NULL CHECK (flow_mode IN ('standard', 'doit')),
    always_proceed   INTEGER NOT NULL CHECK (always_proceed IN (0, 1)),
    bundle_kind      TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS document_templates (
    template_id TEXT PRIMARY KEY,
    kind        TEXT NOT NULL,
    file_path   TEXT NOT NULL UNIQUE
);
CREATE TABLE IF NOT EXISTS apps (
    repo         TEXT NOT NULL,
    number       INTEGER NOT NULL CHECK (number >= 0),
    app_id       TEXT NOT NULL,
    title        TEXT NOT NULL,
    doc_layout   TEXT NOT NULL CHECK (doc_layout IN ('MasterRoot', 'Directory', 'InDocument')),
    directory    TEXT NOT NULL,
    arch_defined INTEGER NOT NULL CHECK (arch_defined IN (0, 1)),
    req_defined  INTEGER NOT NULL CHECK (req_defined IN (0, 1)),
    impl_defined INTEGER NOT NULL CHECK (impl_defined IN (0, 1)),
    is_master    INTEGER NOT NULL CHECK (is_master IN (0, 1)),
    synced_at    TEXT NOT NULL,
    PRIMARY KEY (repo, number)
);
CREATE TABLE IF NOT EXISTS app_constituents (
    repo        TEXT NOT NULL,
    number      INTEGER NOT NULL,
    seq         INTEGER NOT NULL,
    path        TEXT NOT NULL,
    role        TEXT NOT NULL,
    entrypoints TEXT NOT NULL,
    test_suite  TEXT NOT NULL,
    PRIMARY KEY (repo, number, seq),
    FOREIGN KEY (repo, number) REFERENCES apps (repo, number) ON DELETE CASCADE
);
CREATE TABLE IF NOT EXISTS app_contracts (
    repo          TEXT NOT NULL,
    number        INTEGER NOT NULL,
    contract_name TEXT NOT NULL,
    contract_kind TEXT NOT NULL,
    description   TEXT,
    PRIMARY KEY (repo, number, contract_name),
    FOREIGN KEY (repo, number) REFERENCES apps (repo, number) ON DELETE CASCADE
);
"""


class LinkError(Exception):
    pass


def setup_schema(conn):
    conn.executescript(SCHEMA)


def connect(db_path):
    os.makedirs(os.path.dirname(os.path.abspath(db_path)), exist_ok=True)
    guarded_schema_setup(db_path, setup_schema, "proposals-crp398-catalog")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


# ----------------------------------------------------------------------------------------------- templates

def template_dir():
    return os.path.join(WORKSPACE_ROOT, *TEMPLATE_ROOT.split("/"))


def read_template_file(path):
    """(frontmatter dict, body); body = text after the frontmatter without the final newline."""
    with open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    if not content.startswith("---\n"):
        raise LinkError(f"template file without frontmatter: {path}")
    end = content.index("\n---\n", 3)
    meta = {}
    for line in content[4:end].split("\n"):
        key, _, value = line.partition(":")
        meta[key.strip()] = value.strip()
    body = content[end + 5:]
    if not body.endswith("\n"):
        raise LinkError(f"template file without final newline: {path}")
    return meta, body[:-1]


def template_rows_from_files():
    rows = []
    folder = template_dir()
    if not os.path.isdir(folder):
        return rows
    for name in sorted(os.listdir(folder)):
        if not name.endswith(".md"):
            continue
        meta, _ = read_template_file(os.path.join(folder, name))
        tid = meta.get("template_id", "")
        if tid + ".md" != name or not meta.get("kind"):
            raise LinkError(f"template file {name}: frontmatter template_id must equal the file name, kind must be set")
        rows.append((tid, meta["kind"], f"{TEMPLATE_ROOT}/{name}"))
    return rows


def sync_templates(db_path=DB_PATH):
    """Registers every template file (rows follow the files on disk; local disk first)."""
    rows = template_rows_from_files()
    conn = connect(db_path)
    try:
        with conn:
            conn.execute("DELETE FROM document_templates")
            conn.executemany("INSERT INTO document_templates VALUES (?, ?, ?)", rows)
    finally:
        conn.close()
    return len(rows)


def check_templates(db_path=DB_PATH):
    problems = []
    conn = connect(db_path)
    try:
        stored = {r[0]: (r[1], r[2]) for r in conn.execute("SELECT template_id, kind, file_path FROM document_templates")}
    finally:
        conn.close()
    try:
        files = {r[0]: (r[1], r[2]) for r in template_rows_from_files()}
    except LinkError as exc:
        return [str(exc)]
    for tid in sorted(set(stored) | set(files)):
        if tid not in files:
            problems.append(f"document_templates row without file: {tid} ({stored[tid][1]})")
        elif tid not in stored:
            problems.append(f"template file without document_templates row: {files[tid][1]}")
        elif stored[tid] != files[tid]:
            problems.append(f"template {tid}: row {stored[tid]} differs from file {files[tid]}")
    return problems


# ------------------------------------------------------------------------------------------------- export

def export_catalog(db_path=DB_PATH):
    conn = connect(db_path)
    try:
        kinds = {r[0]: {"kind": r[0], "id_prefix": r[1], "default_priority": r[2], "flow_mode": r[3],
                        "always_proceed": bool(r[4]), "bundle_kind": r[5]}
                 for r in conn.execute("SELECT kind, id_prefix, default_priority, flow_mode, always_proceed, bundle_kind "
                                       "FROM item_kinds ORDER BY kind")}
        templates = {r[0]: {"template_id": r[0], "kind": r[1], "file_path": r[2],
                            "full_path": os.path.join(WORKSPACE_ROOT, *r[2].split("/"))}
                     for r in conn.execute("SELECT template_id, kind, file_path FROM document_templates ORDER BY template_id")}
        return {"item_kinds": kinds, "document_templates": templates}
    finally:
        conn.close()


def export_apps(db_path=DB_PATH, repos=None):
    """The App catalog in the former apps.json shape (title, updated_at, total_apps, apps)."""
    conn = connect(db_path)
    try:
        where, args = "", []
        if repos:
            where = " WHERE repo IN (" + ",".join("?" * len(repos)) + ")"
            args = list(repos)
        apps = []
        latest = ""
        constituents = {}
        for r in conn.execute("SELECT repo, number, path, role, entrypoints, test_suite FROM app_constituents"
                              + where + " ORDER BY repo, number, seq", args):
            constituents.setdefault((r[0], r[1]), []).append(
                {"Path": r[2], "Role": r[3], "Entrypoints": r[4], "TestSuite": r[5]})
        for r in conn.execute("SELECT repo, number, app_id, title, doc_layout, directory, arch_defined, req_defined, "
                              "impl_defined, is_master, synced_at FROM apps" + where
                              + " ORDER BY repo COLLATE NOCASE, number", args):
            entry = {"id": r[2], "number": r[1], "title": r[3], "repo": r[0], "doc_layout": r[4], "directory": r[5],
                     "arch_defined": bool(r[6]), "req_defined": bool(r[7]), "impl_defined": bool(r[8])}
            if r[9]:
                entry["is_master"] = True
            entry["constituents"] = constituents.get((r[0], r[1]), [])
            apps.append(entry)
            latest = max(latest, r[10])
        return {"title": "LCM Workspace App-Centric Architecture Catalog", "updated_at": latest or None,
                "total_apps": len(apps), "apps": apps}
    finally:
        conn.close()


# ------------------------------------------------------------------------------------------------- import

def import_kinds(doc, db_path=DB_PATH):
    conn = connect(db_path)
    try:
        with conn:
            for k in doc["item_kinds"]:
                conn.execute("INSERT OR REPLACE INTO item_kinds VALUES (?, ?, ?, ?, ?, ?)",
                             (k["kind"], k["id_prefix"], int(k["default_priority"]), k["flow_mode"],
                              1 if k["always_proceed"] else 0, k["bundle_kind"]))
    finally:
        conn.close()


def import_apps(doc, db_path=DB_PATH):
    """doc = {"all": bool, "repos": [names scanned], "apps": [entries in the apps.json shape]}; replaces the rows of the
    scanned repositories (and of every repository an entry names; with all = true of every catalogued repository)."""
    repos = set(doc.get("repos", [])) | {a["repo"] for a in doc.get("apps", [])}
    now = datetime.now().strftime("%Y-%m-%dT%H:%M:%S")
    conn = connect(db_path)
    try:
        if doc.get("all"):  # a scan of every repository replaces the whole catalog
            repos |= {r[0] for r in conn.execute("SELECT DISTINCT repo FROM apps")}
        with conn:
            for repo in repos:
                conn.execute("DELETE FROM app_constituents WHERE repo = ?", (repo,))
                conn.execute("DELETE FROM app_contracts WHERE repo = ? AND number NOT IN "
                             "(SELECT number FROM apps WHERE repo = ?)", (repo, repo))
            for a in doc.get("apps", []):
                if a["doc_layout"] not in DOC_LAYOUTS:
                    raise ValueError(f"unknown doc_layout '{a['doc_layout']}' ({a['repo']} {a['id']})")
                conn.execute(
                    "INSERT INTO apps VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?) ON CONFLICT (repo, number) DO UPDATE SET "
                    "app_id = excluded.app_id, title = excluded.title, doc_layout = excluded.doc_layout, "
                    "directory = excluded.directory, arch_defined = excluded.arch_defined, "
                    "req_defined = excluded.req_defined, impl_defined = excluded.impl_defined, "
                    "is_master = excluded.is_master, synced_at = excluded.synced_at",
                    (a["repo"], int(a["number"]), a["id"], a["title"], a["doc_layout"], a["directory"],
                     1 if a.get("arch_defined") else 0, 1 if a.get("req_defined") else 0,
                     1 if a.get("impl_defined") else 0, 1 if a.get("is_master") else 0, now))
                for seq, c in enumerate(a.get("constituents") or [], 1):
                    conn.execute("INSERT INTO app_constituents VALUES (?, ?, ?, ?, ?, ?, ?)",
                                 (a["repo"], int(a["number"]), seq, c["Path"], c["Role"], c["Entrypoints"],
                                  c["TestSuite"]))
            # Apps that the scan no longer finds leave the catalog (contracts of an App go with it)
            for repo in repos:
                keep = [int(a["number"]) for a in doc.get("apps", []) if a["repo"] == repo]
                marks = ",".join("?" * len(keep)) if keep else "NULL"
                conn.execute(f"DELETE FROM app_contracts WHERE repo = ? AND number NOT IN ({marks})", [repo] + keep)
                conn.execute(f"DELETE FROM apps WHERE repo = ? AND number NOT IN ({marks})", [repo] + keep)
    finally:
        conn.close()
    return export_apps(db_path, sorted(repos)) if repos else export_apps(db_path)


# --------------------------------------------------------------------------------------------------- main

def write_json(value, output):
    text = json.dumps(value, ensure_ascii=False, indent=2)
    if output:
        temp = output + ".tmp"
        with open(temp, "w", encoding="utf-8", newline="\n") as f:
            f.write(text + "\n")
        os.replace(temp, output)
    else:
        print(text)


def main():
    parser = argparse.ArgumentParser(description="LCM governance catalog tables (CRP-398): kinds, templates, Apps")
    parser.add_argument("--action", required=True, choices=["export", "export-apps", "import-kinds", "import-apps",
                                                             "sync-templates", "check"])
    parser.add_argument("--db-path", default=DB_PATH)
    parser.add_argument("--input", help="import-kinds / import-apps: UTF-8 JSON document (default: stdin)")
    parser.add_argument("--output", help="export / export-apps / import-apps: UTF-8 target file (default: stdout)")
    parser.add_argument("--repo", action="append", default=[], help="export-apps: limit to these repositories")
    args = parser.parse_args()
    if args.action in ("import-kinds", "import-apps"):
        if args.input:
            with open(args.input, "r", encoding="utf-8-sig") as f:
                doc = json.load(f)
        else:
            doc = json.load(sys.stdin)
    if args.action == "export":
        write_json(export_catalog(args.db_path), args.output)
    elif args.action == "export-apps":
        write_json(export_apps(args.db_path, args.repo), args.output)
    elif args.action == "import-kinds":
        import_kinds(doc, args.db_path)
    elif args.action == "import-apps":
        write_json(import_apps(doc, args.db_path), args.output)
    elif args.action == "sync-templates":
        print(f"[CATALOG] {sync_templates(args.db_path)} template(s) registered")
    elif args.action == "check":
        problems = check_templates(args.db_path)
        conn = connect(args.db_path)
        try:
            if conn.execute("SELECT COUNT(*) FROM item_kinds").fetchone()[0] == 0:
                problems.append("item_kinds is empty")
        finally:
            conn.close()
        for p in problems:
            print(f"[CATALOG-CHECK] {p}")
        if not problems:
            print("[CATALOG-CHECK] OK: item kinds present, document_templates rows = template files")
        sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
