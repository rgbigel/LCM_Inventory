# Specification: CRP-458

Module: docs/Proposals/458_CRP-Move-the-callers-of-Invoke-InteractiveDesktop-ps1/Specification CRP-458.md  
Purpose: Move the callers of Invoke-InteractiveDesktop.ps1 to do.exe and delete the script  
Path: LCM_Inventory/docs/Proposals/458_CRP-Move-the-callers-of-Invoke-InteractiveDesktop-ps1/Specification CRP-458.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 11:07:38

```yaml
CRP-ID: CRP-458
Title: Move the callers of Invoke-InteractiveDesktop.ps1 to do.exe and delete the script
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 11:07:38
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
`do.exe` replaces the old desktop launcher and the PowerShell daemon (CRP-320), but their callers were never moved.
Review: this Specification.

## 2. Gate 0 Contract
### Target State
- No caller of `Invoke-InteractiveDesktop.ps1`: `Show-Actions`, `Show-LastLog`, `Invoke-LcmProtocol` (passes
  `-Elevated`), `Invoke-CompactBCompareReview`, `Show-CmdFolderAnalysis`, `Invoke-PrivilegedTool` (retired itself),
  `modules/LcmStandardDisplay.psm1`, HaSSD06_Inventory `Build-HaInventoryViewer` / `Show-HaInventoryApp`.
- No caller of `LcmDesktopDaemon.ps1` / `Register-LcmDesktopDaemon.ps1` (`Invoke-LcmAction`, `Show-LcmDaemon`, and any
  further caller found).
- The scripts, their trampolines, intents and permissions are removed; RULE-ELEV-006 / RULE-DSP-008 are then true.

### Invariants and Exit Criteria
- Every moved caller still opens its window (live test per caller); `CheckElevation` reports no finding for these
  scripts.

### Explicit Non-Goals
None beyond the default.
