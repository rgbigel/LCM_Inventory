# Specification: CRP-358

Module: docs/Proposals/358_CRP-Retire-JSON-Stores-Replaced-By-SQLite/Specification CRP-358.md  
Purpose: Retire JSON Stores Replaced By SQLite  
Path: LCM_Inventory/docs/Proposals/358_CRP-Retire-JSON-Stores-Replaced-By-SQLite/Specification CRP-358.md  
Authors: Rolf  
Version: 10.7.4  
Status: Pushed  
Date: 2026-12-09 21:43:28

```yaml
CRP-ID: CRP-358
Title: Retire JSON Stores Replaced By SQLite
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-12-09 20:49:50
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Analysis 2026-11-18 00:00:00 (topic C): JSON is the authority in practice although RULE-LCM-001 names proposals.db. Retire in order: strategies.json, tool_intents.json, tool_catalog.json, proposals.json (last; cohorts, obligations and settings are missing in the DB). Each step: read-only reconciliation report (key sets, field comparison, settings) under data/analysis, operator decision, schema additions, store accessor switched to SQLite, JSON deleted in the same change set as its writers.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
T1 The SQLite tables are the only store: proposals.db for the ledger and strategies, tools.db for tools, intents and atom permissions; the catalog generator and every other writer write the tables directly.

T2 One-time reconciliation per JSON file against its table; in a dispute the table wins (operator 2026-11-19 00:00:00).

T3 After the reconciliation no tool reads or writes the JSON file again, and it is physically deleted in the same change set as its last reader and writer ("as soon as possible", operator 2026-11-19 00:00:00).

### Invariants and Exit Criteria
- No ledger or table column is dropped (archive by marking); a restructuring backup is taken before any table restructuring (see Storage Rules 1).
- Every switched reader and writer passes its syntax gate and tests; the reconciliation report per file is kept under data/analysis.
- Exit: none of the four JSON files exists; a search finds no code reading or writing them.

### Explicit Non-Goals
- Generated presentation artifacts that merely embed data (displays); they move to live data with CRP-382.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Dependents
- CRP-361 T4 (intent call statistics), CRP-363 (atom data design), CRP-369 (planned together).

## Live Test (CRP-386 script, 2026-11-20 22:35:57)

| # | Action | Expected | Gate 0 |
|---:|:---|:---|:---|
| 1 | `ShowToolIntents` | the intents dashboard opens and lists 683 intents (read from tools.db), no error | T1, T3 |
| 2 | `ShowTools` | the Tool Explorer shows the catalog as before (331 tools; search and filters work) | T1, T3 |
| 3 | `ShowStrategies` | the strategy dashboard shows 4 strategies with their CRPs (read from proposals.db) | T1, T3 |
| 4 | Control Hub: change the priority of a proposal (e.g. CRP-379 2 -> 3, then back to 2) | the new priority shows after the refresh; `ShowCM` and the ledger agree; no fallback warning in the browser console (`POST /set_priority`, daemon 10.2.11) | T1 |
| 5 | `ShowTools`, source mode: search a tool by its short name or an alias | the tool is found (`POST /query_all_short_names` from tools.db) | T1, T3 |
| 6 | Any display with the table print button: open Print / PDF and print or preview | the dialog works; no daemon error (`POST /print` logged) | T1 |
| 7 | Control Hub: start a long action, then "Abort" on the busy overlay | the action ends at once; the overlay closes with "Execution aborted by operator." (`POST /abort`) | T1 |
| 8 | `pwsh LCM_Inventory/tools/Invoke-LCM_Push.ps1 -DryRun` | runs to the end without modifying a remote and without committing (BUG-348 segment 1) | T1, T3 |
| 9 | Control Hub: Maintenance button, confirm | maintenance runs and reports its result (BUG-348 segment 1) | T1 |

## Absorbed Operator Remarks

> another problem resulted from using the old version of SQLite tables which were represented as .json files. As per a previous CRP, i had already asked to to a one - time match, giving preference to the tables in case of "dispute", AND THEN NEVER TO USE THE .json FILES AGAIN. They should be eliminated physically as soon as possible.

(Operator, 2026-11-19 00:00:00.)

## Operator Decisions (2026-11-19 17:29:38)

1. Old timestamps (2026-10-13 00:00:00 items): for `pushed_at` (88 rows) and `created_at` (29 rows) the JSON batch times win; the
   table is corrected to the JSON values before `proposals.json` is deleted (exception to "the table wins", these
   117 values only).
2. Missing tables: draft the data design for proposal settings, review cohorts, review obligations and the catalog fields
   `Aliases`, `Role`, `Domain`, `IntentElevated` (read-only draft under `data/analysis/CRP-358/`).
3. Intent call statistics: the writer `Update-LcmToolIntentCall` (`modules/LcmToolCatalog.psm1`) moves to the table with
   the tool stores; tests writing into the live store are BUG-375.

## Operator Decision (2026-11-20 00:34:22)

- "We must eliminate all" JSON stores: also `data/tools/elevation_policy.json` (generated from tools.db for the Go daemon, which has no SQLite driver); it goes when the daemon reads SQLite itself (CRP-382 driver decision).
- Verified write direction (2026-11-20 00:00:00): JSON first, table copied from it - `Set-ProposalStore` writes proposals.json and syncs JSON to proposals.db; `Update-ToolCatalog.ps1` writes tool_catalog.json / tool_intents.json and `sync_tool_catalog_db.py` copies them into tools.db. CRP-358 reverses this: writers write the tables, the JSON files are deleted.

## Absorbed From BUG-348 (2026-11-20 17:18:34)

- BUG-348 item 1: the Go daemon lacks the routes `/set_priority` and `/query_all_short_names` (and `/print`, `/abort`) that pages call; the legacy PowerShell daemon served them from `proposals.json` / `tool_catalog.json`. Decision 2026-11-19: served through the governed tools and the tables, implemented with this CRP (no new JSON dependency).

## Operator Decisions 2026-11-20: Storage Rules (consolidated 2026-11-20 21:40:30)

Consolidated by operator instruction from the decision entries of 2026-11-20 00:00:00 (17:39, 20:48, 20:52, 20:55, 20:59, 21:26, 21:35); superseded intermediate locations are left out, the earlier wording is in the Git history.

### 1. SQL projections

- `.sql` files are publish projections only: they exist so a pushed state can be rebuilt from the remote. They are written at push (`Invoke-LCM_Push.ps1` step 2a) and rebuilt into the tables at pull (git hooks `post-checkout` / `post-merge`: `sync_proposals_db.py --action hydrate`, `sync_tool_catalog_db.py --action restore`); no other use.
- An earlier open item to write `proposals.sql` on every ledger write (for text search) is withdrawn; text search goes through the text files of section 3.
- Restructuring backups are a different thing (operator 2026-11-20 00:00:00): before any schema change and before a rebuild at pull, the store engine writes a full SQL backup to the git-ignored `scratch/db-backups/` (`tools/lcm_db_backup.py`; a failed backup stops the change); never committed; deleted by `COMPLETE` after a successful completion.

### 2. No blobs in the tables

- Tables hold scalar columns and child tables only; no document or JSON blobs.
- Text lives in normal `.md` files (or small `.json` objects), linked both ways with its table row (row -> file path; file frontmatter -> row key), so textual lookup works on the files (Obsidian may be considered).

### 3. Text storage

- Texts of CRP/BUG items: one shared root next to the bundles, `docs/Proposals/_blobs/<nnn>_<CRP-ID>/<column_name>.md` (e.g. `docs/Proposals/_blobs/358_CRP-358/details.md`). No slug in the path, so renames never move files; the title is in the frontmatter.
- Texts of tables not tied to an item (e.g. the tool store): `docs/DataDesign-<Domain>/blobs/`, next to the table's data design document.
- Row key: the frontmatter names `CRP-ID` and `column_name`; tables with several rows per item add secondary key(s) (e.g. repository, cohort member). The combination `CRP-ID` + secondary key(s) + `column_name` is unique (normalized, usable as a join key in views). The table row names the file.
- The `_` prefix sorts the root apart from the `<nnn>_...` bundle folders and keeps every bundle scan (resolver, purge, displays: names starting with a digit) from treating it as a bundle.
- Both locations are under `docs/`: visible, never git-ignored (checked 2026-11-20 00:00:00), and part of the visual review.
- Consequences: the bundle purge at push never touches item texts (no CRP-339 exception needed); the 149 records without a bundle keep their texts in the same root.

### 4. Ledger data design

- The blob-free ledger design is accepted: `docs/DataDesign-Proposals.md` section 2.4 and `data/analysis/CRP-358/DataDesign-Proposals-NoBlob-Draft.md` section 5 (columns named `column_name`). Implementation follows the migration order of the draft, section 4.

## Live Review Findings

- 2026-11-20 22:40:24 run 1 step 2 (`ShowTools`): ShowTools: Invoke-RestMethod timeout after 5 s (HttpClient.Timeout); no window; do.exe dispatch also showed nothing

## Operator Decisions 2026-12-01 00:00:00 (proposals step)

- The additive design delta of `docs/DataDesign-Proposals.md` section 2.4 is accepted (option B: documented first, then built).
- Ledger item texts (`docs/Proposals/_blobs/`) are internal representations of ledger columns: the CRPs themselves are
  reviewed, so the text files are exempt from any review obligation; they must agree with the rows. The push commits
  them with the `.sql` projections (bookkeeping); pull brings them with the repository.
- Option A: one generic store tool for every SQLite store (publish projection at push, rebuild at pull, restructuring
  backups, row/text-file check), used throughout; it absorbs `tools/lcm_db_backup.py` and the separate
  `strategies.sql`.
- Cohorts get no review step of their own: the cohort tables only store what the existing tools write (one BCR for all
  members together, RULE-LCM-002, instead of one per member).
- Rule text to follow in the rule change set (CRP-374): RULE-EFF-001 / RULE-LCM-004 name `docs/Proposals/_blobs/` as
  exempt; the tools already apply it (`Test-LcmBcrExcludedPath`, `Get-ReposUnderReview`).

## Operator Decisions 2026-12-01 00:00:00 (absorbed: ADMINMODE state, bundle document status)

- Q1 C: `data/adminmode.json` (ADMINMODE state, RULE-REV-011) is machine-local state: documented in
  `docs/Implementation.md` section 3.5, git-ignored and removed from the index; recreated at every workspace open by the
  VS Code task "Initialize ADMINMODE"; a missing file refuses every rule change (fail closed).
- Q2 A: Implementation Plan and Walkthrough carry no `Status:` line; the item state lives only in the ledger and the
  Specification (ground rule d). The scaffold writes none, the placeholder marker is the scaffold text
  `Not written yet:`, and the header line was removed from 108 existing bundle documents (body untouched). Found
  because CRP-386 looked "in progress" in its Plan and Walkthrough while ledger, Specification and ShowCM said pushed.

## Open Item (BUG-395 finding, 2026-12-09 18:24:10): backup purge runs on every completion

- `Complete-Review.ps1` purges `scratch/db-backups/` (`lcm_db_store.py --action purge`) after any completion. Until
  BUG-395 delta 3 the step never ran in production; on the BUG-395 completion it deleted the 9 CRP-358
  restructuring dumps of 2026-12-01 00:00:00 although CRP-358 is not completed (learned advice 2026-11-18: dumps are deleted
  only after the completion checks of the restructuring item). Restored the same day from the baseline image
  `D827E2C81E236BE3-@B_D4P3+4-WDB850-AD-03-03.mrimgx` (9 of 9 identical). DONE (closing part 2026-12-09: `--action purge --items <completed members>`; the 9 dumps of 2026-12-01 00:00:00 carry the prefix `crp358-`)
- To do in this CRP: purge only the backups of the items being completed (backup names carry the item, e.g.
  `crp358-...`), or run the purge only on the completion of the restructuring item. Until then every `COMPLETE`
  deletes these backups again; they stay recoverable from the daily baseline. DONE (2026-12-09 00:00:00, see above)

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- routes /set_priority, /query_all_short_names, /print, /abort through the governed tools and tables (operator 2026-11-19) [source: BUG-348 Implementation Plan BUG-348.md] DONE (closing part 2026-12-09: daemon 10.2.11, `legacy_routes.go`; live tested, Live Test steps 4-7)
- operator live tests: full push dry run, Control Hub Maintenance button (from BUG-348) [source: BUG-348 Implementation Plan BUG-348.md] DONE (registered as Live Test steps 8 and 9, 2026-12-09 00:00:00)
- DO records the intent call statistics in the table; align or retire Update-LcmToolIntentCall (from CRP-361 T4) [source: CRP-361 Implementation Plan CRP-361.md] -> carried into CRP-382 (the Go daemon has no SQLite driver until the CRP-382 driver decision; 2026-12-09 00:00:00)
- delete the DO rollback copies scratch/do-before-crp361.exe and do-before-crp361-seg2.exe with the other DO rollback copies (from CRP-361) [source: CRP-361 Implementation Plan CRP-361.md] DONE (2026-12-09: 12 rollback copies deleted; `do-before-crp358-closing.exe` of the closing deploy is deleted at this CRP's completion)
- delete the backup scratch/db-dumps/tools-before-crp366.db (CRP-366 completion checks passed) (from CRP-366) [source: CRP-366 Implementation Plan CRP-366.md] DONE (2026-12-09: deleted)
- operator decision: reset the polluted intent call statistics once, or keep them marked (from BUG-375) [source: BUG-375 Implementation Plan BUG-375.md] DONE (operator 2026-12-09 00:00:00 Q1 B: kept, marked unreliable before `intent_call_statistics_reliable_since` = 2026-12-09 21:42:45 in `_lcm_tools_db_metadata`; docs/DataDesign-Tools.md)
- The LCM pre-push SQL export (shared hook `LCM_AI/.githooks/lcm-hook-lib.sh`, `lcm_sql_dump`) aborts the push when
  `proposals.sql` is uncommitted after the export; RULE-EFF-002 says bookkeeping never aborts a push: commit the
  projection mechanically instead [source: BUG-395 Specification section 5, open item 6] DONE (closing part 2026-12-09: `lcm_sql_dump` warns, never aborts the push)

## Open Items From The Review Baseline Of 2026-12-09 00:00:00

- `Invoke-MacriumBcrReview.ps1` cannot pin an operator-chosen baseline: every `bcr` remounts the newest image of the day
  (RULE-REV-012 reading). Operator 2026-12-09 00:00:00 chose the first image of the morning (`...-03-03.mrimgx`, 10:42) as the
  review baseline for BUG-393 / CRP-358 while a newer one (`...-04-04.mrimgx`, 20:36) existed; it was mounted with
  `Mount-MacriumLatestBaseline.ps1 -ConfirmMount -ImagePath`. Needed: an explicit baseline choice the launcher keeps. -> carried into CRP-397 (operator 2026-12-09 00:00:00 Q2 A)
- `Start-MacriumDailyBackup.ps1 -ForceNewBackup -Mount -NoLaunchReview` (via DO, elevated) created `...-04-04.mrimgx` but
  mounted it late: about 10 minutes after the image was written, after the operator-chosen `...-03-03` had been remounted
  explicitly (21:0x check: F: and the registry show `...-04-04`). A running `-Mount` step silently replaced the baseline the
  operator had chosen (correction of the first reading `did not mount it`, 2026-12-09 00:00:00). -> carried into CRP-397 (operator 2026-12-09 00:00:00 Q2 A)
- DO dispatched that elevated command with `NoExit: false`; RULE-ELEV-005 requires elevated consoles to stay open. -> carried into CRP-397 (operator 2026-12-09 00:00:00 Q2 A)
- Analysis (operator 2026-12-09 20:49:00, target design of the BCR baseline; do not change the behavior before the
  analysis): several baselines may be mounted at once on the allowed drive letters (F:, G:, H:, I:). When BCR is told by
  a parameter which drive to use (e.g. G:), it uses that drive; otherwise it allocates one for the image selected by
  backup date (default: newest). It NEVER allocates a drive letter that is already assigned, not even at GoodMorning;
  it only checks that the volume label of the drive (e.g. F:) equals the label of D:. If the current BCR does not work
  this way, it needs a redesign. To analyze: how Invoke-MacriumBcrReview.ps1, Mount-MacriumLatestBaseline.ps1,
  Start-MacriumDailyBackup.ps1 -Mount and GoodMorning choose, reuse, dismount and remount drives today. -> carried into CRP-397 (operator 2026-12-09 00:00:00 Q2 A)
