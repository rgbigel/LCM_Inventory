# Specification: BUG-471

Module: docs/Proposals/471_BUG-A-second-review-cohort-cannot-be-created-state-ina/Specification BUG-471.md  
Purpose: A second review cohort cannot be created: state inactive is refused by the database  
Path: LCM_Inventory/docs/Proposals/471_BUG-A-second-review-cohort-cannot-be-created-state-ina/Specification BUG-471.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 17:19:56

```yaml
CRP-ID: BUG-471
Title: A second review cohort cannot be created: state inactive is refused by the database
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 17:19:56
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Found by CRP-423: Set-LcmReviewCohort create sets state inactive when a cohort is open; review_cohorts.state allows open, held, closed. Status Control previews the same state. Requirements also say reopening closes the open cohort; the code refuses instead.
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
