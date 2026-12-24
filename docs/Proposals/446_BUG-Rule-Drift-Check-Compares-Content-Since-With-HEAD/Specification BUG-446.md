# Specification: BUG-446

Module: docs/Proposals/446_BUG-Rule-Drift-Check-Compares-Content-Since-With-HEAD/Specification BUG-446.md  
Purpose: Rule Drift Check Compares Content-Since With HEAD  
Path: LCM_Inventory/docs/Proposals/446_BUG-Rule-Drift-Check-Compares-Content-Since-With-HEAD/Specification BUG-446.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-24 14:58:19

```yaml
CRP-ID: BUG-446
Title: Rule Drift Check Compares Content-Since With HEAD
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-24 14:58:19
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
lcm_rule_drift.py takes HEAD as the reference for Content-Since; a checkpoint commit that carries unreviewed rule text (pre-push sync da59f08, CRP-445) makes the check refuse the correct Content-Since 10.8.11. Fix: the reference is the accepted state of the previous version (oldest revision carrying it; a version raise marks an acceptance), not HEAD (RULE-REV-015).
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
