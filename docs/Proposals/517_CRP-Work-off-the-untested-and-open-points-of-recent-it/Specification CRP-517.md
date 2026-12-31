# Specification: CRP-517

Module: docs/Proposals/517_CRP-Work-off-the-untested-and-open-points-of-recent-it/Specification CRP-517.md  
Purpose: Work off the untested and open points of recent items  
Path: LCM_Inventory/docs/Proposals/517_CRP-Work-off-the-untested-and-open-points-of-recent-it/Specification CRP-517.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 17:37:40

```yaml
CRP-ID: CRP-517
Title: Work off the untested and open points of recent items
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 17:37:40
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31 (choice A): collect the open, untested and unchecked points of recent items in one review table that is worked off like the duplicate list (stepwise, a disposition per row, a final closer), so none lives only in closed documents.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Every row of the open-points table has a disposition and is carried out or carried on (operator closed the table 2026-12-31).

### Invariants and Exit Criteria
D rows done with evidence; C rows recorded as items; K and untested T rows carried into one item; cmd files deleted only when nothing points to them.

### Explicit Non-Goals
Work on K rows.
