#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_live_review.py
Purpose: Guided operator live review (CRP-386, option A): the AI guides the steps in the chat, this atom records the
         operator's answers in proposals.db, writes findings into the item's Specification, renders the Walkthrough
         section "Operator Live Test" and tells the acceptance review (AR) whether the live review is complete.
Path: LCM_Inventory/tools/lcm_live_review.py
Authors: Rolf, Claude
Version: 10.8.7
Status: Production Engine
Date: 2026-12-22 15:02:49
Implementation Choices (CRP-386): the step script is the "Live Test" table of the item's Specification (columns #,
Action, Expected, Gate 0); tables live_review_runs / live_review_steps in proposals.db (schema setup through
guarded_schema_setup: automatic restructuring backup; publish projection in proposals.sql at push); a failed step
is added to the running item's Specification section "Live Review Findings" (learned advice B1: no new ticket);
the AI records only what the operator answered (never `passed` on its own). LCM_PROPOSALS_DB_PATH redirects the
store and LCM_PROPOSALS_DIR the bundle root for tests.
Implementation Choices (CRP-434): a subsystem keeps its own proposal store (RULE-SUB-008, e.g.
SystemConfiguration/docs/Proposals); the bundle of an item is looked up in LCM_Inventory/docs/Proposals first,
then in every <repository>/docs/Proposals below the git root (ledger IDs are unique across repositories).
Implementation Choices (CRP-419): --note-b64 (record, dispose) takes the note Base64-encoded (UTF-8); the live review
page (Show-LiveReview.py) uses it, so no page text reaches the command line as such.
Usage:
  lcm_live_review.py start  <ID>
  lcm_live_review.py record <ID> <step> passed|failed|skipped [--note TEXT | --note-b64 B64] [--env TEXT]
  lcm_live_review.py dispose <ID> <step> continue|fix_now|defer [--note TEXT | --note-b64 B64]
  lcm_live_review.py status <ID>
  lcm_live_review.py render <ID>
  lcm_live_review.py check  <ID>      exit 0 = complete or no script, 1 = open or failed
"""

import argparse
import base64
import binascii
import glob
import os
import re
import sqlite3
import sys
from datetime import datetime

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helper also under -I
from lcm_db_store import guarded_schema_setup  # noqa: E402  (absorbed lcm_db_backup.py, CRP-358)

REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.environ.get("LCM_PROPOSALS_DB_PATH") or os.path.join(REPO_ROOT, "data", "proposals", "proposals.db")
PROPOSALS_DIR = os.environ.get("LCM_PROPOSALS_DIR") or os.path.join(REPO_ROOT, "docs", "Proposals")
RESULTS = ("passed", "failed", "skipped")
DISPOSITIONS = ("continue", "fix_now", "defer")


def now():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def setup_schema(conn):
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS live_review_runs (
            run_id INTEGER PRIMARY KEY AUTOINCREMENT,
            crp_id TEXT NOT NULL,
            started_at TEXT NOT NULL,
            finished_at TEXT,
            state TEXT NOT NULL CHECK (state IN ('open', 'passed', 'failed', 'dispositioned', 'superseded'))
        )
        """
    )
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS live_review_steps (
            run_id INTEGER NOT NULL REFERENCES live_review_runs(run_id),
            step_no INTEGER NOT NULL,
            action TEXT NOT NULL,
            expected TEXT,
            gate0_clause TEXT,
            result TEXT NOT NULL DEFAULT 'pending' CHECK (result IN ('pending', 'passed', 'failed', 'skipped')),
            disposition TEXT CHECK (disposition IS NULL OR disposition IN ('continue', 'fix_now', 'defer')),
            note TEXT,
            environment TEXT,
            recorded_at TEXT,
            PRIMARY KEY (run_id, step_no)
        )
        """
    )
    conn.execute("CREATE INDEX IF NOT EXISTS idx_live_review_runs_crp ON live_review_runs(crp_id)")


def open_db():
    guarded_schema_setup(DB_PATH, setup_schema, "proposals")
    conn = sqlite3.connect(DB_PATH, timeout=5)
    conn.execute("PRAGMA busy_timeout = 5000")
    return conn


def norm_id(item):
    m = re.match(r"(?i)^(CRP|BUG)-?(\d+)$", item.strip())
    if not m:
        sys.exit(f"invalid item id: {item}")
    return f"{m.group(1).upper()}-{int(m.group(2)):03d}"


def bundle_file(item, kind):
    """kind: Specification / Walkthrough; new names first (CRP-359), legacy names after."""
    prefix, number = item.split("-")
    pattern = f"{int(number):03d}_{prefix}-*"
    dirs = sorted(glob.glob(os.path.join(PROPOSALS_DIR, pattern)))
    if not dirs and not os.environ.get("LCM_PROPOSALS_DIR"):  # CRP-434: subsystem proposal stores
        dirs = sorted(glob.glob(os.path.join(os.path.dirname(REPO_ROOT), "*", "docs", "Proposals", pattern)))
    if not dirs:
        sys.exit(f"no bundle found for {item} under {PROPOSALS_DIR} or a repository proposal store")
    for name in (f"{kind} {item}.md", f"{kind}.md"):
        path = os.path.join(dirs[0], name)
        if os.path.exists(path):
            return path
    sys.exit(f"no {kind} document in {dirs[0]}")


def read_text(path):
    with open(path, "r", encoding="utf-8") as f:
        return f.read()


def write_text(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def parse_script(spec_text):
    """Steps of the first table after a 'Live Test' heading: (no, action, expected, gate0)."""
    lines = spec_text.splitlines()
    start = next((i for i, ln in enumerate(lines) if re.match(r"^#{2,4}\s+(\d+\.\s*)?Live Test\b", ln)), None)
    if start is None:
        return []
    rows = []
    header = None
    for ln in lines[start + 1:]:
        if re.match(r"^#{1,4}\s", ln):
            break
        if not ln.strip().startswith("|"):
            if rows or header:
                if not ln.strip():
                    continue
                break
            continue
        cells = [c.strip() for c in ln.strip().strip("|").split("|")]
        if header is None:
            header = [c.lower() for c in cells]
            continue
        if all(re.match(r"^:?-+:?$", c) for c in cells):
            continue
        row = dict(zip(header, cells))
        no = row.get("#") or row.get("no") or row.get("step")
        if not no or not no.isdigit():
            continue
        rows.append((int(no), row.get("action", ""), row.get("expected", ""),
                     next((v for k, v in row.items() if k.startswith("gate 0") or k.startswith("gate0")), "")))
    return rows


def latest_run(conn, item):
    return conn.execute(
        "SELECT run_id, state, started_at, finished_at FROM live_review_runs WHERE crp_id = ? AND state <> 'superseded' "
        "ORDER BY run_id DESC LIMIT 1", (item,)).fetchone()


def refresh_state(conn, run_id):
    rows = conn.execute("SELECT result, disposition FROM live_review_steps WHERE run_id = ?", (run_id,)).fetchall()
    if any(r == "pending" for r, _ in rows):
        state = "failed" if any(r == "failed" and d is None for r, d in rows) else "open"
    elif any(r == "failed" and d is None for r, d in rows):
        state = "failed"
    elif any(r == "failed" for r, _ in rows):
        state = "dispositioned"
    else:
        state = "passed"
    finished = now() if state in ("passed", "dispositioned") else None
    conn.execute("UPDATE live_review_runs SET state = ?, finished_at = ? WHERE run_id = ?", (state, finished, run_id))
    return state


def cmd_start(item):
    steps = parse_script(read_text(bundle_file(item, "Specification")))
    if not steps:
        sys.exit(f"{item}: no 'Live Test' table in the Specification; write the step script first")
    conn = open_db()
    conn.execute("UPDATE live_review_runs SET state = 'superseded' WHERE crp_id = ? AND state IN ('open', 'failed')", (item,))
    cur = conn.execute("INSERT INTO live_review_runs (crp_id, started_at, state) VALUES (?, ?, 'open')", (item, now()))
    run_id = cur.lastrowid
    conn.executemany(
        "INSERT INTO live_review_steps (run_id, step_no, action, expected, gate0_clause) VALUES (?, ?, ?, ?, ?)",
        [(run_id, no, a, e, g) for no, a, e, g in steps])
    conn.commit()
    conn.close()
    print(f"[LIVE REVIEW] {item} run {run_id} started with {len(steps)} step(s)")
    for no, a, e, g in steps:
        print(f"  {no}. {a}  -> expected: {e}" + (f"  [{g}]" if g else ""))


def add_finding(item, run_id, step_no, action, note):
    spec = bundle_file(item, "Specification")
    text = read_text(spec)
    entry = f"- {now()} run {run_id} step {step_no} ({action}): {note or 'failed (no note)'}"
    heading = "## Live Review Findings"
    if heading in text:
        i = text.index(heading) + len(heading)
        j = text.find("\n## ", i)
        j = len(text) if j < 0 else j
        section = text[i:j].rstrip("\n")
        text = text[:i] + section + "\n" + entry + "\n" + text[j:]
    else:
        text = text.rstrip("\n") + f"\n\n{heading}\n\n{entry}\n"
    write_text(spec, text)


def cmd_record(item, step_no, result, note, env):
    conn = open_db()
    run = latest_run(conn, item)
    if not run:
        sys.exit(f"{item}: no live review run; start one first")
    run_id = run[0]
    row = conn.execute("SELECT action FROM live_review_steps WHERE run_id = ? AND step_no = ?", (run_id, step_no)).fetchone()
    if not row:
        sys.exit(f"{item}: run {run_id} has no step {step_no}")
    conn.execute(
        "UPDATE live_review_steps SET result = ?, note = ?, environment = ?, recorded_at = ?, disposition = NULL "
        "WHERE run_id = ? AND step_no = ?", (result, note, env, now(), run_id, step_no))
    state = refresh_state(conn, run_id)
    conn.commit()
    conn.close()
    if result == "failed":
        add_finding(item, run_id, step_no, row[0], note)
    print(f"[LIVE REVIEW] {item} run {run_id} step {step_no}: {result}; run state {state}")


def cmd_dispose(item, step_no, disposition, note):
    conn = open_db()
    run = latest_run(conn, item)
    if not run:
        sys.exit(f"{item}: no live review run")
    run_id = run[0]
    res = conn.execute("SELECT result FROM live_review_steps WHERE run_id = ? AND step_no = ?", (run_id, step_no)).fetchone()
    if not res or res[0] != "failed":
        sys.exit(f"{item}: step {step_no} is not failed; only failed steps get a disposition")
    extra = f" | disposition {disposition}" + (f": {note}" if note else "")
    conn.execute("UPDATE live_review_steps SET disposition = ?, note = COALESCE(note, '') || ? WHERE run_id = ? AND step_no = ?",
                 (disposition, extra, run_id, step_no))
    state = refresh_state(conn, run_id)
    conn.commit()
    conn.close()
    print(f"[LIVE REVIEW] {item} run {run_id} step {step_no}: disposition {disposition}; run state {state}")


def steps_of(conn, run_id):
    return conn.execute(
        "SELECT step_no, action, expected, gate0_clause, result, disposition, note, environment, recorded_at "
        "FROM live_review_steps WHERE run_id = ? ORDER BY step_no", (run_id,)).fetchall()


def cmd_status(item):
    conn = open_db()
    run = latest_run(conn, item)
    if not run:
        print(f"{item}: no live review run")
        return
    print(f"{item} run {run[0]}: {run[1]} (started {run[2]}" + (f", finished {run[3]})" if run[3] else ")"))
    for no, a, e, g, r, d, n, env, at in steps_of(conn, run[0]):
        print(f"  {no}. [{r}{'/' + d if d else ''}] {a}" + (f"  note: {n}" if n else ""))
    conn.close()


def cmd_render(item):
    conn = open_db()
    run = latest_run(conn, item)
    if not run:
        sys.exit(f"{item}: no live review run to render")
    rows = steps_of(conn, run[0])
    conn.close()
    lines = [
        "## Operator Live Test",
        "",
        f"Generated by `tools/lcm_live_review.py` from run {run[0]} ({run[2]} .. {run[3] or 'open'}), state **{run[1]}**. "
        "The operator ran every step in the operator's own environment; the AI recorded the answers.",
        "",
        "| # | Action | Expected | Gate 0 | Result | Note | Recorded |",
        "|---:|:---|:---|:---|:---|:---|:---|",
    ]
    for no, a, e, g, r, d, n, env, at in rows:
        res = r + (f" ({d})" if d else "")
        cell = (n or "").replace("|", "/")
        lines.append(f"| {no} | {a} | {e} | {g} | {res} | {cell} | {at or ''} |")
    block = "\n".join(lines) + "\n"
    wt = bundle_file(item, "Walkthrough")
    text = read_text(wt)
    heading = "## Operator Live Test"
    if heading in text:
        i = text.index(heading)
        j = text.find("\n## ", i + len(heading))
        text = text[:i] + block + (text[j + 1:] if j >= 0 else "")
    else:
        text = text.rstrip("\n") + "\n\n" + block
    write_text(wt, text)
    print(f"[LIVE REVIEW] rendered run {run[0]} into {wt}")


def cmd_check(item):
    steps = parse_script(read_text(bundle_file(item, "Specification")))
    if not steps:
        print(f"{item}: no live test script; nothing to check")
        return 0
    conn = open_db()
    run = latest_run(conn, item)
    conn.close()
    if not run:
        print(f"{item}: live test script present but no live review run")
        return 1
    ok = run[1] in ("passed", "dispositioned")
    print(f"{item}: live review run {run[0]} is {run[1]}" + ("" if ok else " (not complete)"))
    return 0 if ok else 1


def main():
    ap = argparse.ArgumentParser(description="Guided operator live review (CRP-386)")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("start", "status", "render", "check"):
        sub.add_parser(name).add_argument("item")
    rec = sub.add_parser("record")
    rec.add_argument("item")
    rec.add_argument("step", type=int)
    rec.add_argument("result", choices=RESULTS)
    rec.add_argument("--note")
    rec.add_argument("--note-b64", dest="note_b64")
    rec.add_argument("--env")
    dis = sub.add_parser("dispose")
    dis.add_argument("item")
    dis.add_argument("step", type=int)
    dis.add_argument("disposition", choices=DISPOSITIONS)
    dis.add_argument("--note")
    dis.add_argument("--note-b64", dest="note_b64")
    args = ap.parse_args()
    item = norm_id(args.item)
    if getattr(args, "note_b64", None):
        try:
            args.note = base64.b64decode(args.note_b64, validate=True).decode("utf-8")
        except (binascii.Error, UnicodeDecodeError):
            sys.exit("--note-b64 is not Base64-encoded UTF-8 text")
    if args.cmd == "start":
        cmd_start(item)
    elif args.cmd == "record":
        cmd_record(item, args.step, args.result, args.note, args.env)
    elif args.cmd == "dispose":
        cmd_dispose(item, args.step, args.disposition, args.note)
    elif args.cmd == "status":
        cmd_status(item)
    elif args.cmd == "render":
        cmd_render(item)
    elif args.cmd == "check":
        sys.exit(cmd_check(item))


if __name__ == "__main__":
    main()
