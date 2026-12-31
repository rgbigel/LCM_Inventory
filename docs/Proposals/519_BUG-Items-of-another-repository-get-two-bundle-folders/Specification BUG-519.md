# Specification: BUG-519

Module: docs/Proposals/519_BUG-Items-of-another-repository-get-two-bundle-folders/Specification BUG-519.md  
Purpose: Items of another repository get two bundle folders and the written one is not the recorded one  
Path: LCM_Inventory/docs/Proposals/519_BUG-Items-of-another-repository-get-two-bundle-folders/Specification BUG-519.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 18:47:59

```yaml
CRP-ID: BUG-519
Title: Items of another repository get two bundle folders and the written one is not the recorded one
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 18:47:59
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Found 2026-12-31 (CRP-510, CRP-514): the ledger bundle_dir of an item with an origin repository outside LCM points into that repository (placeholder documents), while the documents were written and the closing section added in LCM_Inventory/docs/Proposals (tools/lcm_closing.py takes the first match). Fix: one bundle per item, the closing tool and writers use the recorded one; merge the duplicates of CRP-510 and CRP-514.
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
