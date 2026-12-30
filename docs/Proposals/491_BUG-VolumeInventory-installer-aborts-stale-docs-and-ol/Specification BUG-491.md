# Specification: BUG-491

Module: docs/Proposals/491_BUG-VolumeInventory-installer-aborts-stale-docs-and-ol/Specification BUG-491.md  
Purpose: VolumeInventory installer aborts, stale docs and old copies in the cmd archive  
Path: LCM_Inventory/docs/Proposals/491_BUG-VolumeInventory-installer-aborts-stale-docs-and-ol/Specification BUG-491.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 12:07:56

```yaml
CRP-ID: BUG-491
Title: VolumeInventory installer aborts, stale docs and old copies in the cmd archive
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 12:07:56
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: fix the defects found while checking VolumeInventory: Install-VolumeInventory.ps1 always aborts (more than one source script, module imports) although README tells to use it; docs/README.md states outdated facts; the old VolumeInventory.ps1 copy in D:\OneDrive\cmd\@Archived_Legacy_Onboarded is deleted. Target: the installer works without copying code that depends on repository modules.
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
