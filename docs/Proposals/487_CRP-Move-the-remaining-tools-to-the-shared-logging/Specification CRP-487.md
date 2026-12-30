# Specification: CRP-487

Module: docs/Proposals/487_CRP-Move-the-remaining-tools-to-the-shared-logging/Specification CRP-487.md  
Purpose: Move the remaining tools to the shared logging  
Path: LCM_Inventory/docs/Proposals/487_CRP-Move-the-remaining-tools-to-the-shared-logging/Specification CRP-487.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-30 09:18:07

```yaml
CRP-ID: CRP-487
Title: Move the remaining tools to the shared logging
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 09:18:07
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-485: about 90 local log function definitions, 53 of them Write-ToolLog, move group by group to LCM_Shared Logging.psm1; Python, Go and script logs outside PowerShell are not decided.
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
