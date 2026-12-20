#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_lifecycle_tables.py
Purpose: Lifecycle vocabulary tables of proposals.db, generated from the rule: parses the lifecycle table of
         ProposalReviewFlowPolicy.md (the authority), rebuilds lifecycle_states / lifecycle_actions /
         lifecycle_transitions whenever the rule file changes (source hash in lifecycle_source), exports the
         vocabulary for the module accessor, and checks rule = other rules in place = tables = code (COMPLETE gate).
Path: LCM_Inventory/tools/lcm_lifecycle_tables.py
Authors: Rolf, Claude
Version: 10.8.2
Status: Production Engine
Date: 2026-12-20 15:58:23
Implementation Choices (CRP-339): the compact canonical rule states the revision route in one line (` einstate <CRP>:
  without `-Changes` -> `suggested`; with `-Changes` -> `in_progress` `); it is read when the former section
  '### Reinstating' (`MUST return to`) is absent; both forms give the same target states.
Implementation Choices (CRP-398 T1, operator 2026-12-10): the rules in place are docs and the source of truth; the
three generated tables are a working copy, never edited by hand, rebuilt from the rule file on disk when its hash
differs (local disk first). Own table data: lifecycle_aliases (legacy vocabulary, not part of the rule) and the
legacy_progress_state / legacy_disposition columns of lifecycle_states (kept per state across rebuilds). Symbolic
cells of the rule table are resolved from the rule itself: "revision route" = the states the reinstate section
returns to ("MUST return to `x`"); "recorded resume_state" = every state that offers the action hold; "terminal" =
no next state. sort_order follows the main path line of the rule (suggested -> ... -> pushed), the remaining states
in table order. The rule table does not pair actions with next states, so lifecycle_actions.next_state stays NULL
until a rule states the pairing (no inference). A transition change is always a rule change (RULE-AUTH-002).
Caveats: a rule table that cannot be parsed stops the tool (exit 2); the tables are left as they were.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import sqlite3
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helper also under -I
from lcm_db_store import STORES, WORKSPACE_ROOT, REPO_ROOT, guarded_schema_setup  # noqa: E402

DB_PATH = STORES["proposals"]["db"]
LCM_AI_ROOT = os.path.join(WORKSPACE_ROOT, "LCM_AI")
RULE_PATH = os.path.join(LCM_AI_ROOT, ".agents", "rules", "ProposalReviewFlowPolicy.md")
RULE_REF = "LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md"
ALIAS_KINDS = ("legacy_state", "progress_state", "action", "model_action")
# Code that must read the vocabulary through the accessor instead of holding it as a literal (CRP-398 exit).
CODE_FILES = (
    "modules/ProposalManager.psm1",
    "modules/FailureModeAnalysis.psm1",
    "tools/Complete-Review.ps1",
    "tools/Invoke-MacriumDailyBcrBaseline.ps1",
    "tools/Invoke-ProposalAction.ps1",
    "tests/ProposalLifecycle.Tests.ps1",
    "tests/ControlHubLaunchFilters.test.cjs",
)

SCHEMA = """
CREATE TABLE IF NOT EXISTS lifecycle_source (
    source_path TEXT PRIMARY KEY,
    sha256      TEXT NOT NULL,
    built_at    TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS lifecycle_states (
    state                 TEXT PRIMARY KEY,
    sort_order            INTEGER NOT NULL UNIQUE,
    terminal              INTEGER NOT NULL CHECK (terminal IN (0, 1)),
    legacy_progress_state TEXT,
    legacy_disposition    TEXT,
    description           TEXT
);
CREATE TABLE IF NOT EXISTS lifecycle_actions (
    state      TEXT NOT NULL REFERENCES lifecycle_states (state),
    action     TEXT NOT NULL,
    next_state TEXT REFERENCES lifecycle_states (state),
    seq        INTEGER NOT NULL,
    PRIMARY KEY (state, action)
);
CREATE TABLE IF NOT EXISTS lifecycle_transitions (
    from_state TEXT NOT NULL REFERENCES lifecycle_states (state),
    to_state   TEXT NOT NULL REFERENCES lifecycle_states (state),
    rule_ref   TEXT NOT NULL,
    seq        INTEGER NOT NULL,
    PRIMARY KEY (from_state, to_state)
);
CREATE TABLE IF NOT EXISTS lifecycle_aliases (
    alias            TEXT NOT NULL,
    alias_kind       TEXT NOT NULL CHECK (alias_kind IN ('legacy_state', 'progress_state', 'action', 'model_action')),
    state            TEXT REFERENCES lifecycle_states (state),
    canonical_action TEXT,
    seq              INTEGER NOT NULL,
    PRIMARY KEY (alias_kind, alias),
    CHECK ((alias_kind = 'action' AND canonical_action IS NOT NULL) OR (alias_kind <> 'action' AND state IS NOT NULL))
);
"""


class RuleParseError(Exception):
    pass


# --------------------------------------------------------------------------------------------- rule parsing

def sha256_file(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def read_text(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        return f.read()


def split_row(line):
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    return cells


def is_lifecycle_header(cells):
    if len(cells) != 3:
        return False
    low = [c.lower() for c in cells]
    return "state" in low[0] and "action" in low[1] and "next" in low[2]


def find_tables(text):
    """Every lifecycle table of a document: list of row cell triples."""
    lines = text.splitlines()
    tables = []
    i = 0
    while i < len(lines):
        if lines[i].lstrip().startswith("|") and is_lifecycle_header(split_row(lines[i])):
            rows = []
            j = i + 2  # skip the separator line
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                cells = split_row(lines[j])
                if len(cells) != 3:
                    raise RuleParseError(f"lifecycle table row with {len(cells)} cells: {lines[j].strip()}")
                rows.append(cells)
                j += 1
            tables.append(rows)
            i = j
        else:
            i += 1
    return tables


def items(cell):
    return [x.strip().replace("`", "").strip() for x in cell.split(",") if x.strip()]


TOKEN = re.compile(r"^[a-z][a-z_-]*$")


def parse_actions(cell):
    actions = []
    for item in items(cell):
        if TOKEN.match(item):
            actions.append(item)
        elif "view" in item.lower():
            actions.append("view")  # "view-only actions defined by the lifecycle model"
        else:
            raise RuleParseError(f"action cell item not understood: '{item}'")
    return actions


def revision_targets(canonical_text):
    """States the reinstate (revision) route returns to, in rule order."""
    part = canonical_text.split("### Reinstating", 1)
    if len(part) != 2:
        # CRP-339 compact rule: "- `reinstate <CRP>`: without `-Changes` -> `suggested`; with `-Changes` -> `in_progress`, ..."
        for line in canonical_text.splitlines():
            if line.lstrip().startswith("- `reinstate"):
                found = re.findall(r"->\s*`([a-z_]+)`", line)
                if found:
                    return list(dict.fromkeys(found))
        raise RuleParseError("revision route not found (section 'Reinstating' or the `reinstate` line)")
    section = part[1].split("\n### ", 1)[0]
    found = re.findall(r"MUST return to `([a-z_]+)`", section)
    if not found:
        raise RuleParseError("revision route names no target state")
    return list(dict.fromkeys(found))


def main_path(canonical_text):
    # CRP-339: the compact rule has other arrow lines before the state line (e.g. RULE-LCM-002 commands); the main
    # path is the first arrow line whose state sequence starts with `suggested` and reaches `pushed`
    for line in canonical_text.splitlines():
        if line.count(r"\rightarrow") >= 4 or line.count("->") >= 4:
            states = re.findall(r"`([a-z_]+)`", line)
            if len(states) >= 5 and states[0] == "suggested" and "pushed" in states:
                return states[:states.index("pushed") + 1]
    raise RuleParseError("main path line (suggested -> ... -> pushed) not found")


def parse_model(rows, canonical_text):
    """Lifecycle model of one table: ordered states, actions per state, transitions (to_state, rule_ref)."""
    row_states = []
    for cells in rows:
        st = items(cells[0])
        for s in st:
            if not TOKEN.match(s):
                raise RuleParseError(f"state cell item not understood: '{s}'")
        row_states.append(st)
    all_states = [s for st in row_states for s in st]
    actions = {}
    for st, cells in zip(row_states, rows):
        acts = parse_actions(cells[1])
        for s in st:
            actions[s] = list(acts)
    revision = revision_targets(canonical_text)
    resume_order = [s for s in all_states if "hold" in actions.get(s, [])]
    order = [s for s in main_path(canonical_text) if s in all_states]
    order += [s for s in all_states if s not in order]
    resume = [s for s in order if s in resume_order]
    transitions = {}
    for st, cells in zip(row_states, rows):
        nxt = []
        for item in items(cells[2]):
            low = item.lower()
            if item in all_states:
                nxt.append((item, "table"))
            elif "revision" in low:
                nxt += [(s, "revision route") for s in revision]
            elif "resume_state" in low:
                nxt += [(s, "resume_state") for s in resume]
            elif "terminal" in low:
                pass
            else:
                raise RuleParseError(f"next-state cell item not understood: '{item}'")
        for s in st:
            seen = []
            for pair in nxt:
                if pair[0] not in [p[0] for p in seen]:
                    seen.append(pair)
            transitions[s] = seen
    return {"order": order, "actions": actions, "transitions": transitions}


def canonical_model(rule_path=RULE_PATH):
    text = read_text(rule_path)
    tables = find_tables(text)
    if len(tables) != 1:
        raise RuleParseError(f"{rule_path}: expected exactly one lifecycle table, found {len(tables)}")
    return parse_model(tables[0], text), text


def comparable(model):
    return {
        "states": sorted(model["order"]),
        "actions": {k: list(v) for k, v in sorted(model["actions"].items())},
        "transitions": {k: sorted(p[0] for p in v) for k, v in sorted(model["transitions"].items())},
    }


# ------------------------------------------------------------------------------------------------ database

def setup_schema(conn):
    conn.executescript(SCHEMA)


def connect(db_path):
    guarded_schema_setup(db_path, setup_schema, "proposals-crp398-lifecycle")
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def stored_hash(conn, rule_path):
    row = conn.execute("SELECT sha256 FROM lifecycle_source WHERE source_path = ?", (source_key(rule_path),)).fetchone()
    return row[0] if row else None


def source_key(rule_path):
    if os.path.normcase(os.path.abspath(rule_path)) == os.path.normcase(os.path.abspath(RULE_PATH)):
        return RULE_REF
    return os.path.abspath(rule_path).replace("\\", "/")


def rebuild(conn, model, rule_path, digest):
    """Rebuilds the generated tables from the model in one transaction; keeps the legacy columns per state and the
    aliases (aliases of a state that left the rule stop the rebuild: the operator decides)."""
    legacy = {r[0]: (r[1], r[2], r[3]) for r in conn.execute(
        "SELECT state, legacy_progress_state, legacy_disposition, description FROM lifecycle_states")}
    orphans = [r for r in conn.execute("SELECT alias_kind, alias, state FROM lifecycle_aliases WHERE state IS NOT NULL")
               if r[2] not in model["order"]]
    if orphans:
        raise RuleParseError("aliases point to states the rule no longer has: "
                             + ", ".join(f"{k}:{a}->{s}" for k, a, s in orphans))
    with conn:
        conn.execute("PRAGMA defer_foreign_keys = ON")
        conn.execute("DELETE FROM lifecycle_actions")
        conn.execute("DELETE FROM lifecycle_transitions")
        conn.execute("DELETE FROM lifecycle_states")
        for i, s in enumerate(model["order"], 1):
            lp, ld, desc = legacy.get(s, (None, None, None))
            terminal = 1 if not model["transitions"].get(s) else 0
            conn.execute("INSERT INTO lifecycle_states VALUES (?, ?, ?, ?, ?, ?)", (s, i, terminal, lp, ld, desc))
        for s in model["order"]:
            for i, a in enumerate(model["actions"].get(s, []), 1):
                conn.execute("INSERT INTO lifecycle_actions VALUES (?, ?, NULL, ?)", (s, a, i))
            for i, (t, ref) in enumerate(model["transitions"].get(s, []), 1):
                conn.execute("INSERT INTO lifecycle_transitions VALUES (?, ?, ?, ?)", (s, t, f"{RULE_REF} ({ref})", i))
        conn.execute("INSERT OR REPLACE INTO lifecycle_source VALUES (?, ?, ?)",
                     (source_key(rule_path), digest, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))


def ensure(db_path=DB_PATH, rule_path=RULE_PATH, silent=False):
    """Rebuilds the tables when the rule file differs from the recorded hash (or the tables are empty)."""
    digest = sha256_file(rule_path)
    conn = connect(db_path)
    try:
        empty = conn.execute("SELECT COUNT(*) FROM lifecycle_states").fetchone()[0] == 0
        if empty or stored_hash(conn, rule_path) != digest:
            model, _ = canonical_model(rule_path)
            rebuild(conn, model, rule_path, digest)
            if not silent:
                print(f"[LIFECYCLE] tables rebuilt from {source_key(rule_path)} ({digest[:16]})", file=sys.stderr)
            return True
        return False
    finally:
        conn.close()


def table_model(conn):
    order = [r[0] for r in conn.execute("SELECT state FROM lifecycle_states ORDER BY sort_order")]
    actions = {s: [] for s in order}
    for s, a in conn.execute("SELECT state, action FROM lifecycle_actions ORDER BY state, seq"):
        actions[s].append(a)
    transitions = {s: [] for s in order}
    for s, t, ref in conn.execute("SELECT from_state, to_state, rule_ref FROM lifecycle_transitions ORDER BY from_state, seq"):
        transitions[s].append((t, ref))
    return {"order": order, "actions": actions, "transitions": transitions}


def export(db_path=DB_PATH, rule_path=RULE_PATH):
    ensure(db_path, rule_path, silent=True)
    conn = sqlite3.connect(db_path)
    try:
        states = [{"state": r[0], "sort_order": r[1], "terminal": bool(r[2]), "legacy_progress_state": r[3],
                   "legacy_disposition": r[4], "description": r[5]}
                  for r in conn.execute("SELECT state, sort_order, terminal, legacy_progress_state, legacy_disposition, "
                                        "description FROM lifecycle_states ORDER BY sort_order")]
        model = table_model(conn)
        aliases = {k: {} for k in ALIAS_KINDS}
        model_actions = {}
        for alias, kind, state, canon in conn.execute(
                "SELECT alias, alias_kind, state, canonical_action FROM lifecycle_aliases ORDER BY alias_kind, seq"):
            if kind == "action":
                aliases[kind][alias] = canon
            elif kind == "model_action":
                model_actions.setdefault(state, []).append(alias)
            else:
                aliases[kind][alias] = state
        aliases["model_action"] = model_actions
        src = conn.execute("SELECT source_path, sha256, built_at FROM lifecycle_source").fetchone()
        return {
            "source": {"path": src[0], "sha256": src[1], "built_at": src[2]} if src else None,
            "states": states,
            "actions": model["actions"],
            "transitions": {k: [t for t, _ in v] for k, v in model["transitions"].items()},
            "aliases": aliases,
        }
    finally:
        conn.close()


def import_own_data(doc, db_path=DB_PATH, rule_path=RULE_PATH):
    """Writes the own table data (aliases, legacy columns) from a document:
    {"aliases": [{"alias", "alias_kind", "state" | "canonical_action"}], "legacy": [{"state", "legacy_progress_state",
    "legacy_disposition"}]}; aliases of each kind in the document replace that kind."""
    ensure(db_path, rule_path, silent=True)
    conn = connect(db_path)
    try:
        with conn:
            kinds = {a["alias_kind"] for a in doc.get("aliases", [])}
            for k in kinds:
                if k not in ALIAS_KINDS:
                    raise ValueError(f"unknown alias_kind '{k}'")
                conn.execute("DELETE FROM lifecycle_aliases WHERE alias_kind = ?", (k,))
            seq = {}
            for a in doc.get("aliases", []):
                k = a["alias_kind"]
                seq[k] = seq.get(k, 0) + 1
                conn.execute("INSERT INTO lifecycle_aliases VALUES (?, ?, ?, ?, ?)",
                             (a["alias"], k, a.get("state"), a.get("canonical_action"), seq[k]))
            for row in doc.get("legacy", []):
                cur = conn.execute("UPDATE lifecycle_states SET legacy_progress_state = ?, legacy_disposition = ? "
                                   "WHERE state = ?", (row.get("legacy_progress_state"), row.get("legacy_disposition"),
                                                       row["state"]))
                if cur.rowcount != 1:
                    raise ValueError(f"legacy row for unknown state '{row['state']}'")
    finally:
        conn.close()


# --------------------------------------------------------------------------------------------------- check

def rule_files():
    paths = sorted(glob.glob(os.path.join(LCM_AI_ROOT, ".agents", "rules", "*.md")))
    paths += sorted(glob.glob(os.path.join(LCM_AI_ROOT, ".claude", "rules", "**", "*.md"), recursive=True))
    for extra in ("AGENTS.md", "GEMINI.md", "CLAUDE.md"):
        p = os.path.join(LCM_AI_ROOT, extra)
        if os.path.exists(p):
            paths.append(p)
    return paths


def literal_findings(states, actions=()):
    """Lines of the code files that hold the state vocabulary as a literal (list or map). A map keyed by rule
    actions (action -> target state, e.g. cohort actions) is command semantics, not vocabulary."""
    found = []
    quoted = [re.compile(r"""['"]""" + re.escape(s) + r"""['"]""") for s in states]
    keyed = re.compile(r"^\s*['\"]?(" + "|".join(map(re.escape, states)) + r")['\"]?\s*=\s*@\(")
    mapped = re.compile(r"([A-Za-z_-]+)['\"]?\s*=\s*['\"](" + "|".join(map(re.escape, states)) + r")['\"]")
    for rel in CODE_FILES:
        path = os.path.join(REPO_ROOT, rel)
        if not os.path.exists(path):
            continue
        for n, line in enumerate(read_text(path).splitlines(), 1):
            hits = sum(1 for q in quoted if q.search(line))
            # a state list (8+ states on one line), a per-state table row, or an alias map row (3+ "= 'state'")
            pairs = mapped.findall(line)
            alias_map = len(pairs) >= 3 and not any(key in actions for key, _ in pairs)
            if hits >= 8 or keyed.match(line) or alias_map:
                found.append(f"{rel}:{n}: {line.strip()[:110]}")
    return found


def check(db_path=DB_PATH, rule_path=RULE_PATH, report_only=False):
    """rule table = other rules in place = tables = code. report_only: read-only (no rebuild), for maintenance."""
    problems = []
    model, _ = canonical_model(rule_path)
    want = comparable(model)
    for path in rule_files():
        if os.path.normcase(os.path.abspath(path)) == os.path.normcase(os.path.abspath(rule_path)):
            continue
        try:
            text = read_text(path)
            tables = find_tables(text)
            for rows in tables:
                got = comparable(parse_model(rows, read_text(rule_path)))
                if got != want:
                    problems.append(f"rule in place differs from the rule table: {os.path.relpath(path, WORKSPACE_ROOT)}"
                                    f" ({diff_text(want, got)})")
        except RuleParseError as exc:
            problems.append(f"rule in place not parseable: {os.path.relpath(path, WORKSPACE_ROOT)}: {exc}")
    if not report_only:
        ensure(db_path, rule_path, silent=True)
    conn = sqlite3.connect(db_path)
    try:
        has = conn.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'lifecycle_states'").fetchone()
        if not has:
            problems.append("lifecycle tables missing in proposals.db")
        else:
            if stored_hash(conn, rule_path) != sha256_file(rule_path):
                problems.append("lifecycle tables are older than the rule file (rebuild pending)")
            got = comparable(table_model(conn))
            if got != want:
                problems.append(f"lifecycle tables differ from the rule table ({diff_text(want, got)})")
    finally:
        conn.close()
    problems += [f"vocabulary literal in code: {f}" for f in literal_findings(model["order"], {a for v in model["actions"].values() for a in v})]
    return problems


def diff_text(want, got):
    out = []
    for key in ("states", "actions", "transitions"):
        if want[key] != got[key]:
            if isinstance(want[key], dict):
                keys = sorted(set(want[key]) | set(got[key]))
                out += [f"{key}[{k}]: rule {want[key].get(k)} vs {got[key].get(k)}" for k in keys
                        if want[key].get(k) != got[key].get(k)]
            else:
                out.append(f"{key}: rule {want[key]} vs {got[key]}")
    return "; ".join(out[:6])


# ---------------------------------------------------------------------------------------------------- main

def main():
    parser = argparse.ArgumentParser(description="LCM lifecycle vocabulary tables generated from the rule (CRP-398)")
    parser.add_argument("--action", required=True, choices=["ensure", "export", "check", "import-own-data"])
    parser.add_argument("--db-path", default=DB_PATH)
    parser.add_argument("--rule-path", default=RULE_PATH)
    parser.add_argument("--input", help="import-own-data: UTF-8 JSON document")
    parser.add_argument("--output", help="export: UTF-8 target file, written atomically (default: stdout)")
    parser.add_argument("--report", action="store_true", help="check: read-only report (no rebuild), exit 0")
    args = parser.parse_args()
    try:
        if args.action == "ensure":
            ensure(args.db_path, args.rule_path)
        elif args.action == "export":
            text = json.dumps(export(args.db_path, args.rule_path), ensure_ascii=False, indent=2)
            if args.output:
                temp = args.output + ".tmp"
                with open(temp, "w", encoding="utf-8", newline="\n") as f:
                    f.write(text + "\n")
                os.replace(temp, args.output)
            else:
                print(text)
        elif args.action == "import-own-data":
            with open(args.input, "r", encoding="utf-8-sig") as f:
                import_own_data(json.load(f), args.db_path, args.rule_path)
        elif args.action == "check":
            problems = check(args.db_path, args.rule_path, report_only=args.report)
            for p in problems:
                print(f"[LIFECYCLE-CHECK] {p}")
            if not problems:
                print("[LIFECYCLE-CHECK] OK: rule table = rules in place = lifecycle tables = code")
            sys.exit(0 if (args.report or not problems) else 1)
    except RuleParseError as exc:
        print(f"[LIFECYCLE] rule table not parseable: {exc}", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
