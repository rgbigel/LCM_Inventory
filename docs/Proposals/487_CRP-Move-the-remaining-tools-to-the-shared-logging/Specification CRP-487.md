# Specification: CRP-487

Module: docs/Proposals/487_CRP-Move-the-remaining-tools-to-the-shared-logging/Specification CRP-487.md  
Purpose: Move the remaining tools to the shared logging  
Path: LCM_Inventory/docs/Proposals/487_CRP-Move-the-remaining-tools-to-the-shared-logging/Specification CRP-487.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 19:46:40

```yaml
CRP-ID: CRP-487
Title: Move the remaining tools to the shared logging
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 09:18:07
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-485: about 90 local log function definitions, 53 of them Write-ToolLog, move group by group to LCM_Shared Logging.psm1; Python, Go and script logs outside PowerShell are not decided.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Contract accepted by the operator 2026-12-30 (one group first). The PowerShell tools with own log code log through
`LCM_Shared/Modules/Logging.psm1` and have no local log function.

### Invariants and Exit Criteria
- Console output and log file location are unchanged.
- Every changed script parses; a sample run of each group writes its log.
- The operator checks group one before the others follow; the riskier tools (push, GoodNight, proposal actions,
  review result) come last.

### Explicit Non-Goals
- Python, Go and command files.
