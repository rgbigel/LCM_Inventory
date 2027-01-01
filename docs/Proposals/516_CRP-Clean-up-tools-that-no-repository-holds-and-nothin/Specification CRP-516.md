# Specification: CRP-516

Module: docs/Proposals/516_CRP-Clean-up-tools-that-no-repository-holds-and-nothin/Specification CRP-516.md  
Purpose: Clean up tools that no repository holds and nothing calls  
Path: LCM_Inventory/docs/Proposals/516_CRP-Clean-up-tools-that-no-repository-holds-and-nothin/Specification CRP-516.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 17:33:24

```yaml
CRP-ID: CRP-516
Title: Clean up tools that no repository holds and nothing calls
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 17:33:24
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: there are very many tools which are neither part of a repository nor called anywhere in LCM; clean them up in the manner of the duplicate elimination (CRP-505, CRP-508): list first, operator decides, then act. Carried open points of CRP-515: decide whether tools/Test-RealRepoProposalCleanup.ps1 is still needed; compare the two Test-OneDriveSync.ps1 copies (SystemConfiguration, OneDriveMaintenance).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Tools of `LCM_Inventory` and its DoT launchers that nothing calls are decided one by one in a review table and
handled accordingly. The scripts of `D:\OneDrive\cmd` are taken out of this item (operator 2027-01-01).

A tool archived by mistake can be brought back whole (Unarchive, operator 2027-01-01).

### Invariants and Exit Criteria
Nothing changes before the table is closed and confirmed; archiving keeps the script under `data/retired_tools`.

### Explicit Non-Goals
Tools of other repositories, unless the operator adds them.
