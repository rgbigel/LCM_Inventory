# Specification: CRP-524

Module: docs/Proposals/524_CRP-Open-points-kept-from-the-review-table-of-CRP-517/Specification CRP-524.md  
Purpose: Open points kept from the review table of CRP-517  
Path: LCM_Inventory/docs/Proposals/524_CRP-Open-points-kept-from-the-review-table-of-CRP-517/Specification CRP-524.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-31 21:22:31

```yaml
CRP-ID: CRP-524
Title: Open points kept from the review table of CRP-517
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 21:22:31
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Kept (K) or operator tests still to do (T), rows of the CRP-517 table: 2 NextBootTray start at next logon (T); 3 BackgroundModifier tasks; 12 Mermaid display through IDE preview (T); 13 Beyond Compare Elsewhere then delete cmd\elsewhere.cmd (T); 14 DesktopBGInfo task; 15-22 of CRP-511, 514, 498; 23 foreign closing record. Found by row 1: URL handlers bootnow and setdefault and two FileMenu SaveClipboard entries point to scripts in the cmd folder that do not exist; help of Invoke-LcmProtocol and Remove-LcmShortName fails on mandatory parameters. New item because: the closer of CRP-517 carries K rows so none stays only in a completed item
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
