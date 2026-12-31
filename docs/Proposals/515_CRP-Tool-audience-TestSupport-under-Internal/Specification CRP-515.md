# Specification: CRP-515

Module: docs/Proposals/515_CRP-Tool-audience-TestSupport-under-Internal/Specification CRP-515.md  
Purpose: Tool audience TestSupport under Internal  
Path: LCM_Inventory/docs/Proposals/515_CRP-Tool-audience-TestSupport-under-Internal/Specification CRP-515.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 17:09:46

```yaml
CRP-ID: CRP-515
Title: Tool audience TestSupport under Internal
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 17:09:46
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: add the audience 'TestSupport' under 'Internal', to distinguish check programs run by gates and completion, hidden like Internal. Assignment by who runs the tool, not by the Test- name: user-run checks (TestOneDriveSync, TestUserProfileHealth, TestMacriumBaseline) stay visible; gate steps (TestRepoReadiness, TestReviewCommitGate, TestGuardrail) become TestSupport. To check: repair-era checks still needed (Test-RealRepoProposalCleanup); Test-OneDriveSync.ps1 exists in OneDriveMaintenance and SystemConfiguration (not compared).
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
