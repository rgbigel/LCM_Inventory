# Specification: CRP-382

Module: docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Specification CRP-382.md  
Purpose: Live Data For Standard Displays From SQLite Views  
Path: LCM_Inventory/docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Specification CRP-382.md  
Authors: Rolf, Claude  
Version: 10.7.4  
Status: Pushed  
Date: 2026-12-21 14:20:36

```yaml
CRP-ID: CRP-382
Title: Live Data For Standard Displays From SQLite Views
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-12-09 21:01:41
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator (live test 2026-11-20 00:00:00): "the display rendering on data change should not even require rendering at all, just a
refresh"; the expected capability is a fast "show view" from SQLite. Found through BUG-380 B11 (ShowTools times out
because every open re-renders the display for about 7 s).

Verified state (2026-11-20 00:00:00): the display renderers read the JSON stores (`Show-LcmControl.ps1` proposals.json,
`Show-ToolIntents.ps1` tool_intents.json, `Show-LCM_InventoryApp.ps1` inventory.json plus document files) and bake the
data into one HTML artifact per display (several MB each); since CRP-335 the daemon re-renders on every refresh request,
synchronously. The SQLite views (e.g. `v_user_tools`, `v_tool_intents_summary`) are used by no display.

## 2. Gate 0 Contract (accepted by the operator 2026-11-20: "move to SQLite views")

### Target State

T1 Standard display pages are static templates, rendered only when the template (format) changes.

T2 Each page fetches its data at load and on refresh from a daemon data route that answers from SQLite views
(proposals.db, tools.db); a refresh reloads data only.

T3 No display reads a JSON store (CRP-358).

T4 Display state invariant (operator 2026-11-20 00:00:00, Q-B13 A; rule change via this CRP: ADMINMODE, RULE-AUTH-002):
a display never shows a lifecycle state that differs from the ledger; every display shows the time and source of
its data; after an action it refreshes only after the ledger write has completed (read-after-write), otherwise it
marks its data as stale. Until T4 is in force the ledger, not a display, is the authority for planning.

### Invariants and Exit Criteria

- Same content and functions as today's displays (operator live test per display).
- Exit: opening and refreshing a display takes well under a second in the normal case; no re-render on data change.

### Explicit Non-Goals

- Visual redesign (BUG-380 B2-B10, CRP-381).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Operator Decision (decided 2026-11-20: C)

How the Go daemon reads SQLite (it has no SQLite driver today). Operator 2026-11-20: "probably B or C, I need more
- A: a pure-Go SQLite driver in the daemon (fastest; first external dependency);
- B: the daemon calls a small Python query helper per request (Python has SQLite built in; about 0.1-0.2 s per call);
- C: a resident Python data service next to the daemon.

Decision (operator 2026-11-20 00:00:00): **C**, a resident Python data service. Basis: measured 2026-11-20 00:00:00 on tools.db (331 rows,
275 KB JSON): B about 75 ms per call (process start), the query itself about 4 ms. C brings its own lifecycle (start
and stop with the daemon, GoodMorning health check, restart after a crash), caller authentication for its listener
(D-36, not reachable from a web page) and non-elevated start; display pages and the daemon data route are the same
as with B.

## 4. Relation

CRP-358 (JSON stores retired; the displays are among their largest readers); CRP-335 (refresh semantics, superseded by
T2); BUG-380 B11 (symptom).

## Absorbed From BUG-380 (operator 2026-11-20 00:00:00, Q1 A: cohort with this CRP)

Original rows quoted unchanged; they are closed with this CRP (RULE-LCM-031). B13: its immediate defect (hub sync
actions ran asynchronously) was fixed in BUG-380 on 2026-11-20 00:00:00 (operator Q-B13 A); T2/T4 remove the cause class.

| # | Found | What the operator saw | Cause (verified) | Requirement |
|:---|:---|:---|:---|:---|
| B11 | `showtools` in the operator's terminal (live test 2026-11-20 00:00:00) | "Invoke-RestMethod: The request was canceled due to the configured HttpClient.Timeout of 5 seconds elapsing"; the Tool Explorer does not open | every open re-renders, unconditionally: `Open-LcmStandardDisplay` (`modules/LcmStandardDisplay.psm1`) always sends `POST /displays/refresh/<id>` and waits 5 s; the daemon (CRP-335) always runs `renderDisplay` and answers only after `Invoke-LcmDisplayRender.ps1` has finished (tools about 7 s, hub 2.7 s). The client's polling loop for state `Current` expects an immediate answer: client and daemon follow different designs. Root cause (operator 2026-11-20 00:00:00): data changes should need no rendering at all; addressed by CRP-382 (live data from SQLite views) | the ShowTools macro opens the Tool Explorer |
| B13 | Control Hub after "accept" of CRP-339 (operator 2026-11-20 13:35:00) | CRP-339 shown as "1 - Review / undecided" | the hub render of 13:35:55 (`data/artifacts/CM_CONTROL_HUB.html`) carries `state: suggested`, three seconds after the accept (13:35:52); ledger and Specification say `in_progress`: the render read data older than the transition | the hub shows the ledger state; cohort with CRP-382 (live data, no baked render) |

## Progress (2026-11-20 17:32:48)

- Running task (operator 2026-11-20 00:00:00): set to in_progress (DOIT).
- T3 for the tool displays done with CRP-358: ShowToolIntents, the Tool Explorer (`Get-LcmToolCatalogData`) and the display dependency lists read tools.db; no tool display reads a JSON store. Proposal displays follow with the `proposals.json` step of CRP-358.
- Open item: `tests/ControlHubSafety.Tests.ps1` ("orders row action groups ...") expects `if (prio === 0) return false;`, which the Control Hub template accepted today under BUG-380 no longer contains (stale test, no defect); rebuild the check from the display requirements when the Control Hub moves to live data (T1/T2). DONE 2026-12-19 00:00:00 (S3): the check is rebuilt from the display requirements (data-free artifact, on-demand documents, receipts and activity log, live registry entries); with it the two other stale expectations of the same file (hard-coded `/hub` route and artifact path, retired by CRP-410); `ControlHubSafety.Tests.ps1` 11/11.
- Data service (decision C, resident Python service next to the daemon) still to be built; it also carries CRP-387's long-running parts (operator: "permanently running task interface").

## Open Items From The SQLite Search/Locking Review (2026-11-20 17:39:43, operator choice A)

- WAL mode (`PRAGMA journal_mode = WAL`) plus explicit `busy_timeout` in the data service and the store engines, so the resident reader never blocks writers. Check first: WAL keeps `-wal` / `-shm` side files; a Macrium image taken without a checkpoint may hold the latest writes only in the side file - checkpoint (`PRAGMA wal_checkpoint(TRUNCATE)`) before backup, e.g. in GoodNight. Status 2026-12-19 00:00:00 (S1): `busy_timeout` set (5 s, every data service connection); WAL not switched on. DROPPED (operator 2026-12-19: WAL stays off). Reason: the store engine replaces database files atomically (`lcm_db_store.restore`, `os.replace`), and a WAL side file left next to a replaced database can be applied to the new one; the data service holds no open connection, so readers block writers only for the length of one query (ledger export about 150 ms, only after a change). With WAL off two read-path fixes (operator 2026-12-19 00:00:00): the ledger revision covers the text files written after the commit, and the export runs in one read transaction.
- A read-only `query` action of the data service that returns JSON lines, for agents and research (token search with field context). Carried into CRP-419.
- Not adopted (no need at about 1,000 rows; avoid unnecessary complexity): FTS5 index with triggers, jsonb storage, a separate SQLite MCP server. The committed `.sql` projections with full row documents keep ripgrep / Everything search. DROPPED (operator choice A 2026-11-20: not adopted).

- Correction (status 2026-11-20 20:48:28, operator decision in CRP-358): the `.sql` files are publish projections only and are not a text-search mechanism; textual lookup goes through `.md` / small `.json` files linked two-way from the tables. The sentence "The committed `.sql` projections with full row documents keep ripgrep / Everything search" above no longer applies. DONE (decision record of CRP-358, nothing to build).

## Open Item From The Live Test (operator 2026-12-19 00:00:00)

- Rule title RULE-DSP-002 "Antigravity-IDE Light Mode Default & Dynamic Theme Persistence" is misleading (not related
  to the IDE; operator 2026-12-19 00:00:00); the same wording in `DisplayStandardsPolicy.md` lines 34, 35 and 48
  ("Antigravity-IDE-like Light Mode"). Correct with S5 (rule text, ADMINMODE, RULE-AUTH-002 sync), e.g. "Light
  Mode Default & Theme Persistence" and "canonical light palette". Carried into CRP-419.

## Absorbed From CRP-386 (operator 2026-12-01 00:00:00)

- Open item: a display page for the guided live review (CRP-386 option B: the live test steps of an item shown and
  answered on a page served on port 9876, besides the chat-guided run of `tools/lcm_live_review.py`). It follows once
  this CRP's data service exists (T2: the page reads the `live_review_runs` / `live_review_steps` tables through a
  daemon data route). CRP-386 is pushed with option A only. Carried into CRP-419.

## Open Item Carried From CRP-358 (2026-12-09 21:01:41)

- The DO records the intent call statistics in the tools.db table for both paths (daemon and local), and
  `Update-LcmToolIntentCall` (`modules/LcmToolCatalog.psm1`) is aligned or retired; needs the SQLite access of the Go
  daemon (driver decision of this CRP) [source: CRP-358 Specification, from CRP-361 T4]. DONE with CRP-410 (live test
  2026-12-18/19): daemon queue and local path (`POST /intent_call`) -> `Update-LcmToolIntentCall` -> `record_call`.

## Revision 1 (operator 2026-12-21 00:00:00): Documentation Correction

Reinstated with changes (`reinstate -Changes`) after an external review found the port 9877 documentation insufficient
and contradictory: the main documents kept the retired PowerShell daemon, `proposals.json` and `tool_catalog.json` as
current, and the reason for the second port stayed in this bundle (decision C, section 3). The documentation gap audit
`LCM_Inventory/data/analysis/doc-gap-audit-20261221.md` added the confirmed gaps of other completed items.

### Target State

- The main documents describe the two loopback listeners in place: `:9876` elevated Go DO daemon, `:9877` non-elevated
  resident data service, with decision C in Architecture section 1.1, the port override (`LCM_DATA_SERVICE_PORT`,
  `--port`, `--daemon-port`) in Implementation section 3.13, the trust boundary in the security document (section 2.3)
  and in Requirements (REQ-WINV-018).
- No main document of LCM_Inventory presents the PowerShell daemon, `proposals.json`, `tool_catalog.json` or
  `WorkspaceCM.psm1` as current (Architecture sections 1, 1.1, 2; Implementation sections 1, 2, 3, 3.1, 3.6, 3.13;
  security document sections 1 to 7).
- Carried gaps: CRP-419 (`live_review` in `data_views`), CRP-410 (`registry.go` in section 3.6), CRP-261 (lifecycle in
  Architecture section 2), CRP-320 (`POST /hub-refresh`), BUG-351 (`Submit-ReviewResult.ps1` parameters), CRP-211
  (RollingCalendar `-Culture` / `-Locale`, repository RollingCalendar). Operator 2026-12-21: also Implementation
  sections 2 and 3.1 and Architecture section 2.

### Invariants and Exit Criteria

- Updated in place (RULE-DOC-008): stale text is replaced, not followed by a status note; superseded text stays
  reachable in Git (removals named in the commit message).
- Every changed statement is checked against the code, the ledger or a tool's `-h`.
- Documentation gate, UTF-8 without BOM, LF, balanced code fences.

### Explicit Non-Goals

- No code change. Implementation section 4 (data model schemas) is not checked.
