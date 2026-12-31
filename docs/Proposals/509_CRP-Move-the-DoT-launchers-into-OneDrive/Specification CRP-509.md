# Specification: CRP-509

Module: docs/Proposals/509_CRP-Move-the-DoT-launchers-into-OneDrive/Specification CRP-509.md  
Purpose: Move the DoT launchers into OneDrive  
Path: LCM_Inventory/docs/Proposals/509_CRP-Move-the-DoT-launchers-into-OneDrive/Specification CRP-509.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-31 12:19:49

```yaml
CRP-ID: CRP-509
Title: Move the DoT launchers into OneDrive
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 12:19:49
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31, to be considered later: move LCM_Inventory\DoT into D:\OneDrive. To weigh: the launchers call their scripts relative to their own folder (%~dp0..\..), the folder is on the machine PATH, and other PCs using the same OneDrive have no Git_Repositories.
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
