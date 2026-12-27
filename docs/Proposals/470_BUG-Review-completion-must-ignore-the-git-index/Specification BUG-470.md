# Specification: BUG-470

Module: docs/Proposals/470_BUG-Review-completion-must-ignore-the-git-index/Specification BUG-470.md  
Purpose: Review completion must ignore the git index  
Path: LCM_Inventory/docs/Proposals/470_BUG-Review-completion-must-ignore-the-git-index/Specification BUG-470.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 17:12:27

```yaml
CRP-ID: BUG-470
Title: Review completion must ignore the git index
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 17:12:27
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
After a failed commit the staged deletions made the next accept fail (CRP-458 / 468). Operator 2026-12-27: staging is a git aspect to be ignored; the disk rules.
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
