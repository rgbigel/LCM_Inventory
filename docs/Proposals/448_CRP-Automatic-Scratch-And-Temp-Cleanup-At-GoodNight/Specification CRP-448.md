# Specification: CRP-448

Module: docs/Proposals/448_CRP-Automatic-Scratch-And-Temp-Cleanup-At-GoodNight/Specification CRP-448.md  
Purpose: Automatic Scratch And Temp Cleanup At GoodNight  
Path: LCM_Inventory/docs/Proposals/448_CRP-Automatic-Scratch-And-Temp-Cleanup-At-GoodNight/Specification CRP-448.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-24 16:42:32

```yaml
CRP-ID: CRP-448
Title: Automatic Scratch And Temp Cleanup At GoodNight
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-24 16:42:32
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-24: maintenance never enters scratch subfolders, so temp session folders (scratch/claude), old build output and code files stay forever; cleanup should run automatically, at least before GoodNight (proposed: remove by age, e.g. 7 days; backup copies are temporary and go after a push). Deleted with a removed temporary item: other temporary items inside `scratch` and links that only it used. Inventory administration data (ledger, tool catalog, inventory, review receipts, logs, SQL projections) is never deleted or changed by the cleanup.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- GoodNight removes temporary items of `LCM_Inventory/scratch` older than 7 days (`tools/lcm_scratch_cleanup.py`).
- Deleted with a removed temporary item: other temporary items inside `scratch` and links that only it used.
  Inventory administration data (ledger, tool catalog, inventory, review receipts, logs, SQL projections) is never
  deleted or changed by the cleanup. An item with another user stays.
- Nothing an unfinished proposal refers to is removed (operator 2026-12-24 00:00:00); superseded and withdrawn proposals
  protect nothing.
- Backup copies are temporary: removed after a push; scratch items of a pushed proposal are removed at once
  (operator 2026-12-24 00:00:00).
- Every cohort review folder stays while any cohort is open (operator 2026-12-25 00:00:00).

### Invariants and Exit Criteria
- Nothing outside `scratch` is removed; used items stay; without `--apply` nothing changes.
- Unit tests pass; the dry run list is in the Walkthrough for the review.

### Explicit Non-Goals
- No cleanup of data, logs, the user profile or other repositories' scratch folders (e.g. HaSSD06).

## Findings For Design (2026-12-24 00:00:00)

- A scratch file can have a user outside scratch: the scheduled task `HaSSD06_BLE_Supervision` is registered to run `HaSSD06/scratch/verify_ble_stability.py`; that file is missing on disk (checked 2026-12-24 00:00:00, last result 2). The cleanup must treat scratch files with such a user as in use.
- Deletion of `scratch/claude/from-C-20261222` (2026-12-24 00:00:00): no link, git worktree, scheduled task or database path refers to it; the remaining mentions are history texts (CRP-436, BUG-447).
