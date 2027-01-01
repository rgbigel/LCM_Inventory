# Specification: BUG-538

Module: docs/Proposals/538_BUG-Implement-processes-hidden-lines-while-they-are-sh/Specification BUG-538.md  
Purpose: BUG: Implement processes hidden lines while they are shown  
Path: LCM_Inventory/docs/Proposals/538_BUG-Implement-processes-hidden-lines-while-they-are-sh/Specification BUG-538.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 15:15:11

```yaml
CRP-ID: BUG-538
Title: BUG: Implement processes hidden lines while they are shown
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 15:15:11
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
A hidden line was processed or not depending on a view switch; the hidden count now clears H. New item because: Operator 2027-01-01: dangerous behaviour of the completed CRP-537.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
A hidden line of a review table is never shown and never processed; the hidden count clears H on all lines.

### Invariants and Exit Criteria
Shown by test_lcm_review_page.

### Explicit Non-Goals
The marks P and B.
