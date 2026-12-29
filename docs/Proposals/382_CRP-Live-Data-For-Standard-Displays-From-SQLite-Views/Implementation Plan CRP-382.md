# Implementation Plan: CRP-382 - Live Data For Standard Displays From SQLite Views

Module: docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Implementation Plan CRP-382.md  
Purpose: Segments and concrete changes per file for T1..T4 of CRP-382 (decision C: resident Python data service).  
Path: LCM_Inventory/docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Implementation Plan CRP-382.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress (S1-S4 implemented)  
Date: 2026-12-21 14:20:36

---

## Measured Start (2026-12-19, `POST /displays/refresh/<id>` on the running daemon 10.2.14)

| Display | Refresh | Page |
|:---|---:|---:|
| hub (Control Hub) | 5071 ms | 5.29 MB |
| dates (Proposal & CRP Dates) | 4619 ms | 5.08 MB |
| ha_inventory | 2012 ms | 2.39 MB |
| tools (Tool Explorer) | 1785 ms | 0.40 MB |
| home | 1392 ms | 0.01 MB |
| tool_intents | 1281 ms | 1.19 MB |
| inventory | 1180 ms | 0.74 MB |
| atoms | 953 ms | 0.16 MB |
| rules | 947 ms | 0.41 MB |
| supervision | 652 ms | 0.06 MB |

Exit criterion of the Specification: opening and refreshing well under 1 s, no re-render on data change.

## Segments (each ends in a stable, testable state; RULE-LCM-018)

### S1 Data service (T2 base, decision C)

- New `LCM_Inventory/tools/lcm_data_service.py`: resident, non-elevated, listens on `127.0.0.1` only (own port, next
  to the daemon's 9876); answers read-only queries against registered views of `proposals.db` and `tools.db`
  (connections `mode=ro`, `busy_timeout`); JSON out. Only registered views are served (no free SQL from the network).
- Caller authentication: the daemon's client key (D-36 pattern, `readClientKey`); a web page cannot reach the service
  directly.
- Lifecycle: the daemon starts it (non-elevated), restarts it after a crash, stops it on `/stop`; GoodMorning reports
  its health next to the DO front-end.
- WAL (`PRAGMA journal_mode = WAL`) for proposals.db / tools.db in the store engines, with `wal_checkpoint(TRUNCATE)`
  before a backup (GoodNight), so an image never holds the latest writes only in the side file (open item of the
  Specification).

### S2 Daemon data route (T2)

- `GET /data/<view>[?filters]` in the daemon (same origin as the pages): forwards to the data service, returns JSON with
  `source` (database, view) and `asOf` (query time) for T4; unknown view -> 404.
- Display registry (`standard_displays`) gains the views each display reads (column, no JSON).

### S3 Proposal displays first (largest gain: hub, dates)

- Control Hub and Proposal & CRP Dates become static templates: rendered only when the template changes; the page loads
  its rows from `/data/...` at load and on Refresh; after an action it reloads only after the ledger write (T4
  read-after-write, already true for hub actions since BUG-380 B13), else it marks its data stale.
- Header shows time and source of the data (T4).
- `tests/ControlHubSafety.Tests.ps1`: rebuild the stale checks from the display requirements (open item of the
  Specification).

### S4 Remaining displays

- tools, tool_intents, atoms, rules, inventory, home, ha_inventory, supervision in the same way, smallest change per
  display; displays whose data is not in a database yet (inventory.json, HaSSD06 registry extracts, supervision
  catalog) keep their renderer for now and are named as such (no new tables in this CRP).

### S5 Rule (T4)

- Display state invariant as rule text (ADMINMODE, RULE-AUTH-002 sync: AGENTS.md, cross-reference, Claude adapter).

### S6 Carried items

- Read-only `query` action of the data service (JSON lines, for agents).
- Guided live review page (from CRP-386) once S1/S2 exist.
- Intent call statistics for both DO paths: DONE with CRP-410 (daemon queue -> `Update-LcmToolIntentCall` ->
  `record_call`; first-token matching fixed 2026-12-19 00:00:00).

## Segment Status (2026-12-19 00:00:00, operator GO on S1-S3)

- S1 implemented: `tools/lcm_data_service.py` (port 9877, launcher `DoT/lcmdataservice.cmd`), daemon supervision
  (`src/do/dataservice.go`), GoodMorning `[DATA SERVICE]`. Deviation from the plan: WAL stays off (operator
  2026-12-19 00:00:00): the store engine replaces database files atomically, and a WAL side file left next to a replaced
  database can be applied to the new one. Read-path fixes (operator 2026-12-19 00:00:00): ledger revision includes the text
  files (`_blobs`), `export_document` in one read transaction (`lcm_proposal_store.py` 10.8.5). Each query uses its own short read-only
  connection instead of a resident open one (an open handle blocks the atomic replace on Windows).
- S2 implemented: `GET /data/<view>`; registry column `data_views` (hub, dates) and export field `template_path`.
- S3 implemented: Control Hub and Dates as data-free templates, data through `/displays/data/<id>` (data revision),
  documents / activity log / receipts on demand; `ControlHubSafety.Tests.ps1` stale checks rebuilt.
- S1-S3 accepted by the operator 2026-12-19 00:00:00 and published as work in progress with BUG-418.
- S4 implemented (operator GO 2026-12-19 00:00:00): live tools (`tool_catalog`), tool_intents (`intents`), atoms, home,
  strategies (`strategies,proposals`); registry `format_paths` (Tool Explorer module); daemon 10.2.16. Kept renderer
  (data in files, no new tables in this CRP): rules, inventory, readiness, failure-analysis, supervision, ha_inventory.
  ShowToolIntents and ShowStrategies open through the daemon (before from the file).
- S1-S4 accepted by the operator 2026-12-19 00:00:00 ("accept 382 segments 1-4, then publish"); CRP-382 completes with
  S1-S4. S5 and S6 carried into CRP-419 (operator choice 2026-12-19: complete now, follow-up CRP).

## Order and Pauses

- S1 + S2 + S3 form the first stable state (hub and dates live); then S4, S5, S6.
- Each segment: mechanical tests and measured refresh times in the Walkthrough; operator live test of the displays
  changed in it.

## Revision 1 (2026-12-21 00:00:00): Documentation Correction

| File | Change | Target clause |
|:---|:---|:---|
| `docs/Architecture.md` 10.8.8 | Section 1.1 rewritten in place: listener table (:9876 / :9877), decision C, availability (logon task runs `do.exe`, PowerShell daemon only as fallback), live data and `/hub-refresh`, diagram of all live displays; section 1 item 3 and overview diagram on `proposals.db` / `tools.db` and the existing tools; section 2 on the flat lifecycle (CRP-261) | two listeners, no retired component, CRP-261 / CRP-320 |
| `docs/Implementation.md` 10.8.22 | Section 1 tree (`proposals.db`, `tools.db`, `DoT/`, `src/do/`); section 2 on `ProposalManager.psm1`; section 3 rows `Invoke-LCM_Push.ps1`, `Invoke-LCM_Audit.ps1`, `Show-LCM_Readiness.ps1`, `Submit-ReviewResult.ps1`, new `lcm_data_service.py`; section 3.1 hub actions; section 3.6 PowerShell daemon role, `dataservice.go`, `registry.go`; section 3.13 port override, `live_review` / `supervision`, `/hub-refresh` | port override, BUG-351, CRP-410, CRP-419, operator scope |
| `docs/Requirements.md` 10.8.15 | REQ-WINV-018 Live Display Data Service | trust boundary |
| `docs/Implementation of Security in LCM.md` 10.8.3 | Sections 1, 2, 2.1, 2.2, 3.1, 4, 5, 7.3, 7.4 on the Go daemon; new section 2.3 data service boundary | trust boundary, no retired component |
| `RollingCalendar/docs/Implementation.md` 1.1.2 | `-Culture` / `-Locale` parameter row (review obligation `CRP-382::RollingCalendar`) | CRP-211 |
| `data/analysis/doc-gap-audit-20261221.md` | Audit list with operator decisions (analysis evidence) | carried gaps |
