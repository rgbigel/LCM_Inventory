# Specification: CRP-522

Module: docs/Proposals/522_CRP-Fix-completion-problems-inside-the-running-item-in/Specification CRP-522.md  
Purpose: Fix completion problems inside the running item instead of opening new items  
Path: LCM_Inventory/docs/Proposals/522_CRP-Fix-completion-problems-inside-the-running-item-in/Specification CRP-522.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 19:39:14

```yaml
CRP-ID: CRP-522
Title: Fix completion problems inside the running item instead of opening new items
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 19:39:14
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: while cleaning up errors, or when an item cannot be completed, new BUGs and CRPs must be avoided where possible; they inflate the CM work and scramble the design and changes needed to reach the item goal. RULE-LCM-010 already says a bug found in unfinished work joins the running or a recent item of the same goal, but nothing enforces it: decide how the tools support it (for example a reopen of a just completed item, or a required reason for a new item during a completion). Includes the fault recorded as BUG-521: the completion record stays uncommitted for items whose documents are in another repository (tools/lcm_closing.py writes after the review commits).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Faults met while completing do not leave uncommitted records and do not multiply items.

### Invariants and Exit Criteria
The completion record of an item in another repository is committed by the completion; an AI-authored item needs a stated
reason and is refused without it; items the operator creates are unaffected; tests for both.

### Explicit Non-Goals
Merging or closing existing items; other completion steps.
