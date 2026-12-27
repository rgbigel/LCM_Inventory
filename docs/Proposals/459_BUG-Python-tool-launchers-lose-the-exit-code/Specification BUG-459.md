# Specification: BUG-459

Module: docs/Proposals/459_BUG-Python-tool-launchers-lose-the-exit-code/Specification BUG-459.md  
Purpose: Python tool launchers lose the exit code  
Path: LCM_Inventory/docs/Proposals/459_BUG-Python-tool-launchers-lose-the-exit-code/Specification BUG-459.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 11:21:45

```yaml
CRP-ID: BUG-459
Title: Python tool launchers lose the exit code
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 11:21:45
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Test of CheckElevation 2026-12-27: the generated .cmd launcher of a Python tool ends with endlocal and no exit /b, so a caller sees exit code 0 (the check returns 3). Fix in the generator (tools/Update-ToolCatalog.ps1) and rebuild the launchers.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
A Python tool started by its name returns the exit code of the script.

### Invariants and Exit Criteria
`CheckElevation` returns 3 while it reports violations.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
