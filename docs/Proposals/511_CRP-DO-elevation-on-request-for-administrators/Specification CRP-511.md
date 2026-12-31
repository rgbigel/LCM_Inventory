# Specification: CRP-511

Module: docs/Proposals/511_CRP-DO-elevation-on-request-for-administrators/Specification CRP-511.md  
Purpose: DO elevation on request for administrators  
Path: LCM_Inventory/docs/Proposals/511_CRP-DO-elevation-on-request-for-administrators/Specification CRP-511.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-31 15:30:21

```yaml
CRP-ID: CRP-511
Title: DO elevation on request for administrators
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 15:30:21
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: if elevation is lacking but the user is an administrator, show an LCM dialog that states what the elevation is for and what DO will do, then the Windows elevation prompt (raised by a non-elevated helper: the daemon already runs elevated). Refused: the DO is aborted. Granted: ask the administrator whether to add the atom permission, change it under conditions, then run the elevated DO. Proposed conditions: desktop dialogs only (headless refused); description from the catalog, not the caller; no repeated prompting after a refusal; composite commands stay refused; permanent permission bound to the file content (hash). Changes RULE-ELEV-001.
- Review: this Specification; the Gate 0 Contract is written before `do`.
