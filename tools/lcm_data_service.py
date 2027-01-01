#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Module: tools/lcm_data_service.py
Purpose: Resident read-only data service of the standard displays (CRP-382 decision C): answers registered views of
         proposals.db and tools.db and the document sources of the proposal displays as JSON on 127.0.0.1, for the
         DO daemon only (its client key); the daemon starts it, restarts it and stops it.
Path: LCM_Inventory/tools/lcm_data_service.py
Authors: Rolf, Claude
Version: 11.0.0
Status: Production Engine
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-266 step 1): views control_state and control_preview answer from Status Control
  (lcm_status_control.py), read-only.
Implementation Choices (CRP-266 step 3): POST /control/execute (forwarded by the daemon for authenticated callers) is
  the only request that changes anything; one execution at a time.
Implementation Choices (CRP-416): view supervision (tasks and runs of the supervision inventory, read-only through
  LCM_Supervision_Inventory/tools/lcm_supervision_store.py read_payload; source data/supervision.db), the live data of
  the Supervision Hub; the store module counts as imported code (a change ends the service).
Implementation Choices (CRP-382 S4): views of the tool and strategy displays reuse the code of their former renderers
  (sync_tool_catalog_db.export_catalog / export_intents, sync_proposals_db.export_strategies, Show-Atoms.load_atoms,
  Show-Home.build_rows / load_snapshots); tool_catalog ports the order, index and metrics of Show-ToolsExplorer.ps1 /
  Measure-LcmToolCatalogMetrics so the page computes no catalog rules of its own. Each view declares its sources
  (database files, folder trees); the revision is built from them.
Implementation Choices (CRP-382 S1):
  - Only registered views are served (VIEWS); no SQL comes from the network. A view is either a SQLite view of
    tools.db, the ledger document of proposals.db (lcm_proposal_store.export_document, the shape the displays read),
    or a file source of the proposal displays (document index, one document, activity log, review receipts).
  - Every query opens a short read-only connection (mode=ro, busy timeout 5 s) and closes it: a resident open handle
    would block the atomic replace of a database file on Windows (lcm_db_store restore, os.replace). Change
    detection uses the file's modification time and size; a view's result is cached until its revision changes.
  - Caller authentication: the X-LCM-Key header must equal the DO daemon's per-boot key (%LOCALAPPDATA%\\LCM\\do.key,
    re-read when the file changes); requests with browser markers (Origin, Sec-Fetch-*) are refused, so a web page
    cannot query the service directly (it reads through the daemon's same-origin /data route).
  - Lifecycle: the daemon starts the service non-elevated through its DoT launcher and checks /health; the service
    exits when the daemon no longer answers (3 checks, 20 s apart) and when its own code or the store code it imports
    changes (the daemon then starts the new code), so no orphan and no stale code stays resident.
  - WAL stays off (operator decision 2026-12-19): the store engine replaces database files atomically, and a WAL
    side file left next to a replaced database could be applied to the new one.
  - The ledger revision also covers the proposal text files (docs/Proposals/_blobs: newest time and entry count):
    the store writes them after its database commit, so a revision of the database file alone could keep an export
    taken between commit and text write (old prose) until the next ledger write. The export itself runs in one read
    transaction (lcm_proposal_store.export_document), so it never mixes rows from before and after a write.
Implementation Choices (CRP-419): `query` (CLI, read-only) prints one JSON line per matching row of a payload view
  (list rows; entries of the intents, ledger, tool catalog and home documents) with the fields that matched; tokens as
  in the displays (term, !term, field:value, field:!value; all must hold). View live_review: the latest run per item
  with its steps (tables of tools/lcm_live_review.py), for the guided live review page.
Caveats: the document index is rescanned at most every 10 s (about 50 ms per scan); a new document appears in the
index within that time. The service answers the operator's own processes only (key file in the user profile).
"""

import argparse
import hashlib
import hmac
import importlib.util
import json
import os
import re
import sqlite3
import sys
import threading
import time
import urllib.parse
import urllib.request
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # RULE-PY-007: sibling helpers also under -I
import lcm_proposal_store  # noqa: E402
import lcm_review_page  # noqa: E402
import lcm_status_control  # noqa: E402
import sync_proposals_db  # noqa: E402
import sync_tool_catalog_db  # noqa: E402

VERSION = "10.8.4"
TOOLS_DIR = os.path.dirname(os.path.abspath(__file__))
INVENTORY_ROOT = os.path.dirname(TOOLS_DIR)
GIT_ROOT = os.path.dirname(INVENTORY_ROOT)
PROPOSALS_DB = os.path.join(INVENTORY_ROOT, "data", "proposals", "proposals.db")
TOOLS_DB = os.path.join(INVENTORY_ROOT, "data", "tools", "tools.db")
ACTIVITY_LOG = os.path.join(INVENTORY_ROOT, "logs", "cm_activity.log")
REVIEWS_DIR = os.path.join(INVENTORY_ROOT, "data", "reviews")
PLANS_DIR = os.path.join(INVENTORY_ROOT, "data", "proposals", "plans")
BLOBS_ROOT = os.path.join(GIT_ROOT, *lcm_proposal_store.TEXT_ROOT.split("/"))  # prose columns of the ledger
SNAPSHOT_ROOT = os.path.join(INVENTORY_ROOT, "data", "artifacts", "failure-analysis")
LOG_DIR = os.path.join(INVENTORY_ROOT, "data", "logs", "lcm")
SUPERVISION_TOOLS = os.path.join(GIT_ROOT, "LCM_Supervision_Inventory", "tools")  # CRP-416
SUPERVISION_DB = os.path.join(GIT_ROOT, "LCM_Supervision_Inventory", "data", "supervision.db")
DEFAULT_PORT = 9877
DEFAULT_DAEMON_PORT = 9876
KEY_HEADER = "X-LCM-Key"
DOCUMENT_TTL = 10.0
WATCH_INTERVAL = 20.0
WATCH_FAILURES = 3
# Code whose change ends the service (the daemon starts the new code).
WATCHED_CODE = (os.path.abspath(__file__),) + tuple(os.path.join(TOOLS_DIR, name) for name in (
    "lcm_proposal_store.py", "lcm_status_control.py", "lcm_review_page.py", "lcm_tool_actions.py", "lcm_review_table.py", "lcm_readiness.py", "lcm_lifecycle_tables.py", "lcm_db_store.py", "sync_tool_catalog_db.py", "sync_proposals_db.py",
    "lcm_display_registry.py", "Show-Atoms.py", "Show-Home.py")) + (
    os.path.join(SUPERVISION_TOOLS, "lcm_supervision_store.py"),)
# Repository documents of the proposal displays (same set the Control Hub renderer gathered before CRP-382).
ROOT_DOCS = ("Architecture.md", "Requirements.md", "Implementation.md", "README.md")
DOCS_DOCS = ("Architecture.md", "Requirements.md", "Implementation.md", "CM_POLICIES.md")
SKIPPED_DIRS = ("tools", "scratch", "data", "logs")

# Registered views: name -> (kind, source, description). kind: sqlite (a view of tools.db), ledger, documents,
# document, activity_log, review_receipts, tool_catalog, intents, atoms, strategies, home.
VIEWS = {
    "proposals": ("ledger", "proposals.db", "ledger document (proposals, cohorts, obligations, settings)"),
    "documents": ("documents", "workspace documents", "keys of the repository and proposal documents"),
    "document": ("document", "workspace documents", "one document by key (?key=)"),
    "activity_log": ("activity_log", "LCM_Inventory/logs/cm_activity.log", "CM activity log text"),
    "review_receipts": ("review_receipts", "LCM_Inventory/data/reviews", "receipts of one item (?tag=&sha=&names=)"),
    "user_tools": ("sqlite", "tools.db:v_user_tools", "tools of the operator audience"),
    "developer_tools": ("sqlite", "tools.db:v_developer_tools", "tools of the developer audience"),
    "tool_intents_summary": ("sqlite", "tools.db:v_tool_intents_summary", "tool intents with call statistics"),
    "atoms": ("atoms", "tools.db", "atoms with owning tool, level, callers and conflicts (Show-Atoms)"),
    "tool_catalog": ("tool_catalog", "tools.db", "Tool Explorer catalog: ordered tools with index, metrics, options"),
    "intents": ("intents", "tools.db", "tool intents document with call statistics"),
    "strategies": ("strategies", "proposals.db", "strategies with their CRPs"),
    "home": ("home", "tools.db, proposals.db, failure-analysis reports", "rows and reports of the home page"),
    "live_review": ("live_review", "proposals.db", "latest live review run per item with its steps"),
    "supervision": ("supervision", "supervision.db", "supervision tasks with their derived state and the run history"),
    "review_table": ("review_table", "review table of an item bundle", "rows, choices and requests (?item=), CRP-532"),
    "control_state": ("control", "proposals.db", "lifecycle state and actions of a target (?target=), CRP-266"),
    "control_preview": ("control", "proposals.db", "what an action would change (?target=&action=&revision=&value=), CRP-266"),
}
# Views a display payload may combine (single-document views need arguments and are queried on demand).
PAYLOAD_VIEWS = ("proposals", "documents", "user_tools", "developer_tools", "tool_intents_summary", "atoms",
                 "tool_catalog", "intents", "strategies", "home", "live_review", "supervision")
LIVE_REVIEW_RUNS = 30  # latest runs shown on the live review page
# Tool Explorer: the runner itself is not listed (Show-ToolsExplorer.ps1, CRP-182).
EXPLORER_STEMS = ("show-toolsexplorer", "toolsexplorer", "toolexplorer")
EXPLORER_SHORT_NAMES = ("toolsexplorer", "toolexplorer")
BASE_SUBSYSTEMS = ("HaSSD06", "LCM", "LCM_AI", "LCM_Inventory", "SystemConfiguration")


def now_text():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def stamp_text(ns):
    return datetime.fromtimestamp(ns / 1e9).strftime("%Y-%m-%d %H:%M:%S") if ns else ""


def file_mark(path):
    """(mtime_ns, size) of a file, (0, 0) when missing."""
    try:
        st = os.stat(path)
        return st.st_mtime_ns, st.st_size
    except OSError:
        return 0, 0


def tree_mark(root):
    """(newest mtime_ns, entry count) of a folder tree (folders included, so a deletion counts); (0, 0) if missing."""
    newest, count = 0, 0
    stack = [root]
    while stack:
        folder = stack.pop()
        try:
            with os.scandir(folder) as entries:
                for entry in entries:
                    newest = max(newest, entry.stat().st_mtime_ns)
                    count += 1
                    if entry.is_dir():
                        stack.append(entry.path)
        except OSError:
            continue
    return newest, count


def load_renderer(file_name):
    """Import a renderer module whose file name is no identifier (Show-Atoms.py, Show-Home.py)."""
    path = os.path.join(TOOLS_DIR, file_name)
    spec = importlib.util.spec_from_file_location("lcm_renderer_" + re.sub(r"\W", "_", file_name), path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


show_atoms = load_renderer("Show-Atoms.py")
show_home = load_renderer("Show-Home.py")
sys.path.insert(0, SUPERVISION_TOOLS)  # RULE-PY-007: the supervision inventory store (CRP-416)
import lcm_supervision_store  # noqa: E402


def _text(value):
    return "" if value is None else str(value)


def tool_catalog_view(db_path):
    """Tool Explorer data: the order and index of Show-ToolsExplorer.ps1 (CRP-182) and the metrics and option lists of
    Measure-LcmToolCatalogMetrics, computed from tools.db."""
    catalog = [t for t in sync_tool_catalog_db.export_catalog(db_path)
               if os.path.splitext(_text(t.get("Name")))[0].lower() not in EXPLORER_STEMS
               and _text(t.get("ShortName")).lower() not in EXPLORER_SHORT_NAMES]
    seq = re.compile(r"^@(\d+)-")
    at00 = sorted((t for t in catalog if _text(t["Name"]).lower().startswith("@00-")), key=lambda t: _text(t["Name"]).lower())
    at_seq = sorted((t for t in catalog if seq.match(_text(t["Name"])) and not _text(t["Name"]).lower().startswith("@00-")),
                    key=lambda t: int(seq.match(_text(t["Name"])).group(1)))
    others = sorted((t for t in catalog if not seq.match(_text(t["Name"]))),
                    key=lambda t: (_text(t.get("ShortName")).strip() or _text(t["Name"])).lower())
    for i, t in enumerate(at00):
        t["Index"] = -(len(at00) - i)
    for t in at_seq:
        t["Index"] = int(seq.match(_text(t["Name"])).group(1))
    users = [t for t in others if _text(t.get("Audience")).lower() == "user"]
    devs = [t for t in others if _text(t.get("Audience")).lower() != "user"]
    for i, t in enumerate(users):
        t["Index"] = 1001 + i
    for i, t in enumerate(devs):
        t["Index"] = 2001 + i
    tools = at00 + at_seq + users + devs

    def role_in(t, roles):
        return _text(t.get("Role")).lower() in roles

    subsystems = {s for s in BASE_SUBSYSTEMS}
    subsystems.update(_text(t.get("Group")) for t in tools if _text(t.get("Group")).strip())
    subsystems.discard("LCD")
    envs = {os.path.splitext(_text(t.get("Name")))[1].lstrip(".").upper() for t in tools}
    envs.discard("")
    metrics = {
        "Total": len(tools),
        "User": sum(1 for t in tools if _text(t.get("Audience")).lower() == "user"),
        "Dev": sum(1 for t in tools if _text(t.get("Audience")).lower() == "developer"),
        "Admin": sum(1 for t in tools if sync_tool_catalog_db.admin_level(t.get("Admin")) == 1),
        "NoExit": sum(1 for t in tools if t.get("NoExit") is True),
        "Invariants": sum(1 for t in tools if role_in(t, ("invariants", "systeminvariants"))),
        "Customizations": sum(1 for t in tools if role_in(t, ("customization", "systemcustomization"))),
        "Repair": sum(1 for t in tools if role_in(t, ("repair", "systemrepair"))),
        "HaCount": sum(1 for t in tools if _text(t.get("Group")) == "HaSSD06"
                       or _text(t.get("Domain")).lower().startswith("hassd06")),
    }
    lists = {
        "Tools": sorted({_text(t.get("Name")) for t in tools if _text(t.get("Name")).strip()},
                       key=str.upper),  # OrdinalIgnoreCase (upper-case ordinal) as in Measure-LcmToolCatalogMetrics
        "Subsystems": sorted(subsystems, key=str.lower),
        "Roles": sorted({_text(t.get("Role")) for t in tools if t.get("Role")}, key=str.lower),
        "Categories": sorted({_text(t.get("Category")) for t in tools if t.get("Category")}, key=str.lower),
        "Envs": sorted(envs),
    }
    return {"tools": tools, "metrics": metrics, "lists": lists,
            "options": {"Subsystems": lists["Subsystems"], "Categories": lists["Categories"]}}


def live_review_view(db_path):
    """Latest non-superseded run per item (newest first) with its steps; empty before the first run."""
    conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    try:
        conn.row_factory = sqlite3.Row
        names = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type = 'table'")}
        if not {"live_review_runs", "live_review_steps"} <= names:
            return {"runs": []}
        runs, seen = [], set()
        for r in conn.execute("SELECT run_id, crp_id, started_at, finished_at, state FROM live_review_runs "
                              "WHERE state <> 'superseded' ORDER BY run_id DESC"):
            if r["crp_id"] in seen:
                continue
            seen.add(r["crp_id"])
            runs.append(dict(r, steps=[]))
            if len(runs) >= LIVE_REVIEW_RUNS:
                break
        by_run = {r["run_id"]: r for r in runs}
        if by_run:
            marks = ",".join("?" for _ in by_run)
            for s in conn.execute("SELECT run_id, step_no, action, expected, gate0_clause, result, disposition, note, "
                                  "environment, recorded_at FROM live_review_steps WHERE run_id IN (" + marks + ") "
                                  "ORDER BY run_id, step_no", list(by_run)):
                by_run[s["run_id"]]["steps"].append(dict(s))
        return {"runs": runs}
    finally:
        conn.close()


def view_rows(name, data):
    """Rows of a payload view for the query action."""
    if name == "proposals":
        return list(data.get("proposals", []))
    if name == "intents":
        return [dict({"intent": key}, **value) for key, value in data.get("intents", {}).items()]
    if name == "tool_catalog":
        return list(data.get("tools", []))
    if name == "home":
        return list(data.get("displays", []))
    if name == "live_review":
        return list(data.get("runs", []))
    return list(data) if isinstance(data, list) else [data]


def match_row(row, terms, width=60):
    """Search tokens of the displays (term, !term, field:value, field:!value; all must hold). Returns the matched
    fields with a text excerpt, or None when the row does not match."""
    flat = {k: v if isinstance(v, str) else json.dumps(v, ensure_ascii=False) for k, v in row.items()}
    matched = {}
    for term in terms:
        neg = term.startswith("!")
        text = term[1:] if neg else term
        field = None
        if ":" in text:
            field, text = text.split(":", 1)
            if text.startswith("!"):
                neg, text = not neg, text[1:]
        text = text.lower()
        if not text:
            continue
        hits = [f for f in flat if (field is None or f.lower() == field.lower()) and text in flat[f].lower()]
        if neg and hits:
            return None
        if not neg and not hits:
            return None
        for f in ([] if neg else hits):
            at = flat[f].lower().find(text)
            start = max(0, at - width // 2)
            matched[f] = flat[f][start:at + len(text) + width // 2]
    return matched


def default_key_path():
    base = os.environ.get("LOCALAPPDATA") or os.environ.get("TEMP") or "."
    return os.path.join(base, "LCM", "do.key")


class ServiceLog:
    """Start, stop and error lines (no per-request lines: the displays poll every 2.5 s)."""

    def __init__(self, path):
        self.path = path
        self.lock = threading.Lock()
        if path:
            os.makedirs(os.path.dirname(path), exist_ok=True)

    def write(self, level, text):
        if not self.path:
            return
        with self.lock:
            with open(self.path, "a", encoding="utf-8", newline="\n") as fh:
                fh.write("[" + now_text() + "] [" + level + "] " + text + "\n")


class DataStore:
    """Registered views with revision-keyed caches."""

    def __init__(self, git_root=GIT_ROOT, proposals_db=PROPOSALS_DB, tools_db=TOOLS_DB, blobs_root=BLOBS_ROOT,
                 snapshot_root=SNAPSHOT_ROOT, supervision_db=SUPERVISION_DB):
        self.git_root = git_root
        self.supervision_db = supervision_db
        self.proposals_db = proposals_db
        self.blobs_root = blobs_root
        self.snapshot_root = snapshot_root
        self.tools_db = tools_db
        self.lock = threading.Lock()
        self.cache = {}  # view -> (revision, json bytes, as_of)
        self.doc_index = None  # (scanned_at, keys, revision, as_of_ns)

    # ------------------------------------------------------------------ revisions
    def _documents(self):
        with self.lock:
            if self.doc_index is not None and time.monotonic() - self.doc_index[0] < DOCUMENT_TTL:
                return self.doc_index
        keys, newest = scan_documents(self.git_root)
        digest = hashlib.sha1("\n".join(keys).encode("utf-8") + str(newest).encode("ascii")).hexdigest()[:16]
        entry = (time.monotonic(), keys, digest, newest)
        with self.lock:
            self.doc_index = entry
        return entry

    def revision(self, name):
        """(revision, as_of_ns) of a payload view."""
        kind = VIEWS[name][0]
        if kind == "documents":
            _, _, digest, newest = self._documents()
            return digest, newest
        files, trees = self._sources(kind)
        marks = [file_mark(f) for f in files] + [tree_mark(t) for t in trees]
        return "-".join("{0}.{1}".format(*m) for m in marks), max(m[0] for m in marks)

    def _sources(self, kind):
        """(database files, folder trees) a view reads; their marks make its revision."""
        if kind == "ledger":
            return [self.proposals_db], [self.blobs_root]  # text files are written after the database commit
        if kind in ("sqlite", "tool_catalog", "intents", "atoms"):
            return [self.tools_db], []
        if kind in ("strategies", "live_review"):
            return [self.proposals_db], []
        if kind == "home":
            return [self.tools_db, self.proposals_db], [self.snapshot_root]
        if kind == "supervision":
            return [self.supervision_db], []
        raise KeyError(kind)

    def combined_revision(self, names):
        parts, newest = [], 0
        for name in names:
            rev, as_of = self.revision(name)
            parts.append(name + "=" + rev)
            newest = max(newest, as_of)
        return hashlib.sha1("|".join(parts).encode("utf-8")).hexdigest()[:20], newest

    # ------------------------------------------------------------------ view data
    def view_bytes(self, name):
        """JSON bytes of a payload view (cached by revision)."""
        rev, as_of = self.revision(name)
        with self.lock:
            hit = self.cache.get(name)
        if hit is not None and hit[0] == rev:
            return hit[1], rev, as_of
        data = self._load(name)
        blob = json.dumps(data, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
        with self.lock:
            self.cache[name] = (rev, blob, as_of)
        return blob, rev, as_of

    def _load(self, name):
        kind, source, _ = VIEWS[name]
        if kind == "ledger":
            return lcm_proposal_store.export_document(self.proposals_db)
        if kind == "documents":
            return self._documents()[1]
        if kind == "sqlite":
            view = source.split(":", 1)[1]
            return query_view(self.tools_db, view)
        if kind == "tool_catalog":
            return tool_catalog_view(self.tools_db)
        if kind == "intents":
            return sync_tool_catalog_db.export_intents(self.tools_db)
        if kind == "atoms":
            return show_atoms.load_atoms(self.tools_db)
        if kind == "strategies":
            return sync_proposals_db.export_strategies(self.proposals_db)["strategies"]
        if kind == "home":
            return {"displays": show_home.build_rows(self.tools_db, self.proposals_db),
                    "snapshots": show_home.load_snapshots(self.snapshot_root)}
        if kind == "live_review":
            return live_review_view(self.proposals_db)
        if kind == "supervision":
            return lcm_supervision_store.read_payload(self.supervision_db)
        raise KeyError(name)

    def document(self, key):
        """Content of one indexed document; None when the key is not in the index (no path from the network)."""
        keys = self._documents()[1]
        if key not in keys:
            with self.lock:
                self.doc_index = None  # a new document may have appeared since the last scan
            keys = self._documents()[1]
            if key not in keys:
                return None
        path = os.path.join(self.git_root, *key.split("/"))
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()

    def activity_log(self):
        if not os.path.exists(ACTIVITY_LOG):
            return ""
        with open(ACTIVITY_LOG, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()

    def review_receipts(self, tag, sha, names):
        """Receipts of one item: a declared receipt file name, the item tag or its commit SHA in the content."""
        found = []
        if not os.path.isdir(REVIEWS_DIR):
            return found
        tag, sha = (tag or "").strip(), (sha or "").strip().lower()
        wanted = {n.strip().lower() for n in names if n.strip()}
        for entry in sorted(os.scandir(REVIEWS_DIR), key=lambda e: e.name):
            if not entry.is_file() or not entry.name.lower().endswith(".json"):
                continue
            with open(entry.path, "r", encoding="utf-8", errors="replace") as fh:
                content = fh.read()
            if (entry.name.lower() in wanted or (tag and tag in content) or (sha and sha in content.lower())):
                rel = os.path.relpath(entry.path, self.git_root).replace("\\", "/")
                found.append({"path": rel, "content": content})
        return found


def scan_documents(git_root):
    """Keys (git-root relative, '/') of the repository documents and proposal documents; newest mtime_ns."""
    keys, newest = [], 0

    def add(path, key):
        nonlocal newest
        keys.append(key)
        newest = max(newest, file_mark(path)[0])

    for entry in sorted(os.scandir(git_root), key=lambda e: e.name):
        if not entry.is_dir() or entry.name.startswith(".") or entry.name in SKIPPED_DIRS:
            continue
        repo = entry.name
        for leaf in ROOT_DOCS:
            path = os.path.join(entry.path, leaf)
            if os.path.isfile(path):
                add(path, repo + "/" + leaf)
        path = os.path.join(entry.path, "install", "Installation.md")
        if os.path.isfile(path):
            add(path, repo + "/install/Installation.md")
        for leaf in DOCS_DOCS:
            path = os.path.join(entry.path, "docs", leaf)
            if os.path.isfile(path):
                add(path, repo + "/docs/" + leaf)
        proposals = os.path.join(entry.path, "docs", "Proposals")
        if os.path.isdir(proposals):
            for folder, subdirs, files in os.walk(proposals):
                subdirs.sort()
                newest = max(newest, file_mark(folder)[0])
                for leaf in sorted(files):
                    if leaf.lower().endswith(".md"):
                        path = os.path.join(folder, leaf)
                        add(path, os.path.relpath(path, git_root).replace("\\", "/"))
    if os.path.isdir(PLANS_DIR):
        for folder, subdirs, files in os.walk(PLANS_DIR):
            subdirs.sort()
            for leaf in sorted(files):
                if leaf.lower().endswith(".md"):
                    path = os.path.join(folder, leaf)
                    add(path, os.path.relpath(path, git_root).replace("\\", "/"))
    return keys, newest


def query_view(db_path, view):
    """Rows of a registered SQLite view (short read-only connection)."""
    conn = sqlite3.connect(Path(db_path).resolve().as_uri() + "?mode=ro", uri=True, timeout=5)
    try:
        conn.row_factory = sqlite3.Row
        return [dict(r) for r in conn.execute('SELECT * FROM "' + view.replace('"', '""') + '"')]
    finally:
        conn.close()


class KeyCheck:
    """Compares the presented key with the daemon key file (re-read when the file changes)."""

    def __init__(self, path):
        self.path = path
        self.mark = None
        self.key = ""
        self.lock = threading.Lock()

    def current(self):
        mark = file_mark(self.path)
        with self.lock:
            if mark != self.mark:
                try:
                    with open(self.path, "r", encoding="ascii", errors="replace") as fh:
                        self.key = fh.read().strip()
                except OSError:
                    self.key = ""
                self.mark = mark
            return self.key

    def valid(self, presented):
        key = self.current()
        return bool(key) and bool(presented) and hmac.compare_digest(presented.encode("utf-8"), key.encode("utf-8"))


def make_handler(service):
    class Handler(BaseHTTPRequestHandler):
        server_version = "LcmDataService/" + VERSION

        def log_message(self, fmt, *args):  # noqa: D401 - silence per-request logging
            return

        def _send(self, status, body, headers=None):
            data = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in (headers or {}).items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        def _authorized(self):
            if any(self.headers.get(h) for h in ("Origin", "Sec-Fetch-Site", "Sec-Fetch-Mode")):
                self._send(403, {"error": "browser requests are refused; read through the DO daemon /data route"})
                return False
            if not service.keys.valid(self.headers.get(KEY_HEADER, "")):
                self._send(401, {"error": "missing or invalid daemon key"})
                return False
            return True

        def do_GET(self):
            if not self._authorized():
                return
            url = urllib.parse.urlsplit(self.path)
            query = urllib.parse.parse_qs(url.query)
            parts = [p for p in url.path.split("/") if p]
            try:
                if parts == ["health"]:
                    self._send(200, {"status": "ONLINE", "version": VERSION, "pid": os.getpid(),
                                     "uptimeSec": int(time.monotonic() - service.started),
                                     "views": sorted(VIEWS)})
                elif parts == ["views"]:
                    self._send(200, {name: {"kind": v[0], "source": v[1], "description": v[2]}
                                     for name, v in sorted(VIEWS.items())})
                elif parts == ["revision"] or parts == ["payload"]:
                    names = [n for n in (query.get("views", [""])[0]).split(",") if n]
                    bad = [n for n in names if n not in PAYLOAD_VIEWS]
                    if not names or bad:
                        self._send(404, {"error": "unknown or non-payload view(s): " + ",".join(bad or ["(none)"])})
                        return
                    self._payload(parts[0], names)
                elif len(parts) == 2 and parts[0] == "view":
                    self._view(parts[1], query)
                else:
                    self._send(404, {"error": "unknown path"})
            except Exception as exc:  # report, never crash the resident service
                service.log.write("ERROR", "GET " + self.path + ": " + repr(exc))
                self._send(500, {"error": str(exc)})

        def _payload(self, what, names):
            store = service.store
            rev, as_of = store.combined_revision(names)
            source = ", ".join(dict.fromkeys(VIEWS[n][1] for n in names))  # one name per source
            info = {"revision": rev, "asOf": stamp_text(as_of), "source": source}
            if what == "revision":
                self._send(200, info)
                return
            pieces = []
            for name in names:
                blob, _, _ = store.view_bytes(name)
                pieces.append(json.dumps(name).encode("utf-8") + b":" + blob)
            body = b"{" + b",".join(pieces) + b"}"
            rev_after, _ = store.combined_revision(names)
            headers = {"X-LCM-Data-Revision": rev_after if rev_after == rev else "changed-" + rev_after,
                       "X-LCM-Data-AsOf": info["asOf"], "X-LCM-Data-Source": urllib.parse.quote(source)}
            self._send(200, body, headers)

        def _view(self, name, query):
            if name not in VIEWS:
                self._send(404, {"error": "unknown view: " + name})
                return
            store = service.store
            kind, source, _ = VIEWS[name]
            as_of_text = now_text()
            if name in PAYLOAD_VIEWS:
                blob, rev, as_of = store.view_bytes(name)
                body = (b'{"view":' + json.dumps(name).encode() + b',"source":' + json.dumps(source).encode()
                        + b',"asOf":' + json.dumps(stamp_text(as_of)).encode() + b',"revision":'
                        + json.dumps(rev).encode() + b',"data":' + blob + b"}")
                self._send(200, body)
                return
            if kind == "document":
                key = query.get("key", [""])[0]
                content = store.document(key)
                if content is None:
                    self._send(404, {"error": "document not in the index: " + key})
                    return
                data = {"key": key, "content": content}
            elif kind == "review_table":  # CRP-532
                try:
                    data = lcm_review_page.state(query.get("item", [""])[0])
                except lcm_review_page.Refused as error:
                    data = {"error": str(error)}
            elif kind == "control":  # CRP-266: typed, read-only
                data = lcm_status_control.request(name.split("_", 1)[1], {k: v[0] for k, v in query.items()})
            elif kind == "activity_log":
                data = store.activity_log()
            else:  # review_receipts
                names = query.get("names", [""])[0].split(",")
                data = store.review_receipts(query.get("tag", [""])[0], query.get("sha", [""])[0], names)
            self._send(200, {"view": name, "source": source, "asOf": as_of_text, "data": data})

        def _execute(self):
            try:
                length = int(self.headers.get("Content-Length", "0"))
                body = json.loads(self.rfile.read(length).decode("utf-8")) if 0 < length <= 65536 else None
                successor = int((body or {}).get("successor") or 0)
            except ValueError:
                body = None
            if not isinstance(body, dict):
                self._send(400, {"error": "the request body must be a JSON object (at most 64 KB)"})
                return
            if not service.executing.acquire(blocking=False):
                self._send(409, {"error": "another lifecycle action is running"})
                return
            try:
                text = {k: str(body.get(k) or "") for k in ("target", "action", "revision", "details", "changes", "value", "obligation", "override")}
                service.log.write("INFO", "execute {0} {1}".format(text["action"], text["target"]))
                if text["action"].startswith("review_"):  # CRP-532: the review table display
                    try:
                        data = lcm_review_page.act(text["target"], text["action"][7:], text["value"])
                    except lcm_review_page.Refused as error:
                        data = {"error": str(error)}
                    self._send(200, {"view": "control_execute", "data": data})
                    return
                try:
                    data = lcm_status_control.execute(text["target"], text["action"], text["revision"],
                                                      details=text["details"], successor=successor,
                                                      changes=text["changes"], value=text["value"],
                                                      obligation=text["obligation"], override=text["override"])
                except lcm_status_control.ControlError as error:
                    data = {"errors": [{"code": error.code, "identity": text["target"], "message": str(error)}]}
                self._send(200, {"view": "control_execute", "data": data})
            except Exception as exc:  # report, never crash the resident service
                service.log.write("ERROR", "execute: " + repr(exc))
                self._send(500, {"error": str(exc)})
            finally:
                service.executing.release()

        def do_POST(self):
            if not self._authorized():
                return
            if urllib.parse.urlsplit(self.path).path == "/control/execute":
                self._execute()
                return
            if urllib.parse.urlsplit(self.path).path.strip("/") == "stop":
                self._send(200, {"status": "STOPPING"})
                service.stop("stop requested by the daemon")
                return
            self._send(404, {"error": "unknown path"})

    return Handler


class Service:
    def __init__(self, port, daemon_port, key_path, log_path, store=None):
        self.port = port
        self.daemon_port = daemon_port
        self.keys = KeyCheck(key_path)
        self.log = ServiceLog(log_path)
        self.store = store or DataStore()
        self.started = time.monotonic()
        self.server = None
        self.reason = ""
        self.code_marks = {p: file_mark(p) for p in WATCHED_CODE}
        self.stopping = threading.Event()
        self.executing = threading.Lock()

    def stop(self, reason):
        if self.stopping.is_set():
            return
        self.reason = reason
        self.stopping.set()
        threading.Thread(target=self.server.shutdown, daemon=True).start()

    def watch(self):
        """Ends the service when the daemon is gone or the code changed."""
        failures = 0
        while not self.stopping.wait(WATCH_INTERVAL):
            changed = [p for p, m in self.code_marks.items() if file_mark(p) != m]
            if changed:
                self.stop("code changed: " + ", ".join(os.path.basename(p) for p in changed))
                return
            try:
                with urllib.request.urlopen("http://127.0.0.1:{0}/ping".format(self.daemon_port), timeout=5) as resp:
                    failures = 0 if resp.status == 200 else failures + 1
            except OSError:
                failures += 1
            if failures >= WATCH_FAILURES:
                self.stop("DO daemon on port {0} does not answer".format(self.daemon_port))
                return

    def serve(self, watch=True):
        self.server = ThreadingHTTPServer(("127.0.0.1", self.port), make_handler(self))
        self.server.daemon_threads = True
        self.log.write("INFO", "lcm_data_service {0} listening on 127.0.0.1:{1} (pid {2})".format(
            VERSION, self.port, os.getpid()))
        if watch:
            threading.Thread(target=self.watch, daemon=True).start()
        try:
            self.server.serve_forever()
        finally:
            self.server.server_close()
            self.log.write("SUMMARY", "lcm_data_service {0} stopped: {1}".format(VERSION, self.reason or "server ended"))


def print_help():
    print("lcm_data_service.py - resident read-only data service of the standard displays (CRP-382)")
    print("Usage:")
    print("  lcm_data_service.py serve [--port 9877] [--daemon-port 9876]   (started by the DO daemon)")
    print("  lcm_data_service.py view <name>                                (prints one payload view as JSON)")
    print("  lcm_data_service.py views                                      (lists the registered views)")
    print("  lcm_data_service.py query <view> [term ...] [--fields a,b] [--limit n]")
    print("                     JSON lines: one per matching row with the matched fields; tokens term, !term,")
    print("                     field:value, field:!value (all must hold); read-only, for agents and research")
    print("Views: " + ", ".join(sorted(VIEWS)))
    print("The service answers only requests carrying the DO daemon key (X-LCM-Key); pages read through the")
    print("daemon route /data/<view>. It exits when the daemon stops answering or its code changes.")


def main(argv):
    if not argv or argv[0] in ("-h", "--help", "-?", "help"):
        print_help()
        return 0
    parser = argparse.ArgumentParser(prog="lcm_data_service.py", add_help=False)
    parser.add_argument("action", choices=("serve", "view", "views", "query"))
    parser.add_argument("name", nargs="?")
    parser.add_argument("terms", nargs="*")
    parser.add_argument("--fields", default="")
    parser.add_argument("--limit", type=int, default=0)
    parser.add_argument("--port", type=int, default=DEFAULT_PORT)
    parser.add_argument("--daemon-port", type=int, default=DEFAULT_DAEMON_PORT)
    args = parser.parse_args(argv)
    if args.action == "views":
        for name, (kind, source, desc) in sorted(VIEWS.items()):
            print("{0:<22} {1:<16} {2:<36} {3}".format(name, kind, source, desc))
        return 0
    if args.action == "query":
        if args.name not in PAYLOAD_VIEWS:
            print("[ERROR] not a payload view: {0} (payload views: {1})".format(args.name, ", ".join(PAYLOAD_VIEWS)),
                  file=sys.stderr)
            return 1
        fields = [f.strip() for f in args.fields.split(",") if f.strip()]
        blob, rev, as_of = DataStore().view_bytes(args.name)
        shown = total = 0
        for row in view_rows(args.name, json.loads(blob)):
            total += 1
            matched = match_row(row, args.terms)
            if matched is None:
                continue
            shown += 1
            out = {f: row.get(f) for f in fields} if fields else row
            sys.stdout.write(json.dumps({"view": args.name, "row": out, "matched": matched}, ensure_ascii=False) + "\n")
            if args.limit and shown >= args.limit:
                break
        print("[SUMMARY] lcm_data_service.py query view={0} rows={1} matched={2} asOf={3} source={4}".format(
            args.name, total, shown, stamp_text(as_of), VIEWS[args.name][1]), file=sys.stderr)
        return 0
    if args.action == "view":
        if args.name not in PAYLOAD_VIEWS:
            print("[ERROR] not a payload view: {0} (payload views: {1})".format(args.name, ", ".join(PAYLOAD_VIEWS)),
                  file=sys.stderr)
            return 1
        blob, rev, as_of = DataStore().view_bytes(args.name)
        sys.stdout.write(blob.decode("utf-8") + "\n")
        print("[SUMMARY] lcm_data_service.py view={0} revision={1} asOf={2} bytes={3}".format(
            args.name, rev, stamp_text(as_of), len(blob)), file=sys.stderr)
        return 0
    log_path = os.path.join(LOG_DIR, "lcm_data_service-" + datetime.now().strftime("%Y%m%d_%H%M%S") + ".log")
    service = Service(args.port, args.daemon_port, default_key_path(), log_path)
    try:
        service.serve()
    except OSError as exc:
        print("[ERROR] cannot listen on 127.0.0.1:{0}: {1}".format(args.port, exc), file=sys.stderr)
        service.log.write("ERROR", "cannot listen on 127.0.0.1:{0}: {1}".format(args.port, exc))
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
