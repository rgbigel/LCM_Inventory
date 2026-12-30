# Specification: CRP-504

Module: docs/Proposals/504_CRP-Tool-Explorer-remove-dead-actions-restore-adapted/Specification CRP-504.md  
Purpose: Tool Explorer: remove dead actions, restore adapted later  
Path: LCM_Inventory/docs/Proposals/504_CRP-Tool-Explorer-remove-dead-actions-restore-adapted/Specification CRP-504.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-30 19:11:17

```yaml
CRP-ID: CRP-504
Title: Tool Explorer: remove dead actions, restore adapted later
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 19:11:17
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30 (split from CRP-428): Rename, Delete short name, Archive, Cleanup and Add option are offered by the Tool Explorer but not implemented by the DO daemon (501). Remove them from the page; restoring them, adapted to the current layout, is a later option: the old implementation is kept in the bundle folder reference/. Carried open items of CRP-428: staged edits live only in one browser (localStorage); tools/Show-ToolIndex.ps1 calls the missing file tools/Show-Tools.ps1.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.

## Open Items

1. Catalog build precedence: a stored value is replaced at the next sync where the code dictionary or the override file
   names it (from CRP-428 item 6).
2. `tools/Show-ToolIndex.ps1` calls the missing file `tools/Show-Tools.ps1` (from CRP-428 item 8).
3. Staged Tool Explorer edits live in one browser only (from CRP-428 item 10).
4. Remove the five unimplemented actions from the page; restoring them adapted is a later option, old versions in
   `reference/` (from CRP-428 item 11).
