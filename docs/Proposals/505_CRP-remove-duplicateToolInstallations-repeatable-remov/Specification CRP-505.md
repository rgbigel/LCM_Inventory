# Specification: CRP-505

Module: docs/Proposals/505_CRP-remove-duplicateToolInstallations-repeatable-remov/Specification CRP-505.md  
Purpose: remove-duplicateToolInstallations: repeatable removal of duplicate commands in the cmd folder  
Path: LCM_Inventory/docs/Proposals/505_CRP-remove-duplicateToolInstallations-repeatable-remov/Specification CRP-505.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 19:30:37

```yaml
CRP-ID: CRP-505
Title: remove-duplicateToolInstallations: repeatable removal of duplicate commands in the cmd folder
Scope: General_Tools
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 19:30:06
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: a General_Tools tool named remove-duplicateToolInstallations that does the CRP-501 check repeatably: list commands in D:\OneDrive\cmd that LCM knows by name or alias and whose copy is not newer than the LCM one; remove only what the operator confirms, individually, to the Recycle Bin.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The CRP-501 check is repeatable as the tool `remove-duplicateToolInstallations`.

### Invariants and Exit Criteria
- A duplicate matches an LCM command name or alias and is not newer than the LCM file.
- Nothing is removed without confirmation; removals go to the Recycle Bin; called files stay.

### Explicit Non-Goals
- No schedule; no import of folder-only commands.
