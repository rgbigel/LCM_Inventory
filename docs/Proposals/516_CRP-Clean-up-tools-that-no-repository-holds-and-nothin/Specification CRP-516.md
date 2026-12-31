# Specification: CRP-516

Module: docs/Proposals/516_CRP-Clean-up-tools-that-no-repository-holds-and-nothin/Specification CRP-516.md  
Purpose: Clean up tools that no repository holds and nothing calls  
Path: LCM_Inventory/docs/Proposals/516_CRP-Clean-up-tools-that-no-repository-holds-and-nothin/Specification CRP-516.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-31 17:33:24

```yaml
CRP-ID: CRP-516
Title: Clean up tools that no repository holds and nothing calls
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 17:33:24
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: there are very many tools which are neither part of a repository nor called anywhere in LCM; clean them up in the manner of the duplicate elimination (CRP-505, CRP-508): list first, operator decides, then act. Carried open points of CRP-515: decide whether tools/Test-RealRepoProposalCleanup.ps1 is still needed; compare the two Test-OneDriveSync.ps1 copies (SystemConfiguration, OneDriveMaintenance).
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
