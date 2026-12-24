# Specification: BUG-447

Module: docs/Proposals/447_BUG-Readiness-Check-Walks-Scratch-Before-Filtering-It/Specification BUG-447.md  
Purpose: Readiness Check Walks Scratch Before Filtering It  
Path: LCM_Inventory/docs/Proposals/447_BUG-Readiness-Check-Walks-Scratch-Before-Filtering-It/Specification BUG-447.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-24 16:33:52

```yaml
CRP-ID: BUG-447
Title: Readiness Check Walks Scratch Before Filtering It
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-24 16:33:52
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Publish of 2026-12-24 took 293 s for minimal changes; Test-GeneralReadiness.ps1 gates 2 and 3 list the whole repository recursively (about 71 s per listing, 49.9k files, 45k of them old Claude temp files in scratch) and only then drop scratch. Fix: list the files once and never enter excluded folders or links.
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
