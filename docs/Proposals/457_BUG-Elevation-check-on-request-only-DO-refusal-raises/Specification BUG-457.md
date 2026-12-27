# Specification: BUG-457

Module: docs/Proposals/457_BUG-Elevation-check-on-request-only-DO-refusal-raises/Specification BUG-457.md  
Purpose: Elevation check on request only, DO refusal raises, link guard entry and message  
Path: LCM_Inventory/docs/Proposals/457_BUG-Elevation-check-on-request-only-DO-refusal-raises/Specification BUG-457.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 10:50:25

```yaml
CRP-ID: BUG-457
Title: Elevation check on request only, DO refusal raises, link guard entry and message
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 10:50:25
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-27: the elevation source check is not part of runtime procedures and has a name; a refused DO request
raises an error; the link guard entry and message are corrected. Review: this Specification and the Walkthrough.

## 2. Gate 0 Contract
### Target State
- `CheckElevation` runs the source check on request; the catalog build only exports the policy.
- Only calls count; `Invoke-MacriumMountWorker.ps1` lists `mount-macriumbrowsedialog`.
- `Invoke-LcmDaemonCommand` throws on `REFUSED` / `DENIED`.
- The link guard is complete and its alarm no longer says to stop (RULE-REV-015).

### Invariants and Exit Criteria
- `CheckElevation` reports no false finding; `lcm_junction_guard.py --check` is OK.

### Explicit Non-Goals
Deciding about the retired `Invoke-InteractiveDesktop.ps1` and the other real findings (operator decision).
