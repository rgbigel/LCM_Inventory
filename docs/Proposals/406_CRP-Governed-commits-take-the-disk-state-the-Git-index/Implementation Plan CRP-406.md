# Implementation Plan: CRP-406 - Governed commits take the disk state; the Git index is never a state of its own

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Implementation Plan CRP-406.md
Purpose: Concrete changes per file for CRP-406.
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Implementation Plan CRP-406.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-13 16:59:24

---

| Repository | Path | Change |
|:---|:---|:---|
| LCM_Inventory | `modules/LcmReviewCompletionAtoms.psm1` | new atom `Get-LcmCommitPathSet` (committable = disk state plus index minus exclusions; stale = excluded non-administrative index leftovers) |
| LCM_Inventory | `tools/Submit-ReviewResult.ps1` | staging step uses the atom, stages the disk state itself, takes stale leftovers back out; `-StagedOnly` removed |
| LCM_Inventory | `tools/Complete-Review.ps1` | `-StagedOnly` removed (no staged-manifest repository filter, no pass-through) |
| LCM_Inventory | `tests/CommitPathSet.Tests.ps1` | new (5 tests incl. the 2026-12-13 deadlock) |
| LCM_Inventory | `docs/Implementation.md` | section 3.2 (commit content = disk state), atoms row || LCM_AI | `.vscode/Invoke-LcmTask.ps1` (new), `.vscode/tasks.json`, `.vscode/settings.json`, `docs/Implementation.md` | root-relative `.vscode` (Q2 A) |
| LCM_Inventory | `docs/Proposals/253_*`, `371_*` Specifications | operator remark and Q1 B recorded |
