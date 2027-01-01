# Specification: CRP-536

Module: docs/Proposals/536_CRP-Open-points-of-a-completed-item-become-rows-of-the/Specification CRP-536.md  
Purpose: Open points of a completed item become rows of the running table  
Path: LCM_Inventory/docs/Proposals/536_CRP-Open-points-of-a-completed-item-become-rows-of-the/Specification CRP-536.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 13:19:09

```yaml
CRP-ID: CRP-536
Title: Open points of a completed item become rows of the running table
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 13:19:09
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Open questions that come up at completion get a row to decide on. New item because: Operator 2027-01-01: register it and build it.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Completing an item adds each open point of its closing as a row to the running review table.

### Invariants and Exit Criteria
No row twice; a completion never fails because of it.

### Explicit Non-Goals
Rows for points recorded before this change.
