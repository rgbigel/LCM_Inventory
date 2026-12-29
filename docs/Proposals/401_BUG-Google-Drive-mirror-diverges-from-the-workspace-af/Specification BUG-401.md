# Specification: BUG-401

Module: docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Specification BUG-401.md  
Purpose: Google Drive mirror diverges from the workspace after GoodNight  
Path: LCM_Inventory/docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Specification BUG-401.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-12 18:52:24

```yaml
CRP-ID: BUG-401
Title: Google Drive mirror diverges from the workspace after GoodNight
Scope: LCM_Inventory
Affected-Repos: [LCM_Inventory, LCM_Tools]
Severity: Medium
Root-Cause: The mirror copies only and never deletes; its scope and extension lists and the rule export list were hard-coded and fell behind the workspace.
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-12 17:58:12
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-12 00:00:00 (Q1 A): the Google Drive mirror `D:\GDrive\LCM` must equal the workspace after every GoodNight; it does not.

Causes (measured 2026-12-12 00:00:00, before the fix):

1. `LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1` copies only and never deletes: 18,483 of 20,779 GDrive files (89 %) have no source (17,231 of them old `LCM_Inventory\scratch` copies).
2. Scope limited to root files, `.agents`, `docs`, `LCM_Inventory`, `LCM_Supervision`, `LCM_AI`; `LCM_Shared` and `LCM_Tools` missing.
3. Extension filter skips the code types in use (`.py`, `.go`, `.cmd`, `.bat`, `.psd1`, `.sql`, `.html`, `.js`, `.css`).
4. `LCM_Inventory/tools/Export-LCMRules.ps1` hard-codes 16 of 21 rule files and prints `Version: 10.0.0`; RULE-LCM-013 requires all 21.

GoodMorning does not touch the mirror; GoodNight (and PUSH) run it through `Update-Gemini.ps1`.

Revision 1 (reinstated 2026-12-12 00:00:00 after the PUBLISH of 18:37, which was the first real run): the empty-folder removal threw `Access denied` on a Google Drive folder still being synced and ended the run FAILED before `MANIFEST.txt`; deletion becomes best-effort (counted, WARN, retried next run). In the same pre-push run `LCM_Inventory/tools/lcm_db_store.py` ended its dump with `UnboundLocalError` (the `[PURGE]` print sat outside the purge branch); fixed here as well (same pre-push pipeline, no new ticket).

## 2. Gate 0 Contract

### Target State

After every `Update-Gemini.ps1` run (GoodNight, PUSH, `updategemini`):

1. The set of mirror copies in `D:\GDrive\LCM` (`<path>.<ext>.txt` for a mirrored extension) equals the set of in-scope source files, 1:1, with current content.
2. Scope = root files, `.agents`, `docs` and the five governed LCM repositories (`LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Tools`); git-ignored transient folders `scratch\` and `data\artifacts\` excluded, as are logs, `.git`, `.venv`, `node_modules`, `.vscode`.
3. `LCM_Rules_Gemini_Export.md` contains every canonical rule file in `LCM_AI/.agents/rules/` and states the LCM baseline from `LCM_AI/.agents/version.json`.

### Invariants and Exit Criteria

- Files the mirror does not write are never deleted: `INBOX\`, Gemini `.gdoc` files, single-extension exports (`LCM_Rules.txt`, `LCM_Rules_Gemini_Export.md`/`.txt`, `tool_catalog.json`/`.txt`, `MANIFEST.txt`), any other foreign file.
- A run that mirrors fewer than 100 files does not prune (protection against a wrong `-SourceRoot`).
- A file or folder the Drive client refuses to delete never fails the run; it is reported and retried (revision 1).
- A read-only mirror-owned file or folder is still deleted (ReadOnly cleared first; revision 2).
- A rule file added later is exported even if nobody updates the exporter's section list (WARN).
- Exit: sandbox tests show prune of orphans only, a second run prunes nothing, target set equals manifest; export holds 21/21 rule files; both scripts parse with zero errors.
- Gate 2 live test (operator): one real `updategemini` run; it deletes about 18,500 orphaned copies from Google Drive (recoverable from the Drive trash for 30 days).

### Explicit Non-Goals

- Repositories outside the five governed LCM repos are not mirrored (decided by Claude; operator may widen at Gate 2).
- No change to `Sync-GeminiInbox.ps1`, the `.gemini` baseline step, or the GoodNight/PUSH call chain.
- No rewrite to Python (language direction applies to new work; this is a defect fix).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.
