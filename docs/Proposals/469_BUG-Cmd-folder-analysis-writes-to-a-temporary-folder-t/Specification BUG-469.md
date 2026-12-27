# Specification: BUG-469

Module: docs/Proposals/469_BUG-Cmd-folder-analysis-writes-to-a-temporary-folder-t/Specification BUG-469.md  
Purpose: Cmd folder analysis writes to a temporary folder that is cleaned  
Path: LCM_Inventory/docs/Proposals/469_BUG-Cmd-folder-analysis-writes-to-a-temporary-folder-t/Specification BUG-469.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 17:12:23

```yaml
CRP-ID: BUG-469
Title: Cmd folder analysis writes to a temporary folder that is cleaned
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 17:12:23
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Show-CmdFolderAnalysis wrote into the root tools folder, which the commit guard rejects. Operator 2026-12-27: choose a temporary target folder that is cleaned regularly.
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
