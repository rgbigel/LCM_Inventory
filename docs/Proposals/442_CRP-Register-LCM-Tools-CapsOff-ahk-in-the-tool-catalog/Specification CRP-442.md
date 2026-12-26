# Specification: CRP-442

Module: docs/Proposals/442_CRP-Register-LCM-Tools-CapsOff-ahk-in-the-tool-catalog/Specification CRP-442.md  
Purpose: Register LCM_Tools CapsOff.ahk in the tool catalog store  
Path: LCM_Inventory/docs/Proposals/442_CRP-Register-LCM-Tools-CapsOff-ahk-in-the-tool-catalog/Specification CRP-442.md  
Authors: Rolf  
Version: 10.8  
Status: In Review  
Date: 2026-12-24 13:46:56

```yaml
CRP-ID: CRP-442
Title: Register LCM_Tools CapsOff.ahk in the tool catalog store
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-24 13:46:56
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-441: Update-ToolCatalog.ps1 scans only tools/automation/*.ahk, so the CapsOff.ahk metadata entry added by CRP-441 is never picked up and tools.db has no CapsOffAtom. Extend the scan or remove the unused entry.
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
