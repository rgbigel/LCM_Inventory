# Specification: BUG-460

Module: docs/Proposals/460_BUG-Post-checkout-hydration-overwrites-newer-SQLite-da/Specification BUG-460.md  
Purpose: Post-checkout hydration overwrites newer SQLite databases  
Path: LCM_Inventory/docs/Proposals/460_BUG-Post-checkout-hydration-overwrites-newer-SQLite-da/Specification BUG-460.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Progress  
Date: 2026-12-27 11:43:33

```yaml
CRP-ID: BUG-460
Title: Post-checkout hydration overwrites newer SQLite databases
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 11:43:33
Status: In Progress
Plan-State: in_progress
Progress-State: in_progress
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Incident 2026-12-27: a git checkout of two data files ran lcm_hydrate (.githooks/lcm-hook-lib.sh), which rebuilt proposals.db and tools.db from the 11:30 SQL exports over newer databases (three pushed transitions, the CRP-373 start and a catalog entry were lost and restored by hand; tool usage counts stayed lost). hydrate decides from diff HEAD@{1} HEAD, also for a file-only checkout where HEAD did not move. The disk is the source of truth (RULE-REV-015): a hook must not overwrite a newer database.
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
