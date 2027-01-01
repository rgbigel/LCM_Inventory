# Specification: CRP-533

Module: docs/Proposals/533_CRP-Set-LcmWindowZone-activate-brings-the-placed-windo/Specification CRP-533.md  
Purpose: Set-LcmWindowZone --activate brings the placed window to the front  
Path: LCM_Inventory/docs/Proposals/533_CRP-Set-LcmWindowZone-activate-brings-the-placed-windo/Specification CRP-533.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 13:03:03

```yaml
CRP-ID: CRP-533
Title: Set-LcmWindowZone --activate brings the placed window to the front
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 13:03:03
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Goodie G1 of CRP-379, packaged by the operator. New item because: Operator 2027-01-01 packaged goodie G1 of CRP-379 into its own item.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
`Set-LcmWindowZone.py --activate` brings the window it placed to the front, through the DO daemon's `/foreground`.

### Invariants and Exit Criteria
Without `--activate` nothing changes; a failure to activate is said and does not undo the placement.

### Explicit Non-Goals
The other goodies of CRP-379.
