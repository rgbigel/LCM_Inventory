# Specification: BUG-467

Module: docs/Proposals/467_BUG-Forward-state-transitions-do-not-require-the-readi/Specification BUG-467.md  
Purpose: Forward state transitions must require the readiness checks  
Path: LCM_Inventory/docs/Proposals/467_BUG-Forward-state-transitions-do-not-require-the-readi/Specification BUG-467.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 16:38:48

```yaml
CRP-ID: BUG-467
Title: Forward state transitions must require the readiness checks
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 16:38:48
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
verify / proceed moved items with nothing built (BUG-460, Hub test) and without documentation; only completion checked. Operator 2026-12-27: all forward state transitions (accept, doit, complete) require the rules checked, including documentation.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Every forward transition (do, verify, review, accept) requires the rules checked, including the documentation.

### Invariants and Exit Criteria
An item that is not ready is refused with the reasons and nothing changes; all entry points use one check.

### Explicit Non-Goals
push keeps its own full checks; returning from held is no forward transition.
