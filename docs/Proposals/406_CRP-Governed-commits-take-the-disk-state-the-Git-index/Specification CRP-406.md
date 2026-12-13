# Specification: CRP-406

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Specification CRP-406.md  
Purpose: Governed commits take the disk state; the Git index is never a state of its own  
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Specification CRP-406.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-13 16:53:07

```yaml
CRP-ID: CRP-406
Title: Governed commits take the disk state; the Git index is never a state of its own
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-13 16:53:07
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-13 (during CRP-405 COMPLETE): LCM looks only at the disk, never at Git internals; Git should consider everything on disk automatically as staged. Evidence: a failed COMPLETE left 103 paths staged in LCM_AI; the rerun refused ("no committable RHS worktree changes") until the index was reset by hand.
- Review: this Specification only (Plan and Walkthrough follow after Gate 1).

## 2. Gate 0 Contract
### Target State
- A governed commit (COMPLETE / `Submit-ReviewResult.ps1`) always commits the disk state of the repository: right before the commit it stages every committable path from disk itself (changed, new and deleted files, minus BCR-excluded paths and junction-guarded paths); whatever the Git index held before (leftovers of a failed attempt, manual `git add`) has no effect.
- A failed attempt leaves nothing that blocks the next attempt; reruns need no index repair.
- The operator and the AI hosts never handle the index; "staged" is not an LCM concept.

### Invariants and Exit Criteria
- Rerun after a failed COMPLETE with a partly staged index commits the same disk state as a clean run (test).
- Deletions on disk are committed as deletions; junctioned paths and administrative exclusions keep their current treatment.
- `-StagedOnly` (BUG-399) resolved per Q1.

### Explicit Non-Goals
- No change to the review (BCR compares disk against the Macrium baseline, already disk-based); no change to push.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Gate 1 Decisions (operator 2026-12-13: "Q1 A, doit 406. that flag -stagedonly is the root of the problem.")
- Q1 = A (retired). Question was: `-StagedOnly` (BUG-399) commits a deliberately staged subset of a repository. A) retire it (the disk state is always committed whole); B) keep it as the only, explicit exception.
- Operator 2026-12-13: Git deadlocks met while completing an item are fixed inside that item; no new CRP is started for them (CRP-406 itself stays, as decided).
- Scope addition (operator 2026-12-13 during Gate 2, Q2 A, with CRP-371 and the CRP-253 sandbox in mind): `.vscode` text references made root-relative before COMPLETE - `settings.json` paths use `${workspaceFolder}` (dead `SharedModules` search path removed), tasks name tools only through the new launcher `.vscode/Invoke-LcmTask.ps1` (one git-root lookup, no `LCM_Inventory` path in `tasks.json`), readiness pick list = the 11 repositories with `tools/Test-RepoReadiness.ps1`. Q1 B (junctions stay, the sandbox tool redirects them) recorded in CRP-253.
