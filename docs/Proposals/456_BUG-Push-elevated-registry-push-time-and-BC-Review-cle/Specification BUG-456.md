# Specification: BUG-456

Module: docs/Proposals/456_BUG-Push-elevated-registry-push-time-and-BC-Review-cle/Specification BUG-456.md  
Purpose: Push: elevated registry push time and BC_Review cleanup while Beyond Compare runs  
Path: LCM_Inventory/docs/Proposals/456_BUG-Push-elevated-registry-push-time-and-BC-Review-cle/Specification BUG-456.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-27 10:08:16

```yaml
CRP-ID: BUG-456
Title: Push: elevated registry push time and BC_Review cleanup while Beyond Compare runs
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 10:08:16
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-27 00:00:00, two corrections to the publish run:
1. Beyond Compare does not need the `BC_Review` scratch folders; they are cleaned up also while it runs.
2. The push time write to `HKLM\SOFTWARE\LCM\MRPushTimeStamp` is authorized and goes through DO.

Review: this Specification and the Walkthrough (live test open).

## 2. Gate 0 Contract
### Target State
- The post-push cleanup removes all `BC_Review` folders; neither it nor the scratch cleanup skips them because Beyond Compare runs.
- `review-window.json` and, while a cohort is open, the cohort review folders stay.
- `Invoke-LCM_Push.ps1` writes the push time through DO with `Set-LcmMachineRegistry.ps1` and warns when DO reports a refusal or an error; no read-back (operator 2026-12-27 00:00:00).

### Invariants and Exit Criteria
- `tests/test_lcm_scratch_cleanup.py` passes.
- `tools.db`: `Invoke-LCM_Push.ps1` is eligible and lists `set-lcmmachineregistry` (RULE-ELEV-001), declared in header and `-h` (RULE-ELEV-007).
- Live: the next publish shows "Updated host telemetry" and no registry warning.

### Explicit Non-Goals
None beyond the default.
