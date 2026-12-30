# Specification: CRP-501

Module: docs/Proposals/501_CRP-With-LCM-present-remove-command-installations-in-D/Specification CRP-501.md  
Purpose: With LCM present, remove command installations in D:\OneDrive\cmd after individual confirmation  
Path: LCM_Inventory/docs/Proposals/501_CRP-With-LCM-present-remove-command-installations-in-D/Specification CRP-501.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 19:23:45

```yaml
CRP-ID: CRP-501
Title: With LCM present, remove command installations in D:\OneDrive\cmd after individual confirmation
Scope: LCM_Shared
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 15:22:35
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: when LCM is working, then for any command LCM DoT knows, and also is installed in D:\OneDrive\cmd, remove duplicate installation from \cmd, after individual confirmation for each command. Builds on CRP-493 (the DoT trampoline is the installed command).
- Duplicate (operator 2026-12-30): the copy in `\cmd` is not newer than the LCM one. The removal changes nothing in LCM; a newer `\cmd` copy is not a duplicate and stays.
- Command match (operator 2026-12-30): a `\cmd` command matches by the name of the LCM command or by one of its alias names.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
No confirmed duplicate command remains in `D:\OneDrive\cmd`; commands the operator wants kept from there are
`General_Tools` tools (operator 2026-12-30: remove groups A and B, import group C).

### Invariants and Exit Criteria
- Only confirmed files are removed, to the Recycle Bin.
- Imported commands parse and run.

### Explicit Non-Goals
- Commands without an LCM counterpart that were not confirmed stay.
