# Specification: BUG-502

Module: docs/Proposals/502_BUG-do-a-timeout-pauses-and-asks-the-operator-a-timed/Specification BUG-502.md  
Purpose: do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes  
Path: LCM_Inventory/docs/Proposals/502_BUG-do-a-timeout-pauses-and-asks-the-operator-a-timed/Specification BUG-502.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-30 15:39:34

```yaml
CRP-ID: BUG-502
Title: do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 15:39:34
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from BUG-496: when a sync command runs longer than -timeout, the daemon kills only its direct child; a grandchild keeps running and holds the answer back. Operator 2026-12-30 (general preference): on a timeout the wait is not stopped immediately; it pauses until the operator decides to wait no longer. Stopping then ends the whole process tree.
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
