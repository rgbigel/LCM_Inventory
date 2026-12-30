# Specification: CRP-492

Module: docs/Proposals/492_CRP-Set-ExtVolumeLabel-label-a-Linux-ext-volume-throug/Specification CRP-492.md  
Purpose: Set-ExtVolumeLabel: label a Linux ext volume through WSL  
Path: LCM_Inventory/docs/Proposals/492_CRP-Set-ExtVolumeLabel-label-a-Linux-ext-volume-throug/Specification CRP-492.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 19:04:56

```yaml
CRP-ID: CRP-492
Title: Set-ExtVolumeLabel: label a Linux ext volume through WSL
Scope: General_Tools
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 12:16:58
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: create a script, grant it elevation for itself only and run it: attach the disk to WSL, read the Linux name and version from the partition (read only), set it as ext label with e2label, detach. Invariants: refuses boot or system disks, non-Linux partitions and, unless `-Relabel` is given (operator 2026-12-30), partitions that already carry a label; the only write is the label; the disk is always detached.
- Review: Specification and Walkthrough (`-Repair` has not been run).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
