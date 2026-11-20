#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/sync_proposals_db.py
Purpose: High-speed SQLite synchronization, canonical SQL text projection, and query engine
         for LCM Proposals Ledger under Dual-State Projection architecture.
Path: LCM_Inventory/tools/sync_proposals_db.py
Authors: Rolf, LCM_AI Engine, Claude
Version: 10.2.4
Status: Production Engine
Date: 2026-11-20 21:01:41
Implementation Choices (CRP-358, strategies step): the tables strategies / strategy_crps are the only strategy
store; strategies.json is retired (no sync from it any more). export-strategies returns the former document
shape read-only; check-strategies is the referential check (formerly inline Python in
Test-LcmStrategyConsistency.ps1). hydrate also rebuilds the strategies from strategies.sql (written at push).
install-hooks writes the tools.db rebuild into the hydration hooks as well.
Restructuring backups (CRP-358, 2026-11-20 22:12:42): the schema setup of sync runs through guarded_schema_setup
(tools/lcm_db_backup.py); hydrate writes a backup before rebuilding an existing database.
CRP-386: dump_extra_tables adds the live review tables (schema + rows) to the publish projection proposals.sql.
"""

import argparse
from datetime import datetime
import json
import os
import sqlite3
import subprocess
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helper also under -I
from lcm_db_backup import guarded_schema_setup, write_backup  # noqa: E402  CRP-358 restructuring backups

ACTIVE_SERIES_PREFIX = "10.2."


def get_default_paths():
    script_dir = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(script_dir)
    workspace_root = os.path.dirname(repo_root)
    json_path = os.path.join(repo_root, "data", "proposals", "proposals.json")
    db_path = os.path.join(repo_root, "data", "proposals", "proposals.db")
    sql_path = os.path.join(repo_root, "data", "proposals", "proposals.sql")
    return json_path, db_path, sql_path, workspace_root


def get_lcm_version(repo_root):
    inv_path = os.path.join(repo_root, "data", "inventory.json")
    if os.path.exists(inv_path):
        try:
            with open(inv_path, "r", encoding="utf-8") as f:
                inv = json.load(f)
            baseline = inv.get("workspace_ai_baseline", {})
            return baseline.get("GlobalLCMVersion", "10.2.3")
        except Exception:
            pass
    return "10.2.3"


def init_db(conn, workspace_root=None, workspace_role="LIVE", sandbox_id="", lcm_version="10.2.3"):
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS _lcm_db_metadata (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS proposals (
            id INTEGER PRIMARY KEY,
            crp_id TEXT NOT NULL UNIQUE,
            lcm_version TEXT NOT NULL,
            state TEXT NOT NULL,
            progress_state TEXT,
            priority INTEGER DEFAULT 5,
            origin_repo TEXT,
            title TEXT NOT NULL,
            details TEXT,
            author TEXT,
            created_at TEXT,
            pushed_at TEXT,
            bundle_dir TEXT,
            disposition TEXT,
            flow_mode TEXT,
            is_active INTEGER DEFAULT 0,
            is_historical INTEGER DEFAULT 0,
            raw_json TEXT NOT NULL
        )
        """
    )
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_lcm_version ON proposals(lcm_version)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_state ON proposals(state)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_is_active ON proposals(is_active)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_is_historical ON proposals(is_historical)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_priority ON proposals(priority)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_proposals_origin_repo ON proposals(origin_repo)")

    # CRP-324: Relational Strategies Mapping Engine
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS strategies (
            strategy_id TEXT PRIMARY KEY,
            title TEXT NOT NULL,
            description TEXT,
            state TEXT NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS strategy_crps (
            strategy_id TEXT NOT NULL,
            crp_id TEXT NOT NULL,
            goal_role TEXT NOT NULL,
            PRIMARY KEY (strategy_id, crp_id),
            FOREIGN KEY (strategy_id) REFERENCES strategies(strategy_id),
            FOREIGN KEY (crp_id) REFERENCES proposals(crp_id)
        )
        """
    )
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_strategy_crps_strategy_id ON strategy_crps(strategy_id)")
    cursor.execute("CREATE INDEX IF NOT EXISTS idx_strategy_crps_crp_id ON strategy_crps(crp_id)")

    # Update metadata
    now_iso = datetime.now().isoformat()
    meta_entries = [
        ("workspace_root", str(workspace_root or "")),
        ("workspace_role", str(workspace_role or "LIVE")),
        ("sandbox_id", str(sandbox_id or "")),
        ("lcm_version", str(lcm_version or "10.2.3")),
        ("schema_version", "1.0.0"),
        ("last_synced_at", now_iso),
    ]
    cursor.executemany(
        "INSERT OR REPLACE INTO _lcm_db_metadata (key, value) VALUES (?, ?)",
        meta_entries
    )
    conn.commit()


def dump_db_to_sql(db_path, sql_path, silent=False):
    if not os.path.exists(db_path):
        raise FileNotFoundError(f"Source database not found for dump: {db_path}")

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT key, value FROM _lcm_db_metadata ORDER BY key")
    meta_rows = cursor.fetchall()

    cursor.execute("SELECT * FROM proposals ORDER BY id ASC")
    proposal_rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]
    conn.close()

    lines = [
        "-- ==========================================================================",
        "-- LCM Proposals Ledger Canonical SQL Dump (Git-Reviewable Text Projection)",
        "-- Schema Version: 1.0 (Deterministic SQL Projection)",
        f"-- Total Proposals: {len(proposal_rows)}",
        "-- ==========================================================================",
        "",
        "BEGIN TRANSACTION;",
        "",
        "CREATE TABLE IF NOT EXISTS _lcm_db_metadata (",
        "    key TEXT PRIMARY KEY,",
        "    value TEXT NOT NULL",
        ");",
        "",
        "CREATE TABLE IF NOT EXISTS proposals (",
        "    id INTEGER PRIMARY KEY,",
        "    crp_id TEXT NOT NULL UNIQUE,",
        "    lcm_version TEXT NOT NULL,",
        "    state TEXT NOT NULL,",
        "    progress_state TEXT,",
        "    priority INTEGER DEFAULT 5,",
        "    origin_repo TEXT,",
        "    title TEXT NOT NULL,",
        "    details TEXT,",
        "    author TEXT,",
        "    created_at TEXT,",
        "    pushed_at TEXT,",
        "    bundle_dir TEXT,",
        "    disposition TEXT,",
        "    flow_mode TEXT,",
        "    is_active INTEGER DEFAULT 0,",
        "    is_historical INTEGER DEFAULT 0,",
        "    raw_json TEXT NOT NULL",
        ");",
        "",
        "CREATE INDEX IF NOT EXISTS idx_proposals_lcm_version ON proposals(lcm_version);",
        "CREATE INDEX IF NOT EXISTS idx_proposals_state ON proposals(state);",
        "CREATE INDEX IF NOT EXISTS idx_proposals_is_active ON proposals(is_active);",
        "CREATE INDEX IF NOT EXISTS idx_proposals_is_historical ON proposals(is_historical);",
        "CREATE INDEX IF NOT EXISTS idx_proposals_priority ON proposals(priority);",
        "CREATE INDEX IF NOT EXISTS idx_proposals_origin_repo ON proposals(origin_repo);",
        "",
        "DELETE FROM _lcm_db_metadata;",
    ]

    for k, v in meta_rows:
        escaped_val = v.replace("'", "''")
        lines.append(f"INSERT INTO _lcm_db_metadata (key, value) VALUES ('{k}', '{escaped_val}');")

    lines.append("")
    lines.append("DELETE FROM proposals;")

    col_list = ", ".join(columns)
    for row in proposal_rows:
        val_strs = []
        for item in row:
            if item is None:
                val_strs.append("NULL")
            elif isinstance(item, (int, float)):
                val_strs.append(str(item))
            else:
                escaped = str(item).replace("'", "''")
                val_strs.append(f"'{escaped}'")
        lines.append(f"INSERT INTO proposals ({col_list}) VALUES ({', '.join(val_strs)});")

    lines.extend(dump_extra_tables(db_path))
    lines.append("")
    lines.append("COMMIT;")
    lines.append("")

    with open(sql_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))

    # Also dump strategies.sql if strategies table exists
    proposals_dir = os.path.dirname(sql_path)
    strat_sql = os.path.join(proposals_dir, "strategies.sql")
    dump_strategies_to_sql(db_path, strat_sql, silent=silent)

    if not silent:
        print(f"[DUMP] Emitted canonical SQL dump: {sql_path} ({len(proposal_rows)} proposals)")

    return len(proposal_rows)


EXTRA_TABLES = ("live_review_runs", "live_review_steps")  # CRP-386


def dump_extra_tables(db_path):
    """CRP-386: tables added after the hand-written projection, dumped generically (schema + rows) so hydrate
    restores them at pull."""
    out = []
    conn = sqlite3.connect(db_path)
    try:
        for table in EXTRA_TABLES:
            row = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name=?", (table,)).fetchone()
            if not row:
                continue
            out.append("")
            out.append(row[0].replace("CREATE TABLE ", "CREATE TABLE IF NOT EXISTS ", 1) + ";")
            out.append(f"DELETE FROM {table};")
            cols = [c[1] for c in conn.execute(f"PRAGMA table_info({table})")]
            for values in conn.execute(f"SELECT {', '.join(cols)} FROM {table} ORDER BY rowid"):
                vals = []
                for v in values:
                    if v is None:
                        vals.append("NULL")
                    elif isinstance(v, (int, float)):
                        vals.append(str(v))
                    else:
                        vals.append("'" + str(v).replace("'", "''") + "'")
                out.append(f"INSERT INTO {table} ({', '.join(cols)}) VALUES ({', '.join(vals)});")
    finally:
        conn.close()
    return out


def dump_strategies_to_sql(db_path, sql_path, silent=False):
    if not os.path.exists(db_path):
        return 0
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='strategies'")
    if not cursor.fetchone():
        conn.close()
        return 0

    cursor.execute("SELECT strategy_id, title, description, state, created_at, updated_at FROM strategies ORDER BY strategy_id")
    strat_rows = cursor.fetchall()
    cursor.execute("SELECT strategy_id, crp_id, goal_role FROM strategy_crps ORDER BY strategy_id, crp_id")
    crp_rows = cursor.fetchall()
    conn.close()

    lines = [
        "-- ==========================================================================",
        "-- LCM Strategies Ledger Canonical SQL Dump (Git-Reviewable Text Projection)",
        "-- Schema Version: 1.0 (Deterministic SQL Projection)",
        f"-- Total Strategies: {len(strat_rows)}",
        "-- ==========================================================================",
        "",
        "BEGIN TRANSACTION;",
        "",
        "CREATE TABLE IF NOT EXISTS strategies (",
        "    strategy_id TEXT PRIMARY KEY,",
        "    title TEXT NOT NULL,",
        "    description TEXT,",
        "    state TEXT NOT NULL,",
        "    created_at TEXT NOT NULL,",
        "    updated_at TEXT NOT NULL",
        ");",
        "",
        "CREATE TABLE IF NOT EXISTS strategy_crps (",
        "    strategy_id TEXT NOT NULL,",
        "    crp_id TEXT NOT NULL,",
        "    goal_role TEXT NOT NULL,",
        "    PRIMARY KEY (strategy_id, crp_id)",
        ");",
        "",
        "DELETE FROM strategy_crps;",
        "DELETE FROM strategies;",
        ""
    ]
    for s in strat_rows:
        val_strs = []
        for v in s:
            if v is None:
                val_strs.append("NULL")
            else:
                escaped = str(v).replace("'", "''")
                val_strs.append(f"'{escaped}'")
        lines.append(f"INSERT INTO strategies (strategy_id, title, description, state, created_at, updated_at) VALUES ({', '.join(val_strs)});")
    for r in crp_rows:
        val_strs = []
        for v in r:
            if v is None:
                val_strs.append("NULL")
            else:
                escaped = str(v).replace("'", "''")
                val_strs.append(f"'{escaped}'")
        lines.append(f"INSERT INTO strategy_crps (strategy_id, crp_id, goal_role) VALUES ({', '.join(val_strs)});")
    lines.append("")
    lines.append("COMMIT;")
    lines.append("")

    with open(sql_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines))
    if not silent:
        print(f"[DUMP] Emitted canonical strategies SQL dump: {sql_path} ({len(strat_rows)} strategies)")
    return len(strat_rows)


def sync_strategies_json(conn, strategies_json_path, silent=False):
    if not os.path.exists(strategies_json_path):
        return 0
    with open(strategies_json_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    strategies = data.get("strategies", [])
    cursor = conn.cursor()
    cursor.execute("DELETE FROM strategy_crps")
    cursor.execute("DELETE FROM strategies")
    for s in strategies:
        cursor.execute(
            "INSERT INTO strategies (strategy_id, title, description, state, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
            (s["strategy_id"], s["title"], s.get("description", ""), s.get("state", "active"), s.get("created_at", ""), s.get("updated_at", ""))
        )
        for crp in s.get("crps", []):
            cursor.execute(
                "INSERT INTO strategy_crps (strategy_id, crp_id, goal_role) VALUES (?, ?, ?)",
                (s["strategy_id"], crp["crp_id"], crp.get("goal_role", "delivers"))
            )
    conn.commit()
    if not silent:
        print(f"[STRATEGIES] Synced {len(strategies)} strategies from {strategies_json_path}")
    return len(strategies)


def hydrate_sql_to_db(sql_path, db_path, workspace_root=None, workspace_role="LIVE", sandbox_id="", silent=False):
    if not os.path.exists(sql_path):
        raise FileNotFoundError(f"Canonical SQL dump not found: {sql_path}")

    with open(sql_path, "r", encoding="utf-8") as f:
        sql_script = f.read()

    # Reconstruct database (CRP-358: backup of an existing database first)
    if os.path.exists(db_path) and os.path.getsize(db_path) > 0:
        write_backup(db_path, "proposals-before-hydrate")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.executescript(sql_script)

    # Re-stamp local environment metadata
    now_iso = datetime.now().isoformat()
    meta_entries = [
        ("workspace_root", str(workspace_root or "")),
        ("workspace_role", str(workspace_role or "LIVE")),
        ("sandbox_id", str(sandbox_id or "")),
        ("hydrated_at", now_iso),
    ]
    cursor.executemany(
        "INSERT OR REPLACE INTO _lcm_db_metadata (key, value) VALUES (?, ?)",
        meta_entries
    )
    conn.commit()

    # CRP-358: the strategies come back from their own publish projection
    strat_sql = os.path.join(os.path.dirname(sql_path), "strategies.sql")
    if os.path.exists(strat_sql):
        with open(strat_sql, "r", encoding="utf-8") as f:
            cursor.executescript(f.read())
        conn.commit()

    cursor.execute("SELECT COUNT(*) FROM proposals")
    count = cursor.fetchone()[0]
    conn.close()

    if not silent:
        print("=" * 70)
        print("LCM PROPOSALS DATABASE HYDRATED FROM SQL DUMP")
        print("=" * 70)
        print(f"Source SQL   : {sql_path}")
        print(f"Target DB    : {db_path}")
        print(f"Total Rows   : {count}")
        print(f"Workspace    : {workspace_root} ({workspace_role})")
        print("=" * 70)

    return count


def sync_json_to_db(json_path, db_path, sql_path=None, workspace_root=None, workspace_role="LIVE", sandbox_id="", silent=False):
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Proposals JSON ledger not found: {json_path}")

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    lcm_ver = get_lcm_version(repo_root)

    with open(json_path, "r", encoding="utf-8") as f:
        store = json.load(f)

    proposals = store.get("proposals", [])
    guarded_schema_setup(
        db_path,
        lambda c: init_db(c, workspace_root=workspace_root, workspace_role=workspace_role, sandbox_id=sandbox_id,
                          lcm_version=lcm_ver),
        "proposals",
    )
    conn = sqlite3.connect(db_path)

    cursor = conn.cursor()
    cursor.execute("BEGIN TRANSACTION")
    cursor.execute("DELETE FROM proposals")

    insert_sql = """
        INSERT INTO proposals (
            id, crp_id, lcm_version, state, progress_state, priority,
            origin_repo, title, details, author, created_at, pushed_at,
            bundle_dir, disposition, flow_mode, is_active, is_historical, raw_json
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """

    rows = []
    version_counts = {}

    for p in proposals:
        pid = int(p.get("id", 0))
        crp_id = str(p.get("crp_id") or f"CRP-{pid}")
        lcm_version = str(p.get("lcm_version") or "Legacy (<10.0)")
        state = str(p.get("state") or "suggested")
        progress_state = str(p.get("progress_state") or "")
        priority = int(p.get("priority", 5) if p.get("priority") is not None else 5)
        origin_repo = str(p.get("origin_repo") or "")
        title = str(p.get("title") or "")
        details = str(p.get("details") or "")
        author = str(p.get("author") or "")

        dates = p.get("dates") or {}
        created_at = str(dates.get("created") or p.get("timestamp") or "")
        pushed_at = str(dates.get("pushed") or p.get("pushed_at") or "")

        bundle_dir = str(p.get("bundle_dir") or "")
        disposition = str(p.get("disposition") or "")
        flow_mode = str(p.get("flow_mode") or "standard")

        is_active = 1 if state not in ("pushed", "rejected", "superseded", "withdrawn") else 0
        is_historical = 0 if lcm_version.startswith(ACTIVE_SERIES_PREFIX) else 1

        raw_json = json.dumps(p, ensure_ascii=False)

        rows.append((
            pid, crp_id, lcm_version, state, progress_state, priority,
            origin_repo, title, details, author, created_at, pushed_at,
            bundle_dir, disposition, flow_mode, is_active, is_historical, raw_json
        ))

        version_counts[lcm_version] = version_counts.get(lcm_version, 0) + 1

    cursor.executemany(insert_sql, rows)
    conn.commit()

    cursor.execute("SELECT COUNT(*) FROM proposals")
    total_db_rows = cursor.fetchone()[0]

    # CRP-358: strategies.json is retired; the strategies tables are the authority (no sync from JSON)

    conn.close()

    if sql_path:
        dump_db_to_sql(db_path, sql_path, silent=True)

    if not silent:
        print("=" * 70)
        print("LCM PROPOSALS SQLITE DUAL-STATE SYNCHRONIZATION")
        print("=" * 70)
        print(f"Source JSON  : {json_path}")
        print(f"Target DB    : {db_path}")
        if sql_path:
            print(f"Target SQL   : {sql_path}")
        print(f"Synced Rows  : {total_db_rows} / {len(proposals)}")
        print("\nBreakdown by LCM Version:")
        for ver, count in sorted(version_counts.items(), key=lambda x: str(x[0])):
            active_marker = "[ACTIVE SERIES]" if ver.startswith(ACTIVE_SERIES_PREFIX) else "[HISTORICAL]"
            print(f"  - {ver:<16}: {count:>4} proposals  {active_marker}")
        print("=" * 70)

    return total_db_rows


def query_proposals(db_path, horizon=None, version=None, state=None, active_only=False, limit=None):
    if not os.path.exists(db_path):
        json_path, _, sql_path, ws_root = get_default_paths()
        if os.path.exists(sql_path):
            hydrate_sql_to_db(sql_path, db_path, workspace_root=ws_root, silent=True)
        else:
            sync_json_to_db(json_path, db_path, sql_path=sql_path, workspace_root=ws_root, silent=True)

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    conditions = []
    params = []

    if active_only:
        conditions.append("is_active = 1")

    if horizon == "active":
        conditions.append("(is_active = 1 OR is_historical = 0)")
    elif horizon == "historical":
        conditions.append("is_historical = 1")

    if version:
        if version == "10.2.x":
            conditions.append("lcm_version LIKE ?")
            params.append(f"{ACTIVE_SERIES_PREFIX}%")
        else:
            conditions.append("lcm_version = ?")
            params.append(version)

    if state:
        conditions.append("state = ?")
        params.append(state)

    where_clause = " WHERE " + " AND ".join(conditions) if conditions else ""
    limit_clause = f" LIMIT {int(limit)}" if limit else ""

    query = f"SELECT raw_json FROM proposals{where_clause} ORDER BY priority DESC, id DESC{limit_clause}"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    conn.close()

    result = [json.loads(row[0]) for row in rows]
    return result


def verify_parity(json_path, db_path, sql_path=None):
    if not os.path.exists(json_path):
        print(f"[FAIL] Missing JSON ledger: {json_path}")
        return False
    if not os.path.exists(db_path):
        print(f"[FAIL] Missing SQLite database: {db_path}")
        return False

    with open(json_path, "r", encoding="utf-8") as f:
        store = json.load(f)
    json_proposals = store.get("proposals", [])

    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    cursor.execute("SELECT key, value FROM _lcm_db_metadata")
    meta = dict(cursor.fetchall())
    if "workspace_root" not in meta or "workspace_role" not in meta:
        print("[FAIL] Missing _lcm_db_metadata required keys")
        conn.close()
        return False

    cursor.execute("SELECT id, crp_id, lcm_version, state FROM proposals ORDER BY id")
    db_rows = cursor.fetchall()
    conn.close()

    if len(json_proposals) != len(db_rows):
        print(f"[FAIL] Parity count mismatch: JSON={len(json_proposals)}, DB={len(db_rows)}")
        return False

    for p, row in zip(sorted(json_proposals, key=lambda x: int(x.get("id", 0))), db_rows):
        pid, crp_id, ver, st = row
        if int(p.get("id", 0)) != pid or str(p.get("crp_id")) != crp_id:
            print(f"[FAIL] Row identity mismatch at ID {pid}")
            return False
        if str(p.get("lcm_version")) != ver or str(p.get("state")) != st:
            print(f"[FAIL] State/Version mismatch at ID {pid}: JSON({p.get('lcm_version')}, {p.get('state')}) vs DB({ver}, {st})")
            return False

    if sql_path and os.path.exists(sql_path):
        with open(sql_path, "r", encoding="utf-8") as f:
            sql_text = f.read()
        insert_count = sql_text.count("INSERT INTO proposals ")
        if insert_count != len(db_rows):
            print(f"[FAIL] SQL dump insert count mismatch: {insert_count} vs DB {len(db_rows)}")
            return False

    print(f"[PASS] 100% Dual-State Parity Verified across {len(db_rows)} proposals (JSON <-> DB <-> SQL).")
    print(f"       Metadata: Role={meta.get('workspace_role')}, Root={meta.get('workspace_root')}, Ver={meta.get('lcm_version')}")
    return True


def open_read(db_path):
    """Read-only connection (mode=ro, busy_timeout 5000 ms): a reader never takes a write lock."""
    from pathlib import Path
    conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def export_strategies(db_path):
    """CRP-358: strategies with their CRPs in the shape of the retired strategies.json."""
    conn = open_read(db_path)
    crps = {}
    for strategy_id, crp_id, goal_role in conn.execute(
        "SELECT strategy_id, crp_id, goal_role FROM strategy_crps ORDER BY rowid"
    ):
        crps.setdefault(strategy_id, []).append({"crp_id": crp_id, "goal_role": goal_role})
    strategies = []
    for strategy_id, title, description, state, created_at, updated_at in conn.execute(
        "SELECT strategy_id, title, description, state, created_at, updated_at FROM strategies ORDER BY strategy_id"
    ):
        strategies.append({
            "strategy_id": strategy_id, "title": title, "description": description, "state": state,
            "created_at": created_at, "updated_at": updated_at, "crps": crps.get(strategy_id, []),
        })
    conn.close()
    return {"strategies": strategies}


def check_strategies(db_path):
    """Referential integrity between strategies and proposals (moved from Test-LcmStrategyConsistency.ps1)."""
    conn = open_read(db_path)
    if not conn.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='strategies'").fetchone():
        print("[FAIL] strategies table does not exist.")
        return 1
    rows = conn.execute(
        "SELECT s.strategy_id, sc.crp_id, p.state FROM strategy_crps sc "
        "JOIN strategies s ON sc.strategy_id = s.strategy_id "
        "LEFT JOIN proposals p ON sc.crp_id = p.crp_id ORDER BY s.strategy_id, sc.crp_id"
    ).fetchall()
    errors = []
    linked = {}
    for strategy_id, crp_id, state in rows:
        if state is None:
            errors.append(f"Broken Reference: Strategy '{strategy_id}' references non-existent proposal '{crp_id}'")
            continue
        if state in ("rejected", "cancelled"):
            errors.append(f"Invalid CRP State: Strategy '{strategy_id}' references '{crp_id}' which is {state.upper()}")
        linked[strategy_id] = linked.get(strategy_id, 0) + 1
    if errors:
        print(f"[FAIL] Found {len(errors)} strategy referential integrity error(s):")
        for err in errors:
            print(f"  - {err}")
        conn.close()
        return 1
    strategies = conn.execute("SELECT strategy_id, title, state FROM strategies ORDER BY strategy_id").fetchall()
    conn.close()
    print("=" * 80)
    print("LCM STRATEGY INTEGRITY & CONSISTENCY AUDIT")
    print("=" * 80)
    for strategy_id, title, state in strategies:
        print(f"[{state.upper()}] {strategy_id}: {title} ({linked.get(strategy_id, 0)} linked CRPs)")
    print("=" * 80)
    print(f"[PASS] 100% Referential Integrity Verified across {len(strategies)} strategies and {len(rows)} mappings.")
    return 0


def install_git_hooks(repo_root, silent=False):
    hooks_dir = None
    try:
        res = subprocess.run(["git", "config", "core.hooksPath"], cwd=repo_root, capture_output=True, text=True)
        configured_hooks = res.stdout.strip()
        if configured_hooks:
            hooks_dir = os.path.join(repo_root, configured_hooks)
    except Exception:
        pass

    if not hooks_dir:
        hooks_dir = os.path.join(repo_root, ".git", "hooks")
        if not os.path.exists(hooks_dir):
            git_file = os.path.join(repo_root, ".git")
            if os.path.isfile(git_file):
                with open(git_file, "r") as gf:
                    content = gf.read()
                if content.startswith("gitdir:"):
                    hooks_dir = os.path.join(content.replace("gitdir:", "").strip(), "hooks")

    if not os.path.exists(hooks_dir):
        os.makedirs(hooks_dir, exist_ok=True)

    pre_push_path = os.path.join(hooks_dir, "pre-push")
    post_merge_path = os.path.join(hooks_dir, "post-merge")
    post_checkout_path = os.path.join(hooks_dir, "post-checkout")

    pre_push_script = """#!/bin/sh
# LCM Proposal Database Pre-Push Hook
# Exports proposals.db to canonical proposals.sql before pushing upstream.
python tools/sync_proposals_db.py --action dump --silent
if [ $? -ne 0 ]; then
    echo "[ERROR] Pre-push: Failed to export proposals.db to canonical proposals.sql." >&2
    exit 1
fi

DIFF=$(git diff --name-only data/proposals/proposals.sql 2>/dev/null)
if [ -n "$DIFF" ]; then
    echo "[WARNING] Pre-push: data/proposals/proposals.sql was updated from proposals.db and has uncommitted changes." >&2
    echo "          Please stage and commit proposals.sql before pushing to ensure GitHub is synchronized." >&2
    exit 1
fi
exit 0
"""

    hydration_script = """#!/bin/sh
# LCM Proposal Database Auto-Hydration Hook
# Rebuilds local proposals.db whenever proposals.sql changes upon pull/merge/checkout.
CHANGED=$(git diff-tree -r --name-only --no-commit-id HEAD@{1} HEAD 2>/dev/null | grep -E "proposals\\.sql")

if [ -n "$CHANGED" ]; then
    echo "[LCM] Pull/Checkout detected proposals.sql change. Rebuilding proposals.db..."
    python tools/sync_proposals_db.py --action hydrate --silent
fi

# CRP-358: tools.db is rebuilt from its publish projection tools.sql (written only at push)
TOOLS_CHANGED=$(git diff-tree -r --name-only --no-commit-id HEAD@{1} HEAD 2>/dev/null | grep -E "data/tools/tools\\.sql")
if [ -n "$TOOLS_CHANGED" ]; then
    echo "[LCM] Pull/Checkout detected tools.sql change. Rebuilding tools.db..."
    python tools/sync_tool_catalog_db.py --action restore --silent
fi
"""

    with open(pre_push_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(pre_push_script)

    with open(post_merge_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(hydration_script)

    with open(post_checkout_path, "w", encoding="utf-8", newline="\n") as f:
        f.write(hydration_script)

    if not silent:
        print(f"[HOOKS] Installed Git hooks in '{hooks_dir}':")
        print(f"  - {pre_push_path}")
        print(f"  - {post_merge_path}")
        print(f"  - {post_checkout_path}")


def main():
    default_json, default_db, default_sql, default_ws = get_default_paths()
    parser = argparse.ArgumentParser(description="LCM Proposals SQLite Engine, SQL Text Projection, and Version Grouping")
    parser.add_argument("--action", choices=["sync", "query", "verify", "dump", "hydrate", "install-hooks",
                                             "export-strategies", "check-strategies"], default="sync")
    parser.add_argument("--json-path", default=default_json)
    parser.add_argument("--db-path", default=default_db)
    parser.add_argument("--sql-path", default=default_sql)
    parser.add_argument("--workspace-root", default=default_ws)
    parser.add_argument("--workspace-role", default="LIVE")
    parser.add_argument("--sandbox-id", default="")
    parser.add_argument("--horizon", choices=["active", "all", "historical"], default=None)
    parser.add_argument("--version", default=None)
    parser.add_argument("--state", default=None)
    parser.add_argument("--active-only", action="store_true")
    parser.add_argument("--limit", type=int, default=None)
    parser.add_argument("--silent", action="store_true")

    args = parser.parse_args()

    repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    if args.action == "sync":
        sync_json_to_db(
            args.json_path,
            args.db_path,
            sql_path=args.sql_path,
            workspace_root=args.workspace_root,
            workspace_role=args.workspace_role,
            sandbox_id=args.sandbox_id,
            silent=args.silent
        )
    elif args.action == "dump":
        dump_db_to_sql(args.db_path, args.sql_path, silent=args.silent)
    elif args.action == "hydrate":
        hydrate_sql_to_db(
            args.sql_path,
            args.db_path,
            workspace_root=args.workspace_root,
            workspace_role=args.workspace_role,
            sandbox_id=args.sandbox_id,
            silent=args.silent
        )
    elif args.action == "verify":
        success = verify_parity(args.json_path, args.db_path, sql_path=args.sql_path)
        sys.exit(0 if success else 1)
    elif args.action == "export-strategies":
        print(json.dumps(export_strategies(args.db_path), ensure_ascii=False, indent=2))
    elif args.action == "check-strategies":
        sys.exit(check_strategies(args.db_path))
    elif args.action == "install-hooks":
        install_git_hooks(repo_root, silent=args.silent)
    elif args.action == "query":
        items = query_proposals(
            args.db_path,
            horizon=args.horizon,
            version=args.version,
            state=args.state,
            active_only=args.active_only,
            limit=args.limit
        )
        print(json.dumps(items, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
