# Specification: BUG-502

Module: docs/Proposals/502_BUG-do-a-timeout-pauses-and-asks-the-operator-a-timed/Specification BUG-502.md  
Purpose: do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes  
Path: LCM_Inventory/docs/Proposals/502_BUG-do-a-timeout-pauses-and-asks-the-operator-a-timed/Specification BUG-502.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 18:52:01

```yaml
CRP-ID: BUG-502
Title: do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 15:39:34
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from BUG-496: when a sync command runs longer than -timeout, the daemon kills only its direct child; a grandchild keeps running and holds the answer back. Operator 2026-12-30 (general preference): on a timeout the wait is not stopped immediately; it pauses until the operator decides to wait no longer. Stopping then ends the whole process tree.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
A `-sync` call past its timeout keeps running until the operator says stop (desktop dialog, operator choice A 2026-12-30). Stop ends the whole process tree.

### Invariants and Exit Criteria
- No answer, No or Cancel keeps the command running; the dialog closes when the command ends.
- Without a desktop (session 0) the tree is ended at the timeout.
- Internal runs of the daemon and asynchronous dispatches are unchanged.
- go vet and go test pass.

### Explicit Non-Goals
- No job numbers or wait/stop commands; no console prompt.
