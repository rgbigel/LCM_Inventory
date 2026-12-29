#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_proposal_store.py
Purpose: Blob-free proposal ledger in proposals.db: import of the ledger document into typed columns, child tables
         and text files (docs/Proposals/_blobs/), export of the document from them, and the round-trip verification.
Path: LCM_Inventory/tools/lcm_proposal_store.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-358 proposals step; design docs/DataDesign-Proposals.md section 2.4 incl. delta
2026-12-01, accepted by the operator 2026-12-01): import is idempotent and replaces the whole ledger content in one
transaction (it is the one-time migration from proposals.json and, after the switch of ProposalManager.psm1, the
writer behind Set-ProposalStore). A column is NULL when the record lacks the key; proposal_column_kinds holds one row
only where a record deviates from the column type (present with null, list held as one string, empty list or object,
state_history held as one object, id as string, primary_app as int). A value the design cannot represent stops the
import (no silent loss). raw_json is no longer written (step 5, 2026-12-01; the column stays, empty).
Prose columns live in docs/Proposals/_blobs/<nnn>_<CRP-ID>/<column_name>.md (document_summary: .json); the files are
internal representations, exempt from review and committed by the push (operator 2026-12-01).
Implementation Choices (CRP-382 S1): export_document reads all tables in one read transaction (shared lock until the
end), so a write between its queries cannot mix old and new rows; with the rollback journal a writer waits for the
export (about 150 ms for the whole ledger).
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
JSON_PATH = os.path.join(os.path.dirname(DB_PATH), "proposals.json")
TEXT_ROOT = STORES["proposals"]["texts"]["root"]  # relative to the git root
ACTIVE_SERIES_PREFIX = "10.2."

# ----------------------------------------------------------------------------------------------- column model

# record key -> proposals column (only where the names differ)
KEY_TO_COLUMN = {"timestamp": "created_at"}

TEXT_COLUMNS = (
    "crp_id", "lcm_version", "state", "progress_state", "origin_repo", "title", "author", "timestamp", "pushed_at",
    "bundle_dir", "disposition", "flow_mode", "bundle_id", "cr_id", "plan_path", "walkthrough_path", "commit_sha",
    "github_url", "app_id", "primary_app", "archive_run", "bcr_disposition", "bcr_scope", "type", "tier",
    "test_scope", "resume_state", "bug_id", "bundle_path", "specification_path", "plan_state", "supersedes",
    "superseded_by", "severity", "successor_crp", "original_crp_id", "review_receipt", "cohort_gate_last_outcome",
    "cohort_gate_last_gate", "bcr_resolution_receipt", "bcr_review_receipt", "bcr_bypass_authorized_by",
    "description", "hold_reason", "completed_at", "archived_at", "bcr_disposition_at", "bcr_initiated_at",
    "superseded_at", "supersedes_at", "gate1_accepted_at", "bcr_bypass_authorized_at", "bug_reclassified_at",
    # keys written by the lifecycle tools that no stored record held on 2026-12-01 (step 4 scan)
    "immediate_recovery_started_at", "immediate_recovery_ended_at", "retired_at", "final_result", "status_note",
)
INT_COLUMNS = ("id", "priority", "origin_major", "superseded_by_id", "supersedes_id", "reinstatement_revision",
               "max_regression_depth", "parent_crp_id", "regression_depth", "negative_priority")
BOOL_COLUMNS = ("always_proceed", "regression_needed", "gate1_accepted", "minimal_tests", "bcr_bypass_authorized",
                "quality_checks_deferred")
LIST_COLUMNS = ("affected_repos", "affected_apps", "target_subsystems", "immediate_recovery_trigger_bugs")
DOC_COLUMNS = ("docs", "documents")
EVENT_COLUMNS = ("bcr_audit", "historical_source", "review", "review_state_repair", "specification_acceptance",
                 "identity_history")
PROSE_MD = ("details", "bcr_disposition_notes", "reinstatement_changes", "state_reason", "cm_scope_note",
            "bcr_bypass_reason", "bug_reclassification_reason", "bcr_notes", "immediate_recovery_reason",
            "retirement_reason", "disposition_reason")
PROSE_JSON = ("document_summary",)
HISTORY_TEXT = ("note", "from_state", "to_state", "progress_state", "cohort_id", "cohort_gate",
                "synchronization_outcome", "reason", "changes", "repair")
HISTORY_INT = ("revision",)
HISTORY_BOOL = ("reinstatement", "concrete_change_requests")
HISTORY_REQUIRED = ("state", "timestamp", "user")

KNOWN_KEYS = (set(TEXT_COLUMNS) | set(INT_COLUMNS) | set(BOOL_COLUMNS) | set(LIST_COLUMNS) | set(DOC_COLUMNS)
              | set(EVENT_COLUMNS) | set(PROSE_MD) | set(PROSE_JSON) | {"dates", "state_history"})
# columns that exist in proposals but are not record keys (derived)
EXISTING_COLUMNS = ("id", "crp_id", "lcm_version", "state", "progress_state", "priority", "origin_repo", "title",
                    "details", "author", "created_at", "pushed_at", "bundle_dir", "disposition", "flow_mode",
                    "is_active", "is_historical", "raw_json")
NEW_TEXT = [c for c in TEXT_COLUMNS if KEY_TO_COLUMN.get(c, c) not in EXISTING_COLUMNS]
NEW_INT = [c for c in INT_COLUMNS if c not in EXISTING_COLUMNS]
NEW_BOOL = list(BOOL_COLUMNS)

SCHEMA = """
CREATE TABLE IF NOT EXISTS proposal_column_kinds (
    crp_id      TEXT NOT NULL REFERENCES proposals(crp_id),
    column_name TEXT NOT NULL,
    kind        TEXT NOT NULL CHECK (kind IN ('null', 'str', 'int', 'bool', 'list', 'dict')),
    PRIMARY KEY (crp_id, column_name)
);
CREATE TABLE IF NOT EXISTS proposal_values (
    crp_id      TEXT NOT NULL REFERENCES proposals(crp_id),
    column_name TEXT NOT NULL CHECK (column_name IN ('affected_repos', 'affected_apps', 'target_subsystems',
                                                    'immediate_recovery_trigger_bugs')),
    seq         INTEGER NOT NULL,
    value       TEXT NOT NULL,
    PRIMARY KEY (crp_id, column_name, seq)
);
CREATE TABLE IF NOT EXISTS proposal_dates (
    crp_id TEXT NOT NULL REFERENCES proposals(crp_id),
    seq    INTEGER NOT NULL,
    state  TEXT NOT NULL,
    at     TEXT,
    PRIMARY KEY (crp_id, state)
);
CREATE TABLE IF NOT EXISTS proposal_state_history (
    crp_id                   TEXT NOT NULL REFERENCES proposals(crp_id),
    seq                      INTEGER NOT NULL,
    state                    TEXT NOT NULL,
    timestamp                TEXT NOT NULL,
    user                     TEXT NOT NULL,
    note                     TEXT,
    from_state               TEXT,
    to_state                 TEXT,
    progress_state           TEXT,
    revision                 INTEGER,
    cohort_id                TEXT,
    cohort_gate              TEXT,
    synchronization_outcome  TEXT,
    reason                   TEXT,
    reinstatement            INTEGER CHECK (reinstatement IN (0, 1)),
    concrete_change_requests INTEGER CHECK (concrete_change_requests IN (0, 1)),
    changes                  TEXT,
    repair                   TEXT,
    PRIMARY KEY (crp_id, seq)
);
CREATE TABLE IF NOT EXISTS proposal_documents (
    crp_id TEXT NOT NULL REFERENCES proposals(crp_id),
    source TEXT NOT NULL CHECK (source IN ('docs', 'documents')),
    seq    INTEGER NOT NULL,
    kind   TEXT NOT NULL,
    path   TEXT,
    PRIMARY KEY (crp_id, source, kind)
);
CREATE TABLE IF NOT EXISTS proposal_events (
    crp_id     TEXT NOT NULL REFERENCES proposals(crp_id),
    event      TEXT NOT NULL,
    seq        INTEGER NOT NULL,
    key        TEXT NOT NULL,
    value      TEXT,
    value_kind TEXT NOT NULL CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real')),
    PRIMARY KEY (crp_id, event, key)
);
CREATE TABLE IF NOT EXISTS proposal_texts (
    crp_id      TEXT NOT NULL REFERENCES proposals(crp_id),
    column_name TEXT NOT NULL,
    file_path   TEXT NOT NULL UNIQUE,
    PRIMARY KEY (crp_id, column_name)
);
CREATE TABLE IF NOT EXISTS ledger_settings (
    key        TEXT PRIMARY KEY,
    value      TEXT,
    value_kind TEXT NOT NULL CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real')),
    updated_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS review_cohorts (
    cohort_id         TEXT PRIMARY KEY,
    prime_proposal_id INTEGER NOT NULL REFERENCES proposals(id),
    state             TEXT NOT NULL CHECK (state IN ('open', 'paused', 'held', 'closed')),
    created_at        TEXT NOT NULL,
    updated_at        TEXT NOT NULL,
    closed_at         TEXT
);
CREATE UNIQUE INDEX IF NOT EXISTS idx_one_open_cohort ON review_cohorts(state) WHERE state = 'open';
CREATE TABLE IF NOT EXISTS review_cohort_members (
    cohort_id   TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    seq         INTEGER NOT NULL,
    proposal_id INTEGER NOT NULL REFERENCES proposals(id),
    PRIMARY KEY (cohort_id, proposal_id)
);
CREATE TABLE IF NOT EXISTS review_cohort_repositories (
    cohort_id  TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    seq        INTEGER NOT NULL,
    repository TEXT NOT NULL,
    PRIMARY KEY (cohort_id, repository)
);
CREATE TABLE IF NOT EXISTS review_cohort_gates (
    cohort_id      TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    gate_seq       INTEGER NOT NULL,
    gate           TEXT NOT NULL,
    required_state TEXT,
    timestamp      TEXT NOT NULL,
    PRIMARY KEY (cohort_id, gate_seq)
);
CREATE TABLE IF NOT EXISTS review_cohort_gate_members (
    cohort_id   TEXT NOT NULL,
    gate_seq    INTEGER NOT NULL,
    list        TEXT NOT NULL CHECK (list IN ('synchronized', 'no_op', 'stopped')),
    seq         INTEGER NOT NULL,
    proposal_id INTEGER,
    detail      TEXT,
    PRIMARY KEY (cohort_id, gate_seq, list, seq),
    FOREIGN KEY (cohort_id, gate_seq) REFERENCES review_cohort_gates(cohort_id, gate_seq)
);
CREATE TABLE IF NOT EXISTS review_cohort_audit (
    cohort_id  TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    seq        INTEGER NOT NULL,
    key        TEXT NOT NULL,
    value      TEXT,
    value_kind TEXT NOT NULL CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real', 'list', 'dict')),
    PRIMARY KEY (cohort_id, key)
);
CREATE TABLE IF NOT EXISTS review_cohort_audit_items (
    cohort_id  TEXT NOT NULL REFERENCES review_cohorts(cohort_id),
    key        TEXT NOT NULL,
    seq        INTEGER NOT NULL,
    item_key   TEXT,
    value      TEXT,
    value_kind TEXT NOT NULL CHECK (value_kind IN ('null', 'text', 'bool', 'int', 'real')),
    PRIMARY KEY (cohort_id, key, seq)
);
CREATE TABLE IF NOT EXISTS review_obligations (
    entry_seq        INTEGER PRIMARY KEY,               -- one row per review round (ledger order)
    obligation_id    TEXT NOT NULL,                     -- <item>::<repository>; repeats across rounds
    proposal_id      INTEGER NOT NULL REFERENCES proposals(id),
    repository       TEXT NOT NULL,
    status           TEXT NOT NULL,
    reason           TEXT NOT NULL,
    bcr_identity     TEXT NOT NULL,
    discovered_at    TEXT NOT NULL,
    completed_at     TEXT,
    last_observed_at TEXT,
    review_receipt   TEXT,
    commit_sha       TEXT,
    resolution_note  TEXT
);
CREATE INDEX IF NOT EXISTS idx_review_obligations_item ON review_obligations(proposal_id, repository);
CREATE TABLE IF NOT EXISTS review_obligation_reasons (
    entry_seq INTEGER NOT NULL REFERENCES review_obligations(entry_seq),
    seq       INTEGER NOT NULL,
    reason    TEXT NOT NULL,
    PRIMARY KEY (entry_seq, seq)
);
"""

CHILD_TABLES = ("proposal_column_kinds", "proposal_values", "proposal_dates", "proposal_state_history",
                "proposal_documents", "proposal_events", "proposal_texts", "ledger_settings",
                "review_cohort_audit_items", "review_cohort_audit", "review_cohort_gate_members",
                "review_cohort_gates", "review_cohort_repositories", "review_cohort_members", "review_cohorts",
                "review_obligation_reasons", "review_obligations")
OBLIGATION_OPTIONAL = ("completed_at", "last_observed_at", "review_receipt", "commit_sha", "resolution_note")


class ShapeError(ValueError):
    """A value the design cannot represent: the import stops (no silent loss)."""


# ----------------------------------------------------------------------------------------------- helpers

def kind_of(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "bool"
    if isinstance(v, int):
        return "int"
    if isinstance(v, float):
        return "real"
    if isinstance(v, str):
        return "text"
    raise ShapeError(f"not a scalar: {v!r}")


def encode(v):
    k = kind_of(v)
    if k == "null":
        return None, k
    if k == "bool":
        return ("1" if v else "0"), k
    return str(v), k


def decode(text, k):
    if k == "null":
        return None
    if k == "bool":
        return text == "1"
    if k == "int":
        return int(text)
    if k == "real":
        return float(text)
    return text


def add_column(conn, table, column, definition):
    cols = {r[1] for r in conn.execute(f'PRAGMA table_info("{table}")')}
    if column not in cols:
        conn.execute(f'ALTER TABLE "{table}" ADD COLUMN "{column}" {definition}')


def setup_schema(conn):
    """Additive schema of the blob-free ledger (the proposals table itself is created by sync_proposals_db.init_db
    until that engine is retired)."""
    for c in NEW_TEXT:
        add_column(conn, "proposals", c, "TEXT")
    for c in NEW_INT:
        add_column(conn, "proposals", c, "INTEGER")
    for c in NEW_BOOL:
        add_column(conn, "proposals", c, f"INTEGER CHECK ({c} IN (0, 1))")
    # proposal_values: the allowed list columns are a CHECK constraint; an older table is rebuilt (its rows are
    # rewritten by every import anyway)
    row = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'proposal_values'").fetchone()
    if row is not None and "immediate_recovery_trigger_bugs" not in row[0]:
        conn.execute("DROP TABLE proposal_values")
    # BUG-471: review_cohorts gains the state 'paused'; the CHECK constraint needs a table rebuild that keeps the rows
    row = conn.execute("SELECT sql FROM sqlite_master WHERE type = 'table' AND name = 'review_cohorts'").fetchone()
    if row is not None and "'paused'" not in row[0]:
        create = row[0].replace('review_cohorts', 'review_cohorts_new', 1).replace("'open', ", "'open', 'paused', ", 1)
        conn.execute(create)
        conn.execute("INSERT INTO review_cohorts_new SELECT * FROM review_cohorts")
        conn.execute("DROP TABLE review_cohorts")
        conn.execute("ALTER TABLE review_cohorts_new RENAME TO review_cohorts")
    conn.executescript(SCHEMA)


def text_base(db_path):
    """Base folder of the text files: the git root for the live store, the database folder for any other database
    (tests and copies never touch the live docs/Proposals/_blobs/)."""
    if os.path.normcase(os.path.abspath(db_path)) == os.path.normcase(os.path.abspath(DB_PATH)):
        return WORKSPACE_ROOT
    return os.path.dirname(os.path.abspath(db_path))


def blob_dir(pid, crp_id):
    return f"{TEXT_ROOT}/{int(pid):03d}_{crp_id}"


def md_text(crp_id, column, title, text):
    return ("---\n" f"CRP-ID: {crp_id}\n" f"column_name: {column}\n" f"title: {json.dumps(title, ensure_ascii=False)}\n"
            "---\n" + text + "\n")


def read_md_text(path):
    with open(path, "r", encoding="utf-8", newline="") as f:
        content = f.read()
    if not content.startswith("---\n"):
        raise ShapeError(f"text file without frontmatter: {path}")
    end = content.index("\n---\n", 3)
    body = content[end + 5:]
    if not body.endswith("\n"):
        raise ShapeError(f"text file without final newline: {path}")
    return body[:-1]


def lf_text(text):
    """Line ends of prose normalized to LF (CRLF and lone CR become LF)."""
    return text.replace("\r\n", "\n").replace("\r", "\n")


def write_if_changed(path, content):
    if os.path.exists(path):
        with open(path, "r", encoding="utf-8", newline="") as f:
            if f.read() == content:
                return False
    os.makedirs(os.path.dirname(path), exist_ok=True)
    temp = path + ".tmp"
    with open(temp, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)
    os.replace(temp, path)
    return True


# ----------------------------------------------------------------------------------------------- import

def import_document(store, db_path=DB_PATH, silent=False):
    """Writes the whole ledger document into the tables and text files (one transaction; files after commit)."""
    base = text_base(db_path)
    guarded_schema_setup(db_path, setup_schema, "proposals")
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    files = {}  # absolute path -> content
    conn = sqlite3.connect(db_path)
    try:
        cur = conn.cursor()
        cur.execute("BEGIN")
        for t in CHILD_TABLES:
            cur.execute(f'DELETE FROM "{t}"')
        ids = []
        for p in store.get("proposals", []):
            ids.append(import_record(cur, p, files, base))
        cur.execute(f"DELETE FROM proposals WHERE id NOT IN ({','.join('?' * len(ids))})", ids)
        import_settings(cur, store, now)
        for c in store.get("review_cohorts", []):
            import_cohort(cur, c)
        rol = store.get("review_obligation_ledger")
        if rol is not None:
            for i, e in enumerate(rol.get("entries", [])):
                import_obligation(cur, i, e)
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    written = sum(1 for path, content in files.items() if write_if_changed(path, content))
    removed = prune_text_files(set(files), base)
    if not silent:
        print(f"[IMPORT] {len(store.get('proposals', []))} records; text files: {len(files)} "
              f"({written} written, {removed} removed)")
    return len(store.get("proposals", []))


def import_record(cur, p, files, base):
    unknown = set(p) - KNOWN_KEYS
    if unknown:
        raise ShapeError(f"{p.get('crp_id')}: unknown columns {sorted(unknown)}")
    crp_id = p["crp_id"]
    pid = p["id"]
    kinds = {}
    row = {}

    def deviate(column, k):
        kinds[column] = k

    # id / scalars
    if isinstance(pid, str):
        deviate("id", "str")
        pid = int(pid)
    row["id"] = pid
    for key in TEXT_COLUMNS:
        if key not in p or key == "crp_id":
            continue
        v = p[key]
        col = KEY_TO_COLUMN.get(key, key)
        if v is None:
            deviate(key, "null")
        elif isinstance(v, bool):
            deviate(key, "bool")
            row[col] = "1" if v else "0"
        elif isinstance(v, int):
            deviate(key, "int")
            row[col] = str(v)
        elif isinstance(v, str):
            row[col] = v
        else:
            raise ShapeError(f"{crp_id}.{key}: not a scalar")
    row["crp_id"] = crp_id
    for key in INT_COLUMNS:
        if key == "id" or key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
        elif isinstance(v, bool) or not isinstance(v, int):
            raise ShapeError(f"{crp_id}.{key}: expected int, got {v!r}")
        else:
            row[key] = v
    for key in BOOL_COLUMNS:
        if key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
        elif not isinstance(v, bool):
            raise ShapeError(f"{crp_id}.{key}: expected bool, got {v!r}")
        else:
            row[key] = 1 if v else 0

    # lists
    for key in LIST_COLUMNS:
        if key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
            continue
        if isinstance(v, str):
            deviate(key, "str")
            v = [v]
        elif isinstance(v, list):
            if not v:
                deviate(key, "list")
            if any(not isinstance(x, str) for x in v):
                raise ShapeError(f"{crp_id}.{key}: list items must be strings")
        else:
            raise ShapeError(f"{crp_id}.{key}: expected list")
        for i, x in enumerate(v):
            cur.execute("INSERT INTO proposal_values (crp_id, column_name, seq, value) VALUES (?, ?, ?, ?)",
                        (crp_id, key, i, x))

    # dates
    if "dates" in p:
        v = p["dates"]
        if v is None:
            deviate("dates", "null")
        elif not isinstance(v, dict):
            raise ShapeError(f"{crp_id}.dates: expected object")
        else:
            if not v:
                deviate("dates", "dict")
            for i, (state, at) in enumerate(v.items()):
                if at is not None and not isinstance(at, str):
                    raise ShapeError(f"{crp_id}.dates.{state}: expected text")
                cur.execute("INSERT INTO proposal_dates (crp_id, seq, state, at) VALUES (?, ?, ?, ?)",
                            (crp_id, i, state, at))

    # state history
    if "state_history" in p:
        v = p["state_history"]
        if v is None:
            deviate("state_history", "null")
            v = []
        elif isinstance(v, dict):
            deviate("state_history", "dict")
            v = [v]
        elif isinstance(v, list):
            if not v:
                deviate("state_history", "list")
        else:
            raise ShapeError(f"{crp_id}.state_history: expected list")
        for i, e in enumerate(v):
            import_history_entry(cur, crp_id, i, e)

    # document paths
    for key in DOC_COLUMNS:
        if key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
            continue
        if not isinstance(v, dict):
            raise ShapeError(f"{crp_id}.{key}: expected object")
        if not v:
            deviate(key, "dict")
        for i, (kind, path) in enumerate(v.items()):
            if path is not None and not isinstance(path, str):
                raise ShapeError(f"{crp_id}.{key}.{kind}: expected text")
            cur.execute("INSERT INTO proposal_documents (crp_id, source, seq, kind, path) VALUES (?, ?, ?, ?, ?)",
                        (crp_id, key, i, kind, path))

    # audit objects
    for key in EVENT_COLUMNS:
        if key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
            continue
        if not isinstance(v, dict):
            raise ShapeError(f"{crp_id}.{key}: expected object")
        if not v:
            deviate(key, "dict")
        for i, (k, x) in enumerate(v.items()):
            text, vk = encode(x)
            cur.execute("INSERT INTO proposal_events (crp_id, event, seq, key, value, value_kind) VALUES (?, ?, ?, ?, ?, ?)",
                        (crp_id, key, i, k, text, vk))

    # prose
    folder = blob_dir(pid, crp_id)
    for key in PROSE_MD + PROSE_JSON:
        if key not in p:
            continue
        v = p[key]
        if v is None:
            deviate(key, "null")
            continue
        if key in PROSE_MD:
            if not isinstance(v, str):
                raise ShapeError(f"{crp_id}.{key}: expected text")
            v = lf_text(v)  # text files are LF only (newline-lf invariant, BUG-365)
            rel = f"{folder}/{key}.md"
            files[os.path.join(base, rel)] = md_text(crp_id, key, p.get("title", ""), v)
        else:
            rel = f"{folder}/{key}.json"
            doc = {"CRP-ID": crp_id, "column_name": key, "value": v}
            files[os.path.join(base, rel)] = json.dumps(doc, ensure_ascii=False, indent=2) + "\n"
        cur.execute("INSERT INTO proposal_texts (crp_id, column_name, file_path) VALUES (?, ?, ?)", (crp_id, key, rel))
    if "details" in p and isinstance(p["details"], str):
        row["details"] = lf_text(p["details"])  # existing column kept filled (search convenience; must equal the file)

    # derived and transition columns
    state = str(p.get("state") or "suggested")
    lcm_version = str(p.get("lcm_version") or "")
    row["is_active"] = 1 if state not in ("pushed", "rejected", "superseded", "withdrawn") else 0
    row["is_historical"] = 0 if lcm_version.startswith(ACTIVE_SERIES_PREFIX) else 1
    row["raw_json"] = ""  # CRP-358 step 5: column kept (never drop, NOT NULL), no longer written

    for column, k in kinds.items():
        cur.execute("INSERT INTO proposal_column_kinds (crp_id, column_name, kind) VALUES (?, ?, ?)", (crp_id, column, k))
    cols = list(row)
    cur.execute("DELETE FROM proposals WHERE id = ? OR crp_id = ?", (pid, crp_id))
    cur.execute(f"INSERT INTO proposals ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                [row[c] for c in cols])
    return pid


def import_history_entry(cur, crp_id, seq, e):
    if not isinstance(e, dict):
        raise ShapeError(f"{crp_id}.state_history[{seq}]: expected object")
    allowed = set(HISTORY_REQUIRED) | set(HISTORY_TEXT) | set(HISTORY_INT) | set(HISTORY_BOOL)
    unknown = set(e) - allowed
    if unknown:
        raise ShapeError(f"{crp_id}.state_history[{seq}]: unknown keys {sorted(unknown)}")
    values = {"crp_id": crp_id, "seq": seq}
    for k in HISTORY_REQUIRED:
        if not isinstance(e.get(k), str):
            raise ShapeError(f"{crp_id}.state_history[{seq}].{k}: required text")
        values[k] = e[k]
    for k, v in e.items():
        if k in HISTORY_REQUIRED:
            continue
        if v is None:
            raise ShapeError(f"{crp_id}.state_history[{seq}].{k}: null not representable")
        if k in HISTORY_BOOL:
            if not isinstance(v, bool):
                raise ShapeError(f"{crp_id}.state_history[{seq}].{k}: expected bool")
            values[k] = 1 if v else 0
        elif k in HISTORY_INT:
            if isinstance(v, bool) or not isinstance(v, int):
                raise ShapeError(f"{crp_id}.state_history[{seq}].{k}: expected int")
            values[k] = v
        else:
            if not isinstance(v, str):
                raise ShapeError(f"{crp_id}.state_history[{seq}].{k}: expected text")
            values[k] = v
    cols = list(values)
    cur.execute(f"INSERT INTO proposal_state_history ({', '.join(cols)}) VALUES ({', '.join('?' * len(cols))})",
                [values[c] for c in cols])


def import_settings(cur, store, now):
    for k, v in store.items():
        if k in ("proposals", "review_cohorts", "review_obligation_ledger"):
            continue
        text, vk = encode(v)
        cur.execute("INSERT INTO ledger_settings (key, value, value_kind, updated_at) VALUES (?, ?, ?, ?)",
                    (k, text, vk, now))
    rol = store.get("review_obligation_ledger")
    if rol is not None:
        unknown = set(rol) - {"version", "entries"}
        if unknown:
            raise ShapeError(f"review_obligation_ledger: unknown keys {sorted(unknown)}")
        text, vk = encode(rol.get("version"))
        cur.execute("INSERT INTO ledger_settings (key, value, value_kind, updated_at) VALUES (?, ?, ?, ?)",
                    ("review_obligation_ledger.version", text, vk, now))


def import_cohort(cur, c):
    required = ("id", "state", "prime_proposal_id", "proposal_ids", "repositories", "created_at", "updated_at",
                "closed_at")
    allowed = set(required) | {"gate_history", "completion_audit"}
    unknown = set(c) - allowed
    missing = [k for k in required if k not in c]
    if unknown or missing:
        raise ShapeError(f"cohort {c.get('id')}: unknown {sorted(unknown)}, missing {missing}")
    cid = c["id"]
    cur.execute("INSERT INTO review_cohorts (cohort_id, prime_proposal_id, state, created_at, updated_at, closed_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (cid, c["prime_proposal_id"], c["state"], c["created_at"], c["updated_at"], c["closed_at"]))
    for i, pid in enumerate(c["proposal_ids"]):
        cur.execute("INSERT INTO review_cohort_members (cohort_id, seq, proposal_id) VALUES (?, ?, ?)", (cid, i, pid))
    for i, repo in enumerate(c["repositories"]):
        cur.execute("INSERT INTO review_cohort_repositories (cohort_id, seq, repository) VALUES (?, ?, ?)", (cid, i, repo))
    if "gate_history" in c:
        if not c["gate_history"]:
            raise ShapeError(f"cohort {cid}: empty gate_history not representable")
        for g_seq, g in enumerate(c["gate_history"]):
            keys = {"gate", "required_state", "timestamp", "synchronized_member_ids", "no_op_member_ids",
                    "stopped_members"}
            if set(g) != keys:
                raise ShapeError(f"cohort {cid}: gate entry keys {sorted(g)}")
            cur.execute("INSERT INTO review_cohort_gates (cohort_id, gate_seq, gate, required_state, timestamp) "
                        "VALUES (?, ?, ?, ?, ?)", (cid, g_seq, g["gate"], g["required_state"], g["timestamp"]))
            for list_name, key in (("synchronized", "synchronized_member_ids"), ("no_op", "no_op_member_ids")):
                for i, pid in enumerate(g[key]):
                    if isinstance(pid, bool) or not isinstance(pid, int):
                        raise ShapeError(f"cohort {cid}: {key} items must be ids")
                    cur.execute("INSERT INTO review_cohort_gate_members (cohort_id, gate_seq, list, seq, proposal_id) "
                                "VALUES (?, ?, ?, ?, ?)", (cid, g_seq, list_name, i, pid))
            for i, detail in enumerate(g["stopped_members"]):
                if not isinstance(detail, str):
                    raise ShapeError(f"cohort {cid}: stopped_members items must be text")
                cur.execute("INSERT INTO review_cohort_gate_members (cohort_id, gate_seq, list, seq, detail) "
                            "VALUES (?, ?, 'stopped', ?, ?)", (cid, g_seq, i, detail))
    if "completion_audit" in c:
        audit = c["completion_audit"]
        if not isinstance(audit, dict) or not audit:
            raise ShapeError(f"cohort {cid}: completion_audit must be a non-empty object")
        for seq, (k, v) in enumerate(audit.items()):
            if isinstance(v, dict):
                cur.execute("INSERT INTO review_cohort_audit (cohort_id, seq, key, value, value_kind) "
                            "VALUES (?, ?, ?, NULL, 'dict')", (cid, seq, k))
                for i, (ik, iv) in enumerate(v.items()):
                    text, vk = encode(iv)
                    cur.execute("INSERT INTO review_cohort_audit_items (cohort_id, key, seq, item_key, value, value_kind) "
                                "VALUES (?, ?, ?, ?, ?, ?)", (cid, k, i, ik, text, vk))
            elif isinstance(v, list):
                cur.execute("INSERT INTO review_cohort_audit (cohort_id, seq, key, value, value_kind) "
                            "VALUES (?, ?, ?, NULL, 'list')", (cid, seq, k))
                for i, iv in enumerate(v):
                    text, vk = encode(iv)
                    cur.execute("INSERT INTO review_cohort_audit_items (cohort_id, key, seq, item_key, value, value_kind) "
                                "VALUES (?, ?, ?, NULL, ?, ?)", (cid, k, i, text, vk))
            else:
                text, vk = encode(v)
                cur.execute("INSERT INTO review_cohort_audit (cohort_id, seq, key, value, value_kind) "
                            "VALUES (?, ?, ?, ?, ?)", (cid, seq, k, text, vk))


def import_obligation(cur, entry_seq, e):
    required = ("id", "proposal_id", "repository", "status", "reason", "bcr_identity", "discovered_at")
    allowed = set(required) | set(OBLIGATION_OPTIONAL) | {"observed_reasons"}
    unknown = set(e) - allowed
    missing = [k for k in required if k not in e]
    if unknown or missing:
        raise ShapeError(f"obligation {e.get('id')}: unknown {sorted(unknown)}, missing {missing}")
    for k in OBLIGATION_OPTIONAL:
        if k in e and e[k] is None:
            raise ShapeError(f"obligation {e['id']}.{k}: null not representable")
    cur.execute("INSERT INTO review_obligations (entry_seq, obligation_id, proposal_id, repository, status, reason, "
                "bcr_identity, discovered_at, completed_at, last_observed_at, review_receipt, commit_sha, resolution_note) "
                "VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                (entry_seq, e["id"], e["proposal_id"], e["repository"], e["status"], e["reason"], e["bcr_identity"],
                 e["discovered_at"], e.get("completed_at"), e.get("last_observed_at"), e.get("review_receipt"),
                 e.get("commit_sha"), e.get("resolution_note")))
    if "observed_reasons" in e:
        if not e["observed_reasons"]:
            raise ShapeError(f"obligation {e['id']}: empty observed_reasons not representable")
        for i, r in enumerate(e["observed_reasons"]):
            cur.execute("INSERT INTO review_obligation_reasons (entry_seq, seq, reason) VALUES (?, ?, ?)",
                        (entry_seq, i, r))


def prune_text_files(keep, base):
    """Deletes text files under the text root that no row names any more (and empty item folders)."""
    root = os.path.join(base, TEXT_ROOT)
    keep_norm = {os.path.normcase(os.path.normpath(k)) for k in keep}
    removed = 0
    if not os.path.isdir(root):
        return 0
    for dirpath, _, names in os.walk(root, topdown=False):
        for name in names:
            path = os.path.join(dirpath, name)
            if os.path.normcase(os.path.normpath(path)) not in keep_norm:
                os.remove(path)
                removed += 1
        if dirpath != root and not os.listdir(dirpath):
            os.rmdir(dirpath)
    return removed


# ----------------------------------------------------------------------------------------------- export

def export_document(db_path=DB_PATH, texts=True):
    """Rebuilds the ledger document (the shape proposals.json had) from the tables and text files; texts=False
    leaves the prose columns out (queries on a database copy without its text files)."""
    from pathlib import Path
    conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    conn.row_factory = sqlite3.Row
    try:
        conn.execute("BEGIN")  # CRP-382: one read snapshot for all queries (ended by close)
        kinds = {}
        for r in conn.execute("SELECT crp_id, column_name, kind FROM proposal_column_kinds"):
            kinds.setdefault(r["crp_id"], {})[r["column_name"]] = r["kind"]
        children = load_children(conn)
        base = text_base(db_path)
        if not texts:
            children["texts"] = {}
        records = [export_record(r, kinds.get(r["crp_id"], {}), children, base)
                   for r in conn.execute("SELECT * FROM proposals ORDER BY id")]
        store = {}
        for r in conn.execute("SELECT key, value, value_kind FROM ledger_settings ORDER BY rowid"):
            if r["key"] != "review_obligation_ledger.version":
                store[r["key"]] = decode(r["value"], r["value_kind"])
        store["proposals"] = records
        store["review_cohorts"] = export_cohorts(conn)
        version = conn.execute("SELECT value, value_kind FROM ledger_settings WHERE key = 'review_obligation_ledger.version'").fetchone()
        if version is not None:
            store["review_obligation_ledger"] = {"version": decode(version[0], version[1]),
                                                 "entries": export_obligations(conn)}
    finally:
        conn.close()
    return store


def load_children(conn):
    ch = {"values": {}, "dates": {}, "history": {}, "docs": {}, "events": {}, "texts": {}}
    for r in conn.execute("SELECT crp_id, column_name, value FROM proposal_values ORDER BY crp_id, column_name, seq"):
        ch["values"].setdefault(r[0], {}).setdefault(r[1], []).append(r[2])
    for r in conn.execute("SELECT crp_id, state, at FROM proposal_dates ORDER BY crp_id, seq"):
        ch["dates"].setdefault(r[0], {})[r[1]] = r[2]
    cols = [c[1] for c in conn.execute("PRAGMA table_info(proposal_state_history)")]
    for r in conn.execute("SELECT * FROM proposal_state_history ORDER BY crp_id, seq"):
        e = {}
        for c in cols:
            if c in ("crp_id", "seq") or r[c] is None:
                continue
            e[c] = bool(r[c]) if c in HISTORY_BOOL else r[c]
        ch["history"].setdefault(r["crp_id"], []).append(e)
    for r in conn.execute("SELECT crp_id, source, kind, path FROM proposal_documents ORDER BY crp_id, source, seq"):
        ch["docs"].setdefault(r[0], {}).setdefault(r[1], {})[r[2]] = r[3]
    for r in conn.execute("SELECT crp_id, event, key, value, value_kind FROM proposal_events ORDER BY crp_id, event, seq"):
        ch["events"].setdefault(r[0], {}).setdefault(r[1], {})[r[2]] = decode(r[3], r[4])
    for r in conn.execute("SELECT crp_id, column_name, file_path FROM proposal_texts"):
        ch["texts"].setdefault(r[0], {})[r[1]] = r[2]
    return ch


def export_record(r, kinds, ch, base):
    crp_id = r["crp_id"]
    p = {}
    p["id"] = str(r["id"]) if kinds.get("id") == "str" else r["id"]
    for key in TEXT_COLUMNS:
        col = KEY_TO_COLUMN.get(key, key)
        k = kinds.get(key)
        if key == "crp_id":
            p[key] = crp_id
        elif k == "null":
            p[key] = None
        elif r[col] is not None:
            p[key] = decode(r[col], {"int": "int", "bool": "bool"}.get(k, "text"))
    for key in INT_COLUMNS:
        if key == "id":
            continue
        if kinds.get(key) == "null":
            p[key] = None
        elif r[key] is not None:
            p[key] = r[key]
    for key in BOOL_COLUMNS:
        if kinds.get(key) == "null":
            p[key] = None
        elif r[key] is not None:
            p[key] = bool(r[key])
    values = ch["values"].get(crp_id, {})
    for key in LIST_COLUMNS:
        k = kinds.get(key)
        if k == "null":
            p[key] = None
        elif k == "str":
            p[key] = values[key][0]
        elif k == "list":
            p[key] = []
        elif key in values:
            p[key] = values[key]
    k = kinds.get("dates")
    if k == "null":
        p["dates"] = None
    elif k == "dict":
        p["dates"] = {}
    elif crp_id in ch["dates"]:
        p["dates"] = ch["dates"][crp_id]
    k = kinds.get("state_history")
    hist = ch["history"].get(crp_id)
    if k == "null":
        p["state_history"] = None
    elif k == "dict":
        p["state_history"] = hist[0]
    elif k == "list":
        p["state_history"] = []
    elif hist is not None:
        p["state_history"] = hist
    docs = ch["docs"].get(crp_id, {})
    for key in DOC_COLUMNS:
        k = kinds.get(key)
        if k == "null":
            p[key] = None
        elif k == "dict":
            p[key] = {}
        elif key in docs:
            p[key] = docs[key]
    events = ch["events"].get(crp_id, {})
    for key in EVENT_COLUMNS:
        k = kinds.get(key)
        if k == "null":
            p[key] = None
        elif k == "dict":
            p[key] = {}
        elif key in events:
            p[key] = events[key]
    texts = ch["texts"].get(crp_id, {})
    for key in PROSE_MD + PROSE_JSON:
        if kinds.get(key) == "null":
            p[key] = None
        elif key in texts:
            path = os.path.join(base, texts[key])
            if key in PROSE_JSON:
                with open(path, "r", encoding="utf-8") as f:
                    p[key] = json.load(f)["value"]
            else:
                p[key] = read_md_text(path)
    return p


def export_cohorts(conn):
    members, repos, gates, gate_members, audit, audit_items = {}, {}, {}, {}, {}, {}
    for r in conn.execute("SELECT cohort_id, proposal_id FROM review_cohort_members ORDER BY cohort_id, seq"):
        members.setdefault(r[0], []).append(r[1])
    for r in conn.execute("SELECT cohort_id, repository FROM review_cohort_repositories ORDER BY cohort_id, seq"):
        repos.setdefault(r[0], []).append(r[1])
    for r in conn.execute("SELECT cohort_id, list, gate_seq, proposal_id, detail FROM review_cohort_gate_members "
                          "ORDER BY cohort_id, gate_seq, list, seq"):
        gate_members.setdefault((r[0], r[2]), {}).setdefault(r[1], []).append(r[3] if r[1] != "stopped" else r[4])
    for r in conn.execute("SELECT cohort_id, gate_seq, gate, required_state, timestamp FROM review_cohort_gates "
                          "ORDER BY cohort_id, gate_seq"):
        lists = gate_members.get((r[0], r[1]), {})
        gates.setdefault(r[0], []).append({
            "gate": r[2], "required_state": r[3], "timestamp": r[4],
            "synchronized_member_ids": lists.get("synchronized", []),
            "no_op_member_ids": lists.get("no_op", []),
            "stopped_members": lists.get("stopped", []),
        })
    for r in conn.execute("SELECT cohort_id, key, item_key, value, value_kind FROM review_cohort_audit_items "
                          "ORDER BY cohort_id, key, seq"):
        audit_items.setdefault((r[0], r[1]), []).append((r[2], decode(r[3], r[4])))
    for r in conn.execute("SELECT cohort_id, key, value, value_kind FROM review_cohort_audit ORDER BY cohort_id, seq"):
        if r[3] == "dict":
            v = {ik: iv for ik, iv in audit_items.get((r[0], r[1]), [])}
        elif r[3] == "list":
            v = [iv for _, iv in audit_items.get((r[0], r[1]), [])]
        else:
            v = decode(r[2], r[3])
        audit.setdefault(r[0], {})[r[1]] = v
    out = []
    for r in conn.execute("SELECT cohort_id, prime_proposal_id, state, created_at, updated_at, closed_at "
                          "FROM review_cohorts ORDER BY rowid"):
        c = {"id": r[0], "state": r[2], "prime_proposal_id": r[1], "proposal_ids": members.get(r[0], []),
             "repositories": repos.get(r[0], []), "created_at": r[3]}
        if r[0] in gates:
            c["gate_history"] = gates[r[0]]
        c["updated_at"] = r[4]
        c["closed_at"] = r[5]
        if r[0] in audit:
            c["completion_audit"] = audit[r[0]]
        out.append(c)
    return out


def export_obligations(conn):
    reasons = {}
    for r in conn.execute("SELECT entry_seq, reason FROM review_obligation_reasons ORDER BY entry_seq, seq"):
        reasons.setdefault(r[0], []).append(r[1])
    out = []
    for r in conn.execute("SELECT * FROM review_obligations ORDER BY entry_seq"):
        e = {"id": r["obligation_id"], "repository": r["repository"], "status": r["status"],
             "discovered_at": r["discovered_at"], "reason": r["reason"], "bcr_identity": r["bcr_identity"],
             "proposal_id": r["proposal_id"]}
        for k in OBLIGATION_OPTIONAL:
            if r[k] is not None:
                e[k] = r[k]
        if r["entry_seq"] in reasons:
            e["observed_reasons"] = reasons[r["entry_seq"]]
        out.append(e)
    return out


# ----------------------------------------------------------------------------------------------- verify

def differences(a, b, path="$", out=None, limit=40):
    """Deep comparison (types, key presence, values; key order ignored; list order kept)."""
    out = [] if out is None else out
    if len(out) >= limit:
        return out
    if type(a) is not type(b):
        out.append(f"{path}: type {type(a).__name__} != {type(b).__name__}")
    elif isinstance(a, dict):
        for k in sorted(set(a) | set(b)):
            if k not in a:
                out.append(f"{path}.{k}: missing in export")
            elif k not in b:
                out.append(f"{path}.{k}: missing in reference")
            else:
                differences(a[k], b[k], f"{path}.{k}", out, limit)
    elif isinstance(a, list):
        if len(a) != len(b):
            out.append(f"{path}: length {len(a)} != {len(b)}")
        for i, (x, y) in enumerate(zip(a, b)):
            differences(x, y, f"{path}[{i}]", out, limit)
    elif a != b:
        out.append(f"{path}: {a!r} != {b!r}")
    return out


def verify(json_path=JSON_PATH, db_path=DB_PATH, silent=False):
    """The export must equal the reference document; proposals are compared by crp_id (their list order carries no
    meaning), every other list in order."""
    with open(json_path, "r", encoding="utf-8") as f:
        ref = json.load(f)
    exp = export_document(db_path)
    normalized = 0
    for p in ref.get("proposals", []):
        for key in PROSE_MD:
            if isinstance(p.get(key), str) and "\r" in p[key]:
                p[key] = lf_text(p[key])
                normalized += 1
    ref_p = {p["crp_id"]: p for p in ref.get("proposals", [])}
    exp_p = {p["crp_id"]: p for p in exp.get("proposals", [])}
    ref_rest = {k: v for k, v in ref.items() if k != "proposals"}
    exp_rest = {k: v for k, v in exp.items() if k != "proposals"}
    diffs = differences(exp_rest, ref_rest)
    diffs += differences(exp_p, ref_p, "$.proposals")
    if not silent:
        if diffs:
            print(f"[FAIL] export differs from {json_path} ({len(diffs)} shown):")
            for d in diffs:
                print(f"  - {d}")
        else:
            print(f"[PASS] export equals {os.path.basename(json_path)}: {len(exp_p)} records, "
                  f"{len(exp.get('review_cohorts', []))} cohorts, "
                  f"{len(exp.get('review_obligation_ledger', {}).get('entries', []))} obligations; "
                  f"{normalized} prose value(s) compared with line ends normalized to LF")
    return not diffs


def main():
    parser = argparse.ArgumentParser(description="LCM blob-free proposal ledger (CRP-358): import, export, verify")
    parser.add_argument("--action", required=True, choices=["migrate", "import", "export", "verify"])
    parser.add_argument("--json-path", default=JSON_PATH, help="migrate / verify: the reference document")
    parser.add_argument("--db-path", default=DB_PATH)
    parser.add_argument("--input", help="import: UTF-8 document file (default: stdin)")
    parser.add_argument("--output", help="export: UTF-8 target file, written atomically (default: stdout)")
    parser.add_argument("--silent", action="store_true")
    args = parser.parse_args()
    if args.action == "migrate":
        with open(args.json_path, "r", encoding="utf-8") as f:
            import_document(json.load(f), args.db_path, silent=args.silent)
        sys.exit(0 if verify(args.json_path, args.db_path, silent=args.silent) else 1)
    elif args.action == "import":
        if args.input:
            with open(args.input, "r", encoding="utf-8-sig") as f:
                doc = json.load(f)
        else:
            doc = json.load(sys.stdin)
        import_document(doc, args.db_path, silent=args.silent)
    elif args.action == "export":
        text = json.dumps(export_document(args.db_path), ensure_ascii=False, indent=2)
        if args.output:
            temp = args.output + ".tmp"
            with open(temp, "w", encoding="utf-8", newline="\n") as f:
                f.write(text + "\n")
            os.replace(temp, args.output)
        else:
            print(text)
    elif args.action == "verify":
        sys.exit(0 if verify(args.json_path, args.db_path, silent=args.silent) else 1)


if __name__ == "__main__":
    main()
