# Implementation Plan: BUG-401 - Google Drive mirror diverges from the workspace after GoodNight

Module: docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Implementation Plan BUG-401.md  
Purpose: Concrete changes per file for BUG-401 and their Gate 0 traceability.  
Path: LCM_Inventory/docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Implementation Plan BUG-401.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-12 18:52:24

---

| File | Change | Serves (Specification section 2) |
|:---|:---|:---|
| `LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1` (10.2.1 -> 10.2.2) | Records every written copy in a set; after mirroring, deletes target files named `<name>.<ext>.txt` (mirrored extensions) that are not in the set, then empty folders (deepest first, no reparse points); `INBOX\` protected; prune skipped below 100 mirrored files; summary and manifest report pruned files. | Target 1; invariants 1-2 |
| same | Scope adds `LCM_Shared`, `LCM_Tools`; extensions add `.psd1`, `.py`, `.go`, `.cmd`, `.bat`, `.sql`, `.html`, `.js`, `.css`, `.toml`; excludes add `\scratch\`, `\data\artifacts\` (git-ignored). Help title version aligned (10.0.1 -> 10.2.2). | Target 2 |
| `LCM_Inventory/tools/Export-LCMRules.ps1` (10.2.1 -> 10.2.2) | Section list adds `GoalFirstDesignPolicy.md`, `AnalysisGovernancePolicy.md`, `DecisionCascadeGovernancePolicy.md`, `GoRules.md`, `DisplayStandardsPolicy.md`; completeness guard appends any unlisted `*.md` in section 5 with WARN; header shows `LCM Baseline: <version.json> | Exporter: <version>`; `$scriptVersion` aligned (10.0.0 -> 10.2.2); help text no longer says "16". | Target 3; invariant 3 |

Revision 1 (2026-12-12 00:00:00):

| File | Change | Serves |
|:---|:---|:---|
| `LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1` (10.2.2 -> 10.2.3) | File and folder deletion in try/catch; refused items counted as `Prune Deferred` (WARN, summary line), the run continues and writes the manifest. | Invariant: refused deletion never fails the run |
| `LCM_Inventory/tools/lcm_db_store.py` | `[PURGE]` report indented into the purge branch. | Pre-push SQL projection runs clean |

Revision 2 (2026-12-12): `Sync-LCMResearchSnapshot.ps1` (10.2.3 -> 10.2.4) clears `ReadOnly` on a mirror-owned file or folder before deleting it; summary and help version aligned (10.2.2 -> 10.2.4). Serves: invariant "refused deletion never fails the run" and target 1 (no permanent leftovers).

Order: edit, parse gate, sandbox tests (mirror and export), Walkthrough evidence, Gate 2 BCR, operator live run on the real Drive.
