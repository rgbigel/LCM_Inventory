# Specification: BUG-497

Module: docs/Proposals/497_BUG-Rules-release-actions-never-need-a-review-move-rip/Specification BUG-497.md  
Purpose: Rules: release actions never need a review; move ripe learned advice into the rules  
Path: LCM_Inventory/docs/Proposals/497_BUG-Rules-release-actions-never-need-a-review-move-rip/Specification BUG-497.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 13:20:17

```yaml
CRP-ID: BUG-497
Title: Rules: release actions never need a review; move ripe learned advice into the rules
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 13:20:17
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: (a) if there is learned advice that should be moved into rules, do it with a new BUG. (b) Release actions (like v11) do not ever need a review (RULE-REV-001 / RULE-REV-007). No entry of LEARNED_ADVICE.md carries [->rule] except RULE-LCM-009 pointer on the bundle-documents entry; each accepted entry is to be checked against the rules.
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
