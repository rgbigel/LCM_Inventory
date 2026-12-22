# Specification: CRP-431

Module: docs/Proposals/431_CRP-Retire-the-PowerShell-daemon-and-the-retired-dispa/Specification CRP-431.md  
Purpose: Retire the PowerShell daemon and the retired dispatch scripts  
Path: LCM_Inventory/docs/Proposals/431_CRP-Retire-the-PowerShell-daemon-and-the-retired-dispa/Specification CRP-431.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-22 13:44:24

```yaml
CRP-ID: CRP-431
Title: Retire the PowerShell daemon and the retired dispatch scripts
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:24
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 (BUG-429 review): no dead meat. The DO daemon (do.exe) is the running daemon; still present: tools/LcmDesktopDaemon.ps1 and modules/LcmDaemon/ (started by the logon task only when do.exe is missing; called by Register-LcmDesktopDaemon.ps1 -Status/-Stop and Show-LcmDaemon.ps1), tools/Invoke-InteractiveDesktop.ps1 and tools/Invoke-PrivilegedTool.ps1 (retired by RULE-ELEV-006, still catalogued, Invoke-InteractiveDesktop at admin level 3 and called by 7 tools per the elevation policy violations). src/do/legacy_routes.go is not transient: it serves routes the pages use (/set_priority, /query_all_short_names, /print, /abort, /sync_json); its name ("legacy") is misleading. Target: callers migrated to the DO daemon, the retired scripts and the PowerShell daemon removed, legacy_routes.go renamed after its content. Relates to CRP-343 T5 ("carefully kill legacy").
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
