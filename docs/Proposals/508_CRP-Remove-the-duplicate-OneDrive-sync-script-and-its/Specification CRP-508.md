# Specification: CRP-508

Module: docs/Proposals/508_CRP-Remove-the-duplicate-OneDrive-sync-script-and-its/Specification CRP-508.md  
Purpose: Remove the duplicate OneDrive sync script and its launcher  
Path: LCM_Inventory/docs/Proposals/508_CRP-Remove-the-duplicate-OneDrive-sync-script-and-its/Specification CRP-508.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 11:32:39

```yaml
CRP-ID: CRP-508
Title: Remove the duplicate OneDrive sync script and its launcher
Scope: General_Tools
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 11:31:25
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: @Repair_Test-OneDriveSync.ps1 is byte-identical to @Repair_Diagnose-OneDriveSync.ps1; remove the Test copy and its launcher.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Only one copy of the OneDrive diagnose and repair script in General_Tools, with one launcher.

### Invariants and Exit Criteria
- The kept script is unchanged; the removed one was byte-identical.
- Operator 2026-12-31 (added): remove CmdAdm1.cmd and CmdRolf.cmd here and in D:\OneDrive\cmd\Dev; CmdAdm.cmd gets the launcher cmdadm.

- Operator 2026-12-31 (added): the duplicate tool covers subfolders and the repositories and shows the functional
  difference; nothing of its list is changed before the operator confirms.

### Explicit Non-Goals
- The older SystemConfiguration variant is not touched.
