# Specification: BUG-432

Module: docs/Proposals/432_BUG-BCR-refreshes-an-open-review-window-that-compares/Specification BUG-432.md  
Purpose: BUG: BCR refreshes an open review window that compares an older baseline  
Path: LCM_Inventory/docs/Proposals/432_BUG-BCR-refreshes-an-open-review-window-that-compares/Specification BUG-432.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-22 13:44:27

```yaml
CRP-ID: BUG-432
Title: BUG: BCR refreshes an open review window that compares an older baseline
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:27
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 (BUG-429 review): bcr_baselines.json names the newest baseline on G: (identity 2026-12-21 14:29:52), but BCR for BUG-429 refreshed the review window opened yesterday against F: (identity 2026-12-20 16:15:12), so the review compared the older baseline. RULE-REV-012: without a pin the newest completed image is the baseline; a refresh is only for the same review (same compare roots). Target: an open window whose baseline is not the one BCR resolves is not refreshed; BCR opens the review against the resolved baseline (the old window is left to the operator, never closed by the tool).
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
