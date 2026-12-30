# Specification: CRP-493

Module: docs/Proposals/493_CRP-Shared-install-function-nothing-to-install-with-LC/Specification CRP-493.md  
Purpose: Shared install function: nothing to install with LCM, standalone DoT package without  
Path: LCM_Inventory/docs/Proposals/493_CRP-Shared-install-function-nothing-to-install-with-LC/Specification CRP-493.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Completed  
Date: 2026-12-30 12:27:28

```yaml
CRP-ID: CRP-493
Title: Shared install function: nothing to install with LCM, standalone DoT package without
Scope: LCM_Shared
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 12:27:28
Status: Completed
Plan-State: completed
Progress-State: completed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30, in this sequence: (2) LCM present: an installer installs nothing; it checks the tool trampoline in DoT and that DoT is in the machine path. (1) LCM absent: a generated standalone package in <OneDrive>\DoT (tool, modules, own launcher that elevates through UAC). One shared function in LCM_Shared; VolumeInventory is the first user; (1) is tested under J:\Archiv-CMD\DoT.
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
