# Implementation Plan: CRP-358 - Retire JSON Stores Replaced By SQLite

Date: 2026-12-01 19:16:59

## Step: tool_intents.json + tool_catalog.json (with CRP-363 tables; 2026-11-20 17:32:48)

- `tools/sync_tool_catalog_db.py` 10.2.7: the only reader/writer of tools.db (`export`, `import`, `record-call`, `sync`, `verify`, `dump`, one-time `migrate`); additive columns `raw_json` (tools, tool_intents), `aliases_json`, `role`, `domain`, `intent_elevated` (tools), `atom_id` (tool_intents); atom tables per CRP-363; generic `tools.sql` dump of every table.
- `modules/LcmToolCatalog.psm1` 10.2.7: `Get-LcmToolStoreDocument` / `Save-LcmToolStoreDocument`; `Get-LcmToolCatalogData` and `Update-LcmToolIntentCall` on the store.
- Readers/writers switched (no JSON path left): Update-ToolCatalog, LcmAhkAtoms (+test), DaemonActionController, LcmSecurityGateway, LcmDisplayDependencies, Export-LCMRules (mirror = export), Invoke-LCM_Push (commits tools.sql in step 2a), Invoke-LcmAction, Invoke-LcmProtocol, Invoke-PrivilegedTool, LcmDesktopDaemon, Remove-LcmShortName, Show-ToolIntents, Sync-ToolSymlinks, Test-GeneralReadiness, Test-LcmExternalToolDocumentation, Test-RepoReadiness, Sync-LcmCatalogMacros (explicit -CatalogPath = test fixture only), tests ToolIntentMetrics / ToolPermissionLevels / LcmElevatedDaemon (isolated tools.db copy, `LCM_TOOLS_DB_PATH`).
- `config/tool_catalog.json`, `config/tool_intents.json` deleted; entries removed from `config/structure.lock.json` and `config/lcm-path-map.json`; `docs/DataDesign-Tools.md` 10.2.5.
- Remaining steps of this CRP: `strategies.json`, `proposals.json` (with the 117 timestamps), BUG-348 item 1 (routes), `elevation_policy.json` (goes with the CRP-382 data service).

## Step: proposals.json (started 2026-12-01 00:00:00; reopened to in_progress)

- Design: `docs/DataDesign-Proposals.md` section 2.4 with the additive delta of 2026-12-01 00:00:00 (state history keys,
  `proposal_column_kinds`, `document_summary.json`, cohort audit items) and "As implemented"; accepted by the operator
  2026-12-01 00:00:00 (option B), together with option A (generic store tool `tools/lcm_db_store.py`) and the review exemption
  of `docs/Proposals/_blobs/`.
- Migration order status: steps 1-3 done 2026-12-01 00:00:00 (backup; tables and text files written by the normal sync path,
  which now calls `tools/lcm_proposal_store.py`; export equals proposals.json).
- Step 4 done 2026-12-01 00:00:00 (store switched; direct readers and writers switched, see Walkthrough). Remaining was (step 4): `ProposalManager.psm1` `Get-` / `Set-ProposalStore` read the export and write through the
  import instead of proposals.json; then the other readers (about 31 files, `proposals.md` section 5), the Control Hub
  page, the Go daemon reference (BUG-348 item 1 routes). Step 5: delete proposals.json and its JSON code; stop writing
  `raw_json`. Then the live test script (verified ground rule c) and `verified`.
- Step 5 (next): Go daemon data source for `/proposals.json` (with BUG-348 item 1 routes), Publish-LCM_ProposalBundles / Submit-ReviewResult / Sync-LcmProposalsDb without proposals.json, delete proposals.json, stop writing `raw_json`; then the live test script (verified ground rule c) and `verified`.
- Step 5a done 2026-12-01: Go daemon 10.2.10 serves `GET /proposals.json` from the export of proposals.db (launcher
  `lcmproposalstore.cmd`, explorer token, 500 on a failed export); deployed (rollback `scratch/do-before-crp358.exe`).
- Step 5b (one change set, so no stale file remains): `ProposalManager.psm1` - `Set-ProposalStore` stops writing
  proposals.json in the live store; five `Get-Item (Get-ProposalStorePath)` calls (lines about 1505, 1542, 2887, 2915,
  2962) become path arithmetic; existence checks of the ledger file in Invoke-LCM_Push (130), LcmPushRequalification
  (34), Show-LcmControl (214), Fix-Documentation (184), Invoke-MacriumDailyBcrBaseline (352), Show-Strategies (58)
  test the store instead; Publish-LCM_ProposalBundles (66, 94, 108) and Submit-ReviewResult (277) drop the file;
  `Sync-LcmProposalsDb.ps1` / `sync_proposals_db.py`: `sync` from JSON retired, `verify` = store verify (rows <-> text
  files, projection), `query` from the export (no `raw_json`); import stops writing `raw_json` (column kept, NOT NULL:
  empty text); tests reading the live file: Test-LcmProposalsDb, ProposalManager.Tests (line 16), FailureModeAnalysis
  (203, 281), ControlHubSafety (248); docs: `Implementation.md` section 4 ledger schema, `DataDesign-Proposals.md`
  section 1; then delete proposals.json.
- Not part of 5b, still open in this CRP: BUG-348 item 1 routes (`/set_priority`, `/query_all_short_names`, `/print`,
  `/abort`); the ShowCM priority button works through its fallback (`Invoke-ProposalAction -Action priority`).
- Step 5b done 2026-12-01: proposals.json deleted (see Walkthrough). Remaining in this CRP: BUG-348 item 1 routes, `elevation_policy.json` (with the CRP-382 data service), the live test script (verified ground rule c), then `verified`.
