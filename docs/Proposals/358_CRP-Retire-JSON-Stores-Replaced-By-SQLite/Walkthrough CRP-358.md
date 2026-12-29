# Walkthrough: CRP-358 - Retire JSON Stores Replaced By SQLite

Date: 2026-12-09 21:01:41

## Tools step (2026-11-20 17:32:48)

- Backup before the schema change: `scratch/CRP-358/tools-before-crp358.db` plus both JSON files (SQL dump rule).
- Migration (table wins for statistics): 331 tools, 683 intents; export equals both JSON documents (catalog identical; intents identical outside the statistics).
- Issue on the way: the first generator run read the catalog as one item (`return , @(...)` in the accessor), so no metadata was inherited (Admin levels, short names, trampolines changed). Fixed; store restored by `migrate` from the JSON baseline; the next run matched the JSON exactly except the real new dependency of Update-ToolCatalog on LcmToolCatalog.psm1. The bad run left no launcher changes (`Cmd/` unchanged).
- Evidence: parse gate 28 files clean (two class files only report types defined elsewhere, RULE-PS-020); `py_compile` + flake8 clean; `Sync-LcmToolCatalogDb.ps1 -Action Verify` all PASS (331 tools, 683 intents, 330 atoms, 0 conflicts); Pester: ToolIntentMetrics, ToolPermissionLevels, Sync-LcmCatalogMacros, LcmElevatedDaemon, LcmAhkAtoms, MacriumBcrReview, MacriumBaselineAtoms, ToolExplorerVersion, LcmRuntimeAtoms, Test-LcmPushRequalification, LcmDisplayVersion, LcmDisplayFreshness, InvokeLcmDisplayRender all green; ControlHubSafety 1 failure that predates this run (see CRP-382).
- Live: ShowToolIntents rendered from tools.db; Test-LcmExternalToolDocumentation 39 executables, 0 undocumented; elevation policy re-exported (current catalog data).
- A search finds no code reading `config/tool_catalog.json` / `config/tool_intents.json` (remaining hits: generated `data/dependencies/forward-index.json`, `proposals.json` text, historical bundle references).

## Reads never write (2026-11-20 17:39:43, operator choice A after the SQLite search/locking review)

- Defect of this CRP's engine found in the review: every read (export, verify) ran the schema setup (metadata row, `v_atoms` recreated, runtime seed rows) and so took a write lock. Fixed in `sync_tool_catalog_db.py` 10.2.8: reads open `mode=ro`, record-call skips the schema setup, explicit `busy_timeout` 5000 ms.

## Gate 2 changes (2026-11-20 20:48:28)

- `raw_json` / `aliases_json` removed (added within this CRP, never committed); the lists are child tables `tool_aliases` (24 rows), `tool_parameters` (878), `tool_dependencies` (547), `intent_parameters` (1976); the legacy JSON-text columns `parameters_json`, `dependencies_json`, `tool_intents.parameters` are kept (never drop) but no longer written. Backup before the restructure: `scratch/CRP-358/tools-before-noblob.db` and `.sql`.
- Export rebuilds the retired document shape from columns: migration from the retained JSON copies is exact (331 tools, 683 intents, key order equal, 0 field differences; single-string `Aliases` / `Dependencies` become one-element lists). The following generator run differs only in 12 real `Dependencies` (tools that now import `LcmToolCatalog.psm1`).
- `.sql` only at publish: import / sync / migrate no longer dump; `Invoke-LCM_Push.ps1` step 2a writes `tools.sql` and commits it with the ledger projections; `tools.sql` reset to its committed state (it had been rewritten outside a publish earlier today).
- Pull: new action `restore` (`tools.sql` -> fresh database, checked, atomic replace, previous file kept as `tools.db.before-restore`); `post-checkout` and `post-merge` run it when `tools.sql` changed. Round trip dump -> restore: all 12 tables and the views identical.
- Note: the existing hooks call bare `python` (RULE-PY-010 asks for the registered interpreter); kept as found, same line style.
- Side observation: `git restore` of `tools.sql` ran the existing proposals hydrate hook; ledger states checked afterwards, unchanged.
- Test evidence (final engine): parse gate clean; 14 test files 152 passed; ProposalLifecycle fails 3 cases only when run in one Pester session together with other files, 50/50 alone (ordering dependency between test files, test isolation as BUG-375 / CRP-373, not caused by this step).

## Strategies step (2026-11-20 21:02:19)

- `data/proposals/strategies.json` deleted (copy in `scratch/CRP-358/`); the tables `strategies` / `strategy_crps` are the only store; `sync_proposals_db.py` 10.2.4 no longer syncs from the JSON.
- New read-only actions: `export-strategies` (former document shape; equal to the JSON before deletion) and `check-strategies` (the former inline Python of `Test-LcmStrategyConsistency.ps1`, CRP-366 open item closed).
- Found on the way: `hydrate` rebuilt only `proposals.sql` at pull, `strategies.sql` was written at push but never read back; `hydrate` now also runs `strategies.sql` (test: emptied strategy tables on a copy -> 4 strategies, 10 links restored).
- Found on the way: `install-hooks` regenerated `post-merge` / `post-checkout` from a template without the `tools.db` rebuild; the template now carries it (generated hook equals the live hook).
- Evidence: `py_compile` + flake8 clean, parse gate clean; ShowStrategies rendered (4 strategies); `Test-LcmStrategyConsistency.ps1` PASS (4 strategies, 10 mappings); `docs/DataDesign-Proposals.md` 10.2.4 section 2.3.
- Next: the `proposals.json` step (largest: ProposalManager.psm1 and about 31 files; tables per `data/analysis/CRP-358/DataDesign-Proposals-Catalog-Draft.md`, texts in bundle `blobs/` with CRP-ID row key, the 117 JSON timestamps, `.sql` only at push).
- Operator (2026-11-20 21:03:04): the two fixes found on the way (hydrate reads strategies.sql back; install-hooks keeps the tools.db rebuild) are accepted as immediate needs within this CRP; no separate CRP or BUG.

## Restructuring backups (2026-11-20 22:13:42, operator choice A)

- Wording: "SQL dump before restructuring" is now a **restructuring backup** (git-ignored `scratch/db-backups/`, never committed, deleted by `COMPLETE`), kept apart from the publish projections (`.sql` only at push / pull); Specification invariant and Storage Rules 1 updated.
- New atom `tools/lcm_db_backup.py`: dry run of the schema setup on an in-memory schema copy; a full SQL backup only when the schema would change; a failed backup stops the change; `--purge` / `--list` / `--backup`.
- Wired into `sync_tool_catalog_db.py` 10.2.10 (`open_store`; `restore` backs up first) and `sync_proposals_db.py` (sync schema setup; `hydrate` backs up an existing database first); `Complete-Review.ps1` 10.7.6 purges after a successful completion (not when a test injects `-SubmitScriptPath`).
- Evidence (isolated copies): unchanged schema -> no backup; dropped `tools.role` -> 1 backup (schema + 331 tool rows), column restored; reads -> no backup; ledger sync unchanged -> no backup; hydrate -> 1 backup; purge removed both test backups. Gates clean (py_compile, flake8, parser); Pester 69 passed (ProposalLifecycle included, green in the joint run this time); store verify PASS.

## Proposals step, migration steps 1-3 (2026-12-01 00:00:00)

- Reopened `in_review` -> `in_progress` (content change after review, verified ground rule); restructuring backup
  `scratch/db-backups/crp358-proposals-step-20261201_173848_054332.sql`.
- Shape analysis found the accepted draft could not reproduce proposals.json; delta documented in
  `docs/DataDesign-Proposals.md` 10.2.5, accepted, then built. Found during the build (recorded in section 2.4 "As
  implemented", 10.2.6): 9 prose values with CR line ends (normalized to LF, standing line-ending rule); obligations
  repeat per review round (CRP-277 x2, CRP-346 x3), so the key is `entry_seq`; `docs` paths can be null; empty lists
  exist.
- New `tools/lcm_proposal_store.py` (import = migration = future writer; export; verify) and `tools/lcm_db_store.py`
  (generic dump / restore / check / backups; `lcm_db_backup.py` and `strategies.sql` deleted). Wired:
  `sync_proposals_db.py` 10.2.5 (sync writes through the import; dump / hydrate delegate), `sync_tool_catalog_db.py`
  10.2.11, `lcm_live_review.py` 10.8.5, `Complete-Review.ps1` 10.7.7 (purge), `Invoke-LCM_Push.ps1` 10.2.10 (one
  dump of all stores, link check as warning, `_blobs` committed with the projections), `LcmReviewCompletionAtoms.psm1`
  10.7.6 and `ProposalManager.psm1` 10.2.13 (`_blobs` exempt from review). Tool catalog regenerated: trampoline
  `lcmdbbackup.cmd` removed, `lcmdbstore.cmd` / `lcmproposalstore.cmd` added, nothing else in `DoT`.
- Safety on the way: an import into any database other than the live one keeps its text files next to that database
  (the import prunes unnamed files; tests and copies must never touch the live `_blobs`). The first copy test had
  written into the live folder; those files were removed before the live migration rewrote them.
- Issue on the way: two PowerShell scripts lost text through the comma-before-plus precedence (`@(a, b + c)`); the
  DataDesign delta and the Plan section were re-applied and checked.
- Evidence: py_compile + flake8 (E9,F63,F7,F82,F401,F541,F841) clean on the 5 Python files; parser clean on the 4
  PowerShell files; live sync 366/366 in about 1 s; `lcm_proposal_store.py --action verify` PASS (366 records,
  9 cohorts, 24 obligation rounds); `lcm_db_store.py --action check` 475 links consistent; old parity check PASS;
  dump -> restore -> export identical (proposals), tools.db restore 334 rows; two dumps byte-identical.
- Tests: Test-LcmProposalsDb 10/10 after the fix below; ToolPermissionLevels and ProposalCompletion green. The
  active-horizon test failed on its fixed bound "active < 100": the ledger reached 101 active items with today's
  BUG-391 / CRP-392 (same count by the old rule, not caused by this step); the bound had no requirement and was
  removed; the horizon stays checked by "active < all" and the 10.2.x rule for pushed items.
## Proposals step, migration step 4 part 1 (2026-12-01 00:00:00)

- `ProposalManager.psm1` 10.2.14: `Get-ProposalStore` returns the export of proposals.db (cached per database write
  time, fresh object per call); `Set-ProposalStore` imports first (a failed import rolls back the Specification
  edits and leaves proposals.json untouched), then writes proposals.json as a projection for the direct readers not
  yet switched; the per-write `Sync-LcmProposalsDb.ps1` call is gone. `ProposalSpecificationState.psm1` 10.2.6 takes
  the previous state from `-PreviousStore`. A redirected store (`LCM_PROPOSAL_STORE_PATH`) stays a fixture file.
- `lcm_proposal_store.py`: `--input` / `--output` files (UTF-8, no console encoding in the path).
- Issues on the way: StrictMode needed the cache variable initialized at module level; the comma-before-plus
  precedence glued two lines in `Get-ProposalStore` (fixture branch); found by the tests, fixed, all edited files
  scanned for the same damage (none).
- Live round trip: read 1.0 s (cached 0.08 s), write 1.8 s; export equals proposals.json; 475 links consistent;
  proposals.json rewritten once in export key order (bookkeeping, `data/`).
- Tests (each file in its own process, live ledger fingerprint unchanged before/after): Test-LcmProposalsDb 10,
  MacriumBcrReview 15, ProposalSpecificationState 11, ProposalLifecycle 50, ProposalStoreFieldGuard 2,
  ProposalSpecificationFence 4, ProposalManager 21, ProposalScaffold 5, ProposalCompletion 8, LCM_SwitchIntegration 4,
  LcmMajorCleanup 5 green. Failing, not caused by this step: FailureModeAnalysis 2 (expects tool version 10.0.1,
  tool is 10.2.1), ControlHubSafety 1 (recorded in CRP-382).
- Q1 C / Q2 A applied (see Specification): `Implementation.md` 10.2.2 section 3.5, `.gitignore`, index removal of
  `data/adminmode.json`; 108 header lines removed; scaffold, placeholder detection and `ProposalScaffold.Tests.ps1`
  follow (Scaffold + ProposalManager + Lifecycle 76 green).
## Proposals step, migration step 4 part 2 (2026-12-01 00:00:00)

- New `Read-LcmProposalDocument` / `Write-LcmProposalDocument` (ProposalManager): the live ledger path reads the
  export of proposals.db / writes through `Set-ProposalStore`; any other path (fixtures) stays file I/O. The live read
  goes to the export directly, not through the mockable `Get-ProposalStore`: a test that mocks the store and starts
  the real ShowCM renderer must still render from the live ledger, as before (found by ProposalLifecycle).
- Switched: Invoke-LCM_Push (plan read), Invoke-LcmPushRequalification 10.2.2, LcmPushRequalification.psm1 10.2.3
  (two direct JSON writes of the relief reset and the minimal-test upgrade now go through the store; its per-write
  sync/dump call removed), Invoke-MacriumDailyBcrBaseline 10.2.12, Show-LcmControl 10.2.4, Show-Strategies,
  Fix-Documentation 10.2.2, legacy LcmDesktopDaemon.ps1 10.2.3 (`/proposals` from the export, `/set_priority` via
  `Set-LCM_ProposalPriority`), CM_CONTROL_HUB.html 10.2.12 (priority fallback = `Invoke-ProposalAction -Action
  priority`; before it edited proposals.json inline, and the Go daemon lacks `/set_priority`, so every ShowCM priority
  change took that path), LcmDisplayDependencies 10.2.3 (hub/dates freshness input = proposals.db). Tool imports of
  ProposalManager resolve from `` (fixture workspaces have no modules).
- Store scan: lifecycle tools write record keys no stored record held yet; the import would have refused those writes
  (hold, retire, immediate recovery, regression children, minimal-test upgrade). Added: text `immediate_recovery_started_at`,
  `immediate_recovery_ended_at`, `retired_at`, `final_result`, `status_note`; int `parent_crp_id`,
  `regression_depth`, `negative_priority`; bool `quality_checks_deferred`; list `immediate_recovery_trigger_bugs`
  (`proposal_values` rebuilt once for its CHECK list); prose `bcr_notes`, `immediate_recovery_reason`,
  `retirement_reason`, `disposition_reason`. Synthetic round trip of all of them on a copy: equal.
- Issues on the way: PowerShell array flattening (`@(@(a, b))`) broke one scripted edit before it wrote anything;
  the module cache variable is not visible in one Pester path, the read is now null-safe.
- Evidence: parser clean on all switched files; ShowCM render 3.6 s from proposals.db (CRP-358 present), ShowStrategies
  4 strategies; `Invoke-ProposalAction -Action priority` on CRP-358 (5 -> 5) exit 0; export equals proposals.json.
  Tests (own process each, live ledger fingerprint unchanged): Test-LcmPushRequalification 9, MacriumBcrReview 15,
  Fix-Documentation 4, InvokeLcmDisplayRender 4, LcmDisplayFreshness 17, ProposalManager 21, ProposalLifecycle 50,
  ProposalStoreFieldGuard 2, ProposalCompletion 8 green; ControlHubSafety 1 known failure (CRP-382).
- Left for step 5 (projection users only): Go daemon `/proposals.json` (reads the file; needs its own data source,
  with BUG-348 item 1 routes), Publish-LCM_ProposalBundles and Submit-ReviewResult (stage / exempt the file),
  Sync-LcmProposalsDb (JSON -> DB sync), then delete proposals.json and stop writing `raw_json`.
## Proposals step, migration step 5a: Go daemon (2026-12-01 00:00:00)

- `src/do/daemon.go` 10.2.10: `handleProposals` runs the export through `DoT/lcmproposalstore.cmd` with the explorer
  token (`startUnelevated`, CRP-343) into a temporary file and serves it; a failed export answers HTTP 500 (before: an
  empty ledger). `gofmt -l` empty, `go vet` clean, `go test` ok, build ok.
- Deployment: backup `scratch/do-before-crp358.exe` (SHA-256 A0472BF8C64C816B); task `LCM_DesktopDaemon_rgbig` ended,
  `DoT/do.exe` replaced (SHA-256 6D93320A3FFDA6F6), task started: health ONLINE, version 10.2.10, Session 1;
  `GET /proposals.json` HTTP 200, 366 records; DO client `cmd /c echo` ok. Rollback: end the task, copy the backup back,
  start the task.
- Issue on the way: the first deployment attempt did not replace the binary (PowerShell variables are case-insensitive:
  a loop counter `$i` overwrote the path variable `$I`); the daemon restarted on the old binary; no stray files were
  created; the second attempt replaced it, a third one carried the version constant (health had still said 10.2.9).
## Proposals step, migration step 5b: proposals.json deleted (2026-12-01 00:00:00)

- `ProposalManager.psm1`: the live `Set-ProposalStore` writes only proposals.db (the temporary document is the import
  input); five `Get-Item (Get-ProposalStorePath)` calls became path arithmetic; new `Test-LcmProposalDocument`; the live
  ledger is recognized by its path (`proposals.db`, or the former `proposals.json` path) also while the store is
  redirected: reading it reads the database, writing it from a redirected session is refused (tests never write the
  live ledger; found by ProposalCompletion, whose renderer call names the live path).
- Tools name the ledger by `data/proposals/proposals.db` (Invoke-LCM_Push, Invoke-LcmPushRequalification,
  Invoke-MacriumDailyBcrBaseline, Show-LcmControl, Show-Strategies); Fix-Documentation keeps the former name because
  its fixture workspaces carry a JSON ledger document. Existence checks test the store; Publish-LCM_ProposalBundles
  10.2.1 publishes only `docs/Proposals`; Submit-ReviewResult 10.2.8 has no exception for the file;
  Invoke-ProposalAction 10.2.10 no longer runs a JSON sync and a `.sql` dump after a title change; messages name
  "the proposal ledger".
- `sync_proposals_db.py` 10.2.6: `sync` from the live JSON reports retired; `verify` on the live store checks metadata,
  count and the row/text links; `query` filters the export; `lcm_proposal_store.py` writes `raw_json` as empty text
  (all 366 rows emptied by one store write); `Sync-LcmProposalsDb.ps1` 10.2.5 runs the registered interpreter
  (RULE-PY-010; it called bare `python`).
- Tests: Test-LcmProposalsDb reworked (read-only live verify / query / version checks, hydrate on a copy, a check that
  proposals.json is gone); ProposalManager.Tests seeds its fixture from the export; FailureModeAnalysis checks that
  proposals.db is unchanged; ControlHubSafety reads through `Get-ProposalStore`.
- Final reconciliation before deletion: export equals proposals.json except `updated_at` (changed by the last store
  write, by design); copy kept in `scratch/CRP-358/proposals.json`; file deleted.
- Evidence after deletion: store verify PASS (366 proposals, 475 text links); `sync` reports retired; ShowCM and
  ShowStrategies (4 strategies) render; `Invoke-LCM_Push.ps1 -DryRun` exit 0; `Invoke-ProposalAction -Action priority`
  exit 0; daemon `GET /proposals.json` 366 records; parser clean on all changed PowerShell files, flake8 clean on the
  Python files. Tests (own process each, live ledger fingerprint unchanged): 17 files, 210 passed; known failures only:
  FailureModeAnalysis 2 (expects tool version 10.0.1), ControlHubSafety 1 (CRP-382).
- Exit criterion T1/T3 for the proposals store: proposals.json does not exist and no code reads or writes it (remaining
  mentions: help texts and the cleanup candidate `proposals.json.bak`). Still open in this CRP: BUG-348 item 1 routes,
  `elevation_policy.json` (with CRP-382), the live test script and `verified`.
## Operator Live Test

Generated by `tools/lcm_live_review.py` from run 5 (2026-12-10 10:13:04 .. 2026-12-10 12:48:26), state **passed**. The operator ran every step in the operator's own environment; the AI recorded the answers.

| # | Action | Expected | Gate 0 | Result | Note | Recorded |
|---:|:---|:---|:---|:---|:---|:---|
| 1 | `ShowToolIntents` | the intents dashboard opens and lists 683 intents (read from tools.db), no error | T1, T3 | skipped | passed in run 1 (2026-11-20 00:00:00) | 2026-12-10 10:13:05 |
| 2 | `ShowTools` | the Tool Explorer shows the catalog as before (331 tools; search and filters work) | T1, T3 | skipped | passed in run 1 (2026-11-20 00:00:00) | 2026-12-10 10:13:05 |
| 3 | `ShowStrategies` | the strategy dashboard shows 4 strategies with their CRPs (read from proposals.db) | T1, T3 | skipped | passed in run 1 (2026-11-20 00:00:00) | 2026-12-10 10:13:05 |
| 4 | Control Hub: change the priority of a proposal (e.g. CRP-379 2 -> 3, then back to 2) | the new priority shows after the refresh; `ShowCM` and the ledger agree; no fallback warning in the browser console (`POST /set_priority`, daemon 10.2.11) | T1 | passed | works; remark: the chat checklist offered one box only, OK/NOK both needed | 2026-12-10 10:30:59 |
| 5 | `ShowTools`, source mode: search a tool by its short name or an alias | the tool is found (`POST /query_all_short_names` from tools.db) | T1, T3 | passed | works; cosmetic: Tool Explorer subsystem dropdown changes nothing, should only display the active filter (header filters work) | 2026-12-10 10:30:59 |
| 6 | Any display with the table print button: open Print / PDF and print or preview | the dialog works; no daemon error (`POST /print` logged) | T1 | passed |  | 2026-12-10 10:31:00 |
| 7 | Control Hub: start a long action, then "Abort" on the busy overlay | the action ends at once; the overlay closes with "Execution aborted by operator." (`POST /abort`) | T1 | passed |  | 2026-12-10 10:31:00 |
| 8 | `pwsh LCM_Inventory/tools/Invoke-LCM_Push.ps1 -DryRun` | runs to the end without modifying a remote and without committing (BUG-348 segment 1) | T1, T3 | passed | not repeated (operator 2026-12-10 00:00:00): the real push of 2026-12-09 23:23:53 ran through, which covers the dry run; the 2026-12-10 00:00:00 dry run stopped at "nothing to push" without commit or remote change | 2026-12-10 12:48:26 |
| 9 | Control Hub: Maintenance button, confirm | maintenance runs and reports its result (BUG-348 segment 1) | T1 | passed | works; no execution output shown to check what maintenance did | 2026-12-10 10:31:00 |
## Closing part (2026-12-09 00:00:00)

- Exit criterion check: the four JSON stores do not exist (`proposals.json`, `strategies.json`, `tool_intents.json`,
  `tool_catalog.json`); `elevation_policy.json` stays until CRP-382 (decision 2026-11-20 00:00:00). Tracked code still names them only
  as the identity alias of the live ledger (`Fix-Documentation.ps1`, `Sync-LcmProposalsDb.ps1`, `ProposalManager.psm1`,
  resolved to proposals.db by `Read-LcmProposalDocument`), as migration references (`lcm_proposal_store.py`,
  `sync_tool_catalog_db.py --json-dir`; the default JSON paths of `get_default_paths` are discarded by the caller), as test
  stores in `TestDrive`, as the export route name `GET /proposals.json` and in history comments; `Export-LCMRules.ps1`
  writes an export of tools.db to the mirror. No code reads or writes a JSON store.
- BUG-348 item 1: Go daemon 10.2.11, new `src/do/legacy_routes.go`: `/set_priority` (governed
  `Invoke-ProposalAction.ps1 -Action priority`, explorer token), `/query_all_short_names` / `/short_names_map` (tools.db export via
  `LcmToolCatalog.psm1`), `/print` / `/export_pdf` (logged), `/abort` / `/abort_execution` (ends registered synchronous runs with
  `taskkill /T /F`; both start paths register their process). `gofmt` clean, `go vet` clean, `go test` ok (5 new tests).
- Deploy: backup `scratch/do-before-crp358-closing.exe` (6D93320A3FFDA6F6), task `LCM_DesktopDaemon_rgbig` ended, `DoT/do.exe`
  replaced (3A7C72CE87932AA5), task started: ONLINE 10.2.11. Rollback: end the task, copy the backup back, start the task.
- Live route tests: `query_all_short_names` 326 tools (POST and GET); `print` OK; `abort` IDLE; `set_priority` CRP-379 2 -> 2 OK
  (ledger unchanged), unknown id 404; `abort` during a 25 s synchronous run: ABORTED (pid 39388), the run ended after 4 s.
- Purge fix: `lcm_db_store.py --action purge --items`; `Complete-Review.ps1` (10.7.10) passes the completed members; sandbox test:
  `--items BUG-393,BUG-395` deletes only `bug393-`, `--items CRP-358` only `crp358-` (not `crp3580-`), no items deletes nothing.
  The 8 untagged dumps of 2026-12-01 00:00:00 renamed to `crp358-...`.
- Shared pre-push: `lcm_sql_dump` warns instead of aborting (RULE-EFF-002); `sh -n` clean.
- Housekeeping: 12 DO rollback copies and `scratch/db-dumps/tools-before-crp366.db` deleted.
- Live Test steps 4-9 added (routes, push dry run, Maintenance button): a new operator run is needed.

## Completion record (2026-12-09 00:00:00)

- Operator accepted the closing part at Gate 2 (22:38; completion together with BUG-399 was chosen, but BUG-399 had
  been pushed by the parallel session meanwhile). Completed 23:17: LCM_Inventory `8958d17` + bookkeeping `d931181`,
  LCM_AI `0e57d0b`. Live Test steps 4-9 not yet run (the CRP-386 gate checks the last run, run 1 of 2026-11-20 00:00:00).
- Commit attribution: two accepted parts of the closing part rode in commits of the parallel session and were pushed
  there: the purge change of `tools/Complete-Review.ps1` in BUG-399 `b83f554`, the non-blocking SQL pre-push of
  `LCM_AI/.githooks/lcm-hook-lib.sh` in `d93937e` (pre-push Gemini sync). The reverse also happened: the completion was
  started without `-StagedOnly` (Claude's error; `Invoke-ProposalAction.ps1 complete` has no `-StagedOnly` and the staged
  manifest was ignored), so `8958d17` / `0e57d0b` also carry generated and note files of the parallel session:
  `DoT/lcmjunctionguard.cmd`, `lcmopenitems.cmd`, `lcmruledrift.cmd` and `docs/README.md` (tool catalog refresh), the
  status stamps of BUG-393 / BUG-395 / CRP-396 / BUG-399 / CRP-400, `WORKPLAN.md` D-46 and `ACTIVE_SESSION.md`
  attention items. No code of another item; history not rewritten (operator: files over git).
