# Specification: CRP-441

Module: docs/Proposals/441_CRP-Register-CapsOff-AutoHotkey-script-in-LCM-Tools/Specification CRP-441.md  
Purpose: Register CapsOff AutoHotkey script in LCM_Tools  
Path: LCM_Inventory/docs/Proposals/441_CRP-Register-CapsOff-AutoHotkey-script-in-LCM-Tools/Specification CRP-441.md  
Authors: Rolf  
Version: 10.8  
Status: In Review  
Date: 2026-12-24 13:17:34

```yaml
CRP-ID: CRP-441
Title: Register CapsOff AutoHotkey script in LCM_Tools
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-24 13:17:34
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Add D:\Tools\CapsOff\CapsOff.ahk (AutoHotkey v2, forces Caps Lock off via SetCapsLockState AlwaysOff plus 500 ms timer; autostart via Startup shortcut) as a standalone tool of LCM_Tools: script under LCM_Tools/tools/AHK, tripartite docs entry in Implementation.md constituent manifest, catalog entry in LCM_Inventory tool catalog, syntax check of the v2 header. Gate 1: no source change until approved.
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
