# Specification: BUG-437

Module: docs/Proposals/437_BUG-PUBLISH-lockstep-preflight-refuses-a-core-reposito/Specification BUG-437.md  
Purpose: BUG: PUBLISH lockstep preflight refuses a core repository whose remote the push would create  
Path: LCM_Inventory/docs/Proposals/437_BUG-PUBLISH-lockstep-preflight-refuses-a-core-reposito/Specification BUG-437.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-22 15:15:46

```yaml
CRP-ID: BUG-437
Title: BUG: PUBLISH lockstep preflight refuses a core repository whose remote the push would create
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 15:15:46
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator PUBLISH 2026-12-22 failed before any push: "PUSH lockstep preflight requires 'LCM_Supervision_Inventory' to have a Git remote." The new core repository (CRP-416) has 2 commits and no remote; Invoke-LCM_Push.ps1 marks such a repository NeedsRemote (CRP-406 revision 3: its private remote is created in step 4b right before its push), but Test-LCM_PushCohort (modules/LCM_PushEligibility.psm1) refuses every core repository without HasRemote and ignores NeedsRemote. Target: the lockstep preflight accepts a core repository marked NeedsRemote (remote created by the push itself); every other refusal stays.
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
