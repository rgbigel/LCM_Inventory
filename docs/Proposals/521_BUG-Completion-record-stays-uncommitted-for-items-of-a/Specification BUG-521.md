# Specification: BUG-521

Module: docs/Proposals/521_BUG-Completion-record-stays-uncommitted-for-items-of-a/Specification BUG-521.md  
Purpose: Completion record stays uncommitted for items of another repository  
Path: LCM_Inventory/docs/Proposals/521_BUG-Completion-record-stays-uncommitted-for-items-of-a/Specification BUG-521.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Withdrawn  
Date: 2026-12-31 19:36:55

```yaml
CRP-ID: BUG-521
Title: Completion record stays uncommitted for items of another repository
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 19:36:55
Status: Withdrawn
Plan-State: withdrawn
Progress-State: deferred
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Found 2026-12-31 (CRP-514, BUG-520): tools/lcm_closing.py writes the completion record and the Specification status after the review commits; the bookkeeping commit covers LCM_Inventory only, so a bundle in another repository stays modified.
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
