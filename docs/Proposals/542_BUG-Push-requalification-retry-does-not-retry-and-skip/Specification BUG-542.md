# Specification: BUG-542

Module: docs/Proposals/542_BUG-Push-requalification-retry-does-not-retry-and-skip/Specification BUG-542.md  
Purpose: Push requalification: retry does not retry and skipped failures are recorded as PASS  
Path: LCM_Inventory/docs/Proposals/542_BUG-Push-requalification-retry-does-not-retry-and-skip/Specification BUG-542.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: Suggested  
Date: 2027-01-01 20:19:29

```yaml
CRP-ID: BUG-542
Title: Push requalification: retry does not retry and skipped failures are recorded as PASS
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 20:19:29
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Faults in LCM_Inventory/modules/LcmPushRequalification.psm1 (RULE-DEC-005), used by Invoke-LCM_Push.ps1 and Invoke-LcmPushRequalification.ps1. Found by reading the code on 2027-01-01, not reproduced by a run.
1. Invoke-RemediationStep: "Retry" returns retried_ok without running the failed step again.
2. Steps 2 and 3 print PASSED and record Status PASS in the audit receipt after a failure was skipped.
3. Step 2 checks only changed *.ps1/*.psm1/*.psd1 files, and checks encoding only for a byte-order mark. New item because: Fault in the publish pipeline, no open item has this goal (CRP-516 is tool cleanup); operator asked to record it (2027-01-01).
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
