# Specification: BUG-488

Module: docs/Proposals/488_BUG-VolumeInventory-lists-a-mounted-image-as-a-second/Specification BUG-488.md  
Purpose: BUG: VolumeInventory lists a mounted image as a second volume of the original partition  
Path: LCM_Inventory/docs/Proposals/488_BUG-VolumeInventory-lists-a-mounted-image-as-a-second/Specification BUG-488.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 09:25:43

```yaml
CRP-ID: BUG-488
Title: BUG: VolumeInventory lists a mounted image as a second volume of the original partition
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 09:25:43
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: mark image rows as images, give them their drive letter and no disk or partition number.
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
