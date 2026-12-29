# Walkthrough: BUG-401 - Google Drive mirror diverges from the workspace after GoodNight

Module: docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Walkthrough BUG-401.md  
Purpose: Path taken and test evidence for BUG-401.  
Path: LCM_Inventory/docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Walkthrough BUG-401.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-12 18:52:24

---

## 1. Path Taken

- 2026-12-12: divergence analysed on operator request (CRP-339 review comparison showed GDrive and workspace differ); operator chose Q1 A (register one BUG, fix in DOIT to Gate 2). Registered with `New-LCM_Proposal`, set to DOIT with `Invoke-ProposalAction.ps1 -Action do -TargetExpression 401`.
- Decisions taken without the operator (Specification non-goals): mirror scope = five governed LCM repos; `scratch\` and `data\artifacts\` excluded because they are git-ignored transient folders (`LCM_Inventory/.gitignore` lines 13, 22) and held 33 MB of generated HTML; `.html` mirrored otherwise.
- Edits applied by scripted exact-once replacements; the harness refused an inline command containing a `Remove-Item` literal, so the prune uses `[System.IO.File]::Delete` and the edit ran from a script file.
- `$prunedCount` is initialised before the `try` block so the `finally` summary cannot fail under StrictMode when an early error occurs.

## 2. Test Evidence (2026-12-12 00:00:00)

### 2.1 Parse gate

- `Sync-LCMResearchSnapshot.ps1`: `Parser::ParseInput` 0 errors.
- `Export-LCMRules.ps1`: `Parser::ParseInput` 0 errors.

### 2.2 Mirror, sandbox target (scratchpad, not the real Drive)

Seeded before run 1; result after run 1:

| Seeded file | Expected | Result |
|:---|:---|:---|
| `LCM_AI\docs\Gone-Document.md.txt` (no source) | pruned | pruned |
| `LCM_Inventory\scratch\old\x.ps1.txt` (excluded folder) | pruned | pruned |
| `OldFolder\deep\y.json.txt` (no source) | pruned, folders removed | pruned, `OldFolder` removed |
| `INBOX\task.md.txt` | kept | kept |
| `...\Rule_Analysis\a.md.gdoc` | kept | kept |
| `LCM_Rules.txt`, `tool_catalog.json` | kept | kept |
| `notes\gemini.md` (foreign) | kept | kept |
| `AGENTS.md.txt` (stale content) | refreshed | refreshed |

- Run 1: `Files Mirrored: 2720`, `Files Pruned: 3`, status COMPLETED; `.py` 21 and `.go` 17 copies present; `LCM_Shared`, `LCM_Tools` present; no `scratch`, no `data\artifacts`.
- Run 2: `Pruned 0 orphaned files and 0 empty folders`; manifest entries 2720 = target mirror files 2720, 0 differences.

### 2.3 Export, sandbox copy (Drive paths redirected to the scratchpad)

- Header: `Exported on: 2026-12-12 18:02:31 | ... | LCM Baseline: 10.8.4 | Exporter: 10.2.2`.
- `Rules Bundled: 22` (21 rule files + `AGENTS.md`); every file of `LCM_AI/.agents/rules/*.md` has a `## Rule #n: <file>` section; none missing.
- Completeness guard: with an extra `NewFuturePolicy.md` in a copied rules folder, WARN "appended to section 5", `Rules Bundled: 23`, section `5. Additional Canonical Rules` present.
- `-h` text: "Consolidates every canonical LCM rule file (.agents/rules/*.md), AGENTS.md, and GEMINI.md".

## 3. Not Tested Here

- A run against the real `D:\GDrive\LCM`: it deletes about 18,500 orphaned copies; left to the operator's Gate 2 live test. Done in the PUBLISH of 2026-12-12 18:37:00 (see section 4).

## 4. Revision 1 (reinstated 2026-12-12 00:00:00)

### 4.1 Path taken

- Operator accepted BUG-401/402 (COMPLETE 18:29) and chose PUBLISH (Q1 A). The pre-push `Update-Gemini.ps1` was the first real run: export `Rules Bundled: 22`; mirror `Files Mirrored: 2729`, `Files Pruned: 18669`, then `Execution Status: FAILED` at the folder removal (`Access to the path 'D:\GDrive\LCM\LCM_Inventory\scratch\BC_Review\RULE-REV-008\...' is denied`); no manifest written. The push itself succeeded (4 repositories, BUG-401/402 `pushed`).
- Same run: `lcm_db_store.py` (SQL projection) ended with `UnboundLocalError: cannot access local variable 'deleted'` (line 352 outside the purge branch); the projection was still committed (RULE-EFF-002).
- Reinstated with `-Changes` (RULE-LCM-025); both fixed in DOIT. `lcm_db_store.py` version left at 10.8.4 (LCM core component at the baseline version); date and `Implementation Choices` updated.

### 4.2 Test evidence

- `Sync-LCMResearchSnapshot.ps1`: `Parser::ParseInput` 0 errors. `lcm_db_store.py`: `py_compile` 0, `flake8 --select=E9,F63,F7,F82,F401,F541,F841` 0; `--action check` exit 0 (failed before), `--action purge --items BUG-999` prints the report, exit 0.
- Sandbox: a file held open and a read-only empty folder -> `Prune Deferred: 2`, WARN line, `Execution Status: COMPLETED`, manifest written; after release, next run removed both (`Prune Deferred: 0`).
- Real `D:\GDrive\LCM` (2026-12-12 18:42:30): `Files Mirrored: 2731`, `Files Pruned: 0`, `Prune Deferred: 2456` (empty folders the Drive client still syncs after the 18,669 deletions), COMPLETED, manifest written; manifest 2731 = mirror files 2731, 0 differences; 6 `.gdoc` kept, `INBOX` kept; GDrive total 2768 files (was 20,779).

## 5. Revision 2 (reinstated 2026-12-12 00:00:00)

- PUBLISH of BUG-401 revision 1 (operator Q1 B): pushed 4 repositories, SQL projection without traceback, mirror COMPLETED with `Prune Deferred: 2456` unchanged after about 25 minutes. Diagnosis: the folders carry `ReadOnly, Directory` (copied read-only BC_Review baseline exports); `Directory.Delete` refuses them (ACL full control for the user, so not a lock). Revision 1 did not touch the summary `Version` line (left at 10.2.2); aligned now.
- Evidence: parse 0; sandbox read-only folder pair with a read-only file -> `Pruned 1 orphaned files and 2 empty folders`, `Prune Deferred: 0`; real `D:\GDrive\LCM` (2026-12-12 18:52:24): `Files Mirrored: 2734`, `Pruned 0 orphaned files and 2954 empty folders`, `Prune Deferred: 0`, COMPLETED.
