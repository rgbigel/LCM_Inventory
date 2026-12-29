# Walkthrough: CRP-382 - Live Data For Standard Displays From SQLite Views

Module: docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Walkthrough CRP-382.md  
Purpose: Path taken and test evidence of CRP-382 (segments S1-S3, operator GO 2026-12-19 00:00:00).  
Path: LCM_Inventory/docs/Proposals/382_CRP-Live-Data-For-Standard-Displays-From-SQLite-Views/Walkthrough CRP-382.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress (S1-S3)  
Date: 2026-12-21 14:20:36

---

## 1. Path Taken (S1-S3, 2026-12-19 00:00:00)

- Sizing before the design: the ledger export in-process (`lcm_proposal_store.export_document`) takes about 150 ms
  for 391 rows (about 1 MB JSON); the document scan (1,254 keys, 635 folders) about 50 ms; `cm_activity.log` 278 KB;
  `proposals.db` and `tools.db` run in rollback-journal mode, `tools.db` has 4 views, `proposals.db` none.
- Found in the store engine (decision made without the operator, reported): `lcm_db_store.restore` and the atomic
  writers replace database files with `os.replace`; on Windows that fails while another process holds the file open,
  so the service opens a short read-only connection per query instead of a resident one, and detects changes by file
  time and size. WAL is not switched on: a WAL side file left next to a replaced database can be applied to the new
  one. Operator decision 2026-12-19: WAL stays off.
- Two read-path flaws found while answering the WAL question, fixed on operator instruction (2026-12-19 00:00:00): (1) the
  store writes the ledger text files (`docs/Proposals/_blobs`) after its commit, and the ledger revision covered only
  the database file, so an export taken in between kept old prose until the next ledger write: the revision now
  includes newest time and entry count of `_blobs`; (2) `export_document` ran its queries without one enclosing read
  transaction, so a write in between could mix old and new rows: it now begins a read transaction.
- Design choice that keeps the page code: the existing revision adapter (`lcm-display-freshness.js`, polling every
  2.5 s) already applies new data in place through each page's `LcmDisplayApply`. For a live display the daemon now
  answers its status with the data revision and its `/displays/data/<id>` with the service payload; the page code of
  Dates is unchanged, the Control Hub only lost its baked documents, logs and receipts (fetched when shown).
- Supervision without a process handle: the daemon's non-elevated start (`startUnelevated`) returns no handle, so the
  daemon checks `/health` every 15 s and starts the service when it does not answer; the service ends itself when the
  daemon is gone or its code changed (no orphan, no stale code).
- Format change versus data change: the registry export gets `template_path` (derived from the template column, the
  daemon cannot read SQLite); a live display renders only when its artifact is older than renderer or template.
- `ControlHubSafety.Tests.ps1`: besides the named stale check (`if (prio === 0)`), the same test file held three
  expectations retired by CRP-410 or by this CRP (baked document payload, hard-coded `/hub` route, hard-coded artifact
  path); rebuilt from the display requirements.
- Interpreter for the service: from the generated launcher `DoT/lcmdataservice.cmd` (tool catalog run,
  `Update-ToolCatalog.ps1`), as the daemon cannot read the runtimes table.

## 2. Changes

| File | Change |
|:---|:---|
| `tools/lcm_data_service.py` (new) | resident read-only data service (S1) |
| `tests/test_lcm_data_service.py` (new) | 8 unit tests |
| `src/do/dataservice.go` (new), `src/do/dataservice_test.go` (new) | supervision, `/data/<view>`, live display revision and payload; tests |
| `src/do/daemon.go`, `src/do/registry.go` (10.2.15) | start / stop of the service, `/data/` route, live display branch, `formatStale` |
| `DoT/do.exe` | rebuilt (daemon 10.2.15) |
| `DoT/lcmdataservice.cmd` (new, generated) | launcher of the service |
| `tools/lcm_proposal_store.py` (10.8.5) | `export_document` in one read transaction |
| `tools/lcm_display_registry.py` (10.8.1) | column `data_views`, export `data_views` / `template_path`, check |
| `data/tools/standard_displays.json` (generated) | export with the new fields |
| `tools/Show-LcmControl.ps1` (10.8.7) | data-free template render |
| `assets/CM_CONTROL_HUB.html` (10.8.14) | document keys from the payload, documents / activity log / receipts on demand |
| `assets/lcm-display-freshness.js` (10.8.0) | badge shows time and source of the data |
| `tools/Invoke-LCM_GoodMorning.ps1` (10.8.9) | `[DATA SERVICE]` health |
| `tests/ControlHubSafety.Tests.ps1` (10.8.2) | stale checks rebuilt |
| `docs/Implementation.md` (10.8.14), `docs/DataDesign-Tools.md` (10.8.10), `docs/Architecture.md` (10.8.6) | section 3.13, column `data_views`, status paragraph with diagram |

## 3. Test Evidence

| Check | Result |
|:---|:---|
| Read-path fixes (scratch test on a database copy) | a writer during a slowed export is refused (`database is locked`, 0.2 s timeout), after the export it commits; export 391 rows; `lcm_proposal_store.py --action export` exit 0 (1.2 MB) |
| Live after the fix | service ended on the code change (`lcm_data_service.py`, `lcm_proposal_store.py`) and was restarted 10 s later; ledger revision carries the text-file part; `/displays/status/dates` 44 ms |
| `test_lcm_data_service.py` | 9/9 OK (ledger revision follows the text files; key required, browser refused also with key, registered views only, document key must be indexed, payload shape and revision, revision follows the file, receipts filter, key file change picked up) |
| `test_lcm_display_registry.py` | 9/9 OK |
| `test_tool_intent_record_call.py` | 6/6 OK |
| `py_compile`, flake8 gate set (`E9,F63,F7,F82,F401,F541,F841`) | clean |
| `gofmt -l`, `go vet ./...`, `go test ./...` | clean, exit 0, ok (incl. `TestIsLiveDisplay`, `TestFormatStale`, `TestHandleDataRefusesBadNames`) |
| `node --check` freshness; inline scripts of hub and dates (`vm.Script`) | OK |
| Pester `ControlHubSafety`, `LcmDisplayFreshness`, `ControlHubLaunchFilters` | 28/28 |
| Pester `LcmStandardDisplay` | 2 failures, not from this CRP: the module reads the page title since CRP-410 (`$page.Content`), the test's mocked web response has none |
| `Test-GeneralReadiness.ps1` LCM_Inventory | all 7 gates passed |
| `Test-LcmGitRootPaths.py --repo LCM_Inventory` | 1 finding outside this CRP: `docs/INVENTORY_DASHBOARD.md:13` (generated audit artifact, unchanged) |
| Registry migration | `tools.db` column added through the guarded schema setup, backup `scratch/db-backups/tools-20261219_172304_387868.sql`; `lcm_display_registry.py`: 13 displays, 0 findings |

### Measured (daemon 10.2.15, 2026-12-19)

| Display | Refresh before | Refresh now | Page before | Page now | Data |
|:---|---:|---:|---:|---:|---:|
| hub | 5071 ms | 3 ms (no render; 1271 ms once after the template change) | 5.29 MB | 220 KB | 1015 KB in 21 ms |
| dates | 4619 ms | 3 ms (933 ms once) | 5.08 MB | 13 KB | 903 KB in 18 ms |

- `GET /data/proposals`: first call 201 ms (export), then 23-24 ms (cache); `GET /data/nosuch`: 404.
- Headless Edge (own profile): hub ledger rows after 515 ms, 411 table rows, 1,335 document keys, badge
  "Current - 2026-12-19 17:13:58 · data: proposals.db, workspace documents"; activity log (276,925 characters), the
  LCM_Inventory README and the BUG-417 receipts open on demand; a changed `proposals.db` time reached the open page
  after 875 ms; dates 391 rows after 300 ms; no script errors.
- Lifecycle: service killed -> next request answered by a new service after 265 ms; code change (file time of
  `lcm_data_service.py`) -> service ended after 21 s ("code changed"), supervisor restarted it 17 s later; daemon
  `/stop` -> service ended ("stop requested by the daemon"); daemon restarted through its logon task -> service back.
  The exit on a vanished daemon (3 failed `/ping`, 20 s apart) is implemented and not exercised live.

## 4. Operator Live Test (S3)

- 2026-12-19 00:00:00 operator: "382 ok". Finding: the hub's Strategies button showed the browser's JSON viewer (JSON / Raw
  Data / Headers) without exit, Back or other buttons. Cause: the button pointed to `ShowStrategies.html`, no daemon
  route; the daemon answers an unknown path with its status JSON. Fixed: button -> `/strategies` (template 10.8.14,
  same cycle). Check of every rendered display page for `.html` targets that are no route: only this one.
- Receipt question (BUG-325 pushed, no receipt shown): its receipt `data/reviews/review_LCM_Inventory_20261114_135041.json`
  exists (commit 706223d) but names no item, and the ledger holds no `commit_sha` for BUG-325 (194 of 340 pushed
  items have none); completions since then name the item in the receipt message, which the hub finds. No change.
- Rule title finding RULE-DSP-002: open item for S5 (Specification).

## 5. Segment 4 (operator GO 2026-12-19 00:00:00)

### Path Taken

- Sorted by data source: tools, tool_intents, atoms, home and strategies read tools.db / proposals.db and became live;
  rules (rule files), inventory (`inventory.json`), readiness, failure-analysis, supervision and ha_inventory read files
  and keep their renderer (plan: no new tables in this CRP).
- The service reuses the renderers' own data code (`export_catalog`, `export_intents`, `export_strategies`,
  `load_atoms`, `build_rows` / `load_snapshots`); only the Tool Explorer's order, index and metrics were PowerShell and
  are ported (`tool_catalog_view`). Proof: every view equals the data the current renderers baked into their pages
  (scratch comparison after a fresh render: tools order, index, values, metric cards, options and the four filter
  lists; intents, atoms, home, strategies all `[SAME]`). The Tool dropdown sorts `OrdinalIgnoreCase` (upper-case
  ordinal, `_` after letters), the other lists culture order; the first port used lower case for both (fixed).
- The Tool Explorer HTML is built in `LcmToolCatalog.psm1`, not in a template file: the registry export got
  `format_paths` (code dict `FORMAT_SOURCES`), counted by `formatStale` (daemon 10.2.16). Its renderer still bakes
  cards and options from the catalog (and writes `config/tool_explorer_options.json`), only the rows are left out; the
  page replaces cards and options from the live data.
- Found: ShowToolIntents and ShowStrategies opened their page from the file (`Start-Process`, the BUG-417 pattern);
  a live page needs the served page, so both open through `Open-LcmStandardDisplay` now (inside this segment).
- Strategies badge named its source twice (both views read proposals.db): source names deduplicated.

### Test Evidence

| Check | Result |
|:---|:---|
| `test_lcm_data_service.py` | 12/12 OK (new: payload of the five views, source named once, Tool Explorer order / index / metrics / lists on a test catalog) |
| `test_lcm_atoms.py`, `test_lcm_display_registry.py`, `test_tool_intent_record_call.py` | 13/13, 9/9, 6/6 |
| Pester `LcmDisplayFreshness`, `LcmDisplayVersion`, `ToolExplorerVersion`, `ToolIntentMetrics`, `ControlHubSafety`, `ControlHubLaunchFilters` | 42/42 |
| `go vet`, `gofmt -l`, `go test` (format sources in `TestFormatStale`) | clean, ok |
| Parser (4 PowerShell files), `py_compile` / flake8 gate set (4 Python files), `node --check` (2 JS), inline scripts of the 5 rendered pages and the strategies template | 0 errors |
| `lcm_display_registry.py` | 13 displays, 0 findings |
| `Test-GeneralReadiness.ps1` LCM_Inventory | all 7 gates passed |

| Display | Refresh before | Render once (format change) | Refresh now | Data first / cached | Page before | Page now |
|:---|---:|---:|---:|---:|---:|---:|
| tools | 1785 ms | 1601 ms | 4 ms | 37 / 12 ms (324 KB) | 0.40 MB | 79 KB |
| tool_intents | 1281 ms | 1079 ms | 3 ms | 23 / 11 ms (413 KB) | 1.19 MB | 35 KB |
| atoms | 953 ms | 855 ms | 3 ms | 35 / 6 ms (138 KB) | 0.16 MB | 7 KB |
| home | 1392 ms | 901 ms | 7 ms | 81 / 4 ms (4 KB) | 13 KB | 10 KB |
| strategies | not measured | 661 ms | 18 ms | 209 / 73 ms (908 KB) | 0.86 MB | 13 KB |

- Headless Edge (own profile), each page after 2.5 s, no script errors: tools 342 of 345 rows (default filter), cards
  User 57 / Admin 86, 337 tool options; tool_intents 713 / 713; atoms 345 / 345, 7 repository options; home 12
  displays in 3 groups, 4 reports; strategies 4 cards, 10 chips, 19 unassigned; badges with time and source.
- A changed `tools.db` time reached the open Atoms page after 114 ms.

### Operator Live Test (S4)

- Operator 2026-12-19: "accept 382 segments 1-4, then publish" (acceptance without a separate S4 live test report).
  CRP-382 completes with S1-S4; S5, S6 and the open items moved to CRP-419.

## Revision 1 (2026-12-21 00:00:00): Documentation Correction

### Path Taken

- Reinstated with changes by the operator (`Invoke-ProposalAction.ps1 -Action reinstate -TargetExpression 382 -Changes`);
  the first call failed at parameter binding (`-Changes` takes the change text), nothing ran.
- Facts checked before writing: logon task action (`Register-LcmDesktopDaemon.ps1`: `do.exe daemon -port 9876`, PowerShell
  daemon only when `do.exe` is missing; `-Status` / `-Stop` still call `LcmDesktopDaemon.ps1`); Go routes (no
  `/hub-events`; `/hub-refresh` only acknowledges); `dataservice.go` (`LCM_DATA_SERVICE_PORT`, `serve --port
  --daemon-port`, non-elevated start); `lcm_data_service.py` (403 for `Origin` / `Sec-Fetch-*`); registry `data_views`
  (9 live displays incl. `live_review`, `supervision`); `ProposalManager.psm1` exports; hub actions
  (`Invoke-ProposalAction.ps1` through the daemon); `-h` of `Invoke-LCM_Push.ps1`, `Invoke-LCM_Audit.ps1`,
  `Show-LCM_Readiness.ps1`, `Submit-ReviewResult.ps1`; `Set-LcmMachineRegistry.ps1` namespace check; no
  `.agents/hooks.json`.
- Documentation gap audit (operator request 2026-12-21 00:00:00): 161 completed / pushed items from 200; 21 with commits changing
  code without a main document; operator decisions Q2 A (confirmed gaps carried here), Q3 yes (mechanical rows marked).
- Edits as one scripted pass with marker-bounded block replacements; dry run first (all anchors matched), then written.

### Test Evidence

| Check | Result |
|:---|:---|
| Five changed documents: UTF-8 without BOM, LF only, trailing LF, even number of code fences | pass |
| Remaining mentions of `proposals.json`, `WorkspaceCM`, `LcmSecurityGateway`, `DaemonActionController`, `hub-events` | historical or role statements only (Implementation sections 2, 3.6, 3.13, 4) |
| `tool_catalog.json`, `CM_CONTROL_HUB_READONLY`, `Invoke-WorkspacePush`, `Show-WorkspaceReadiness` in the three LCM_Inventory documents | 0 |
| `lcm_doc_check.py gate --repo LCM_Inventory --repo RollingCalendar --items CRP-382`; `lcm_open_items.py check CRP-382` | exit 0; every open item passed on |
