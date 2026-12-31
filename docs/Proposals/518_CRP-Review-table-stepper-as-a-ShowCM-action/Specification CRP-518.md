# Specification: CRP-518

Module: docs/Proposals/518_CRP-Review-table-stepper-as-a-ShowCM-action/Specification CRP-518.md  
Purpose: Review table stepper as a ShowCM action  
Path: LCM_Inventory/docs/Proposals/518_CRP-Review-table-stepper-as-a-ShowCM-action/Specification CRP-518.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-31 17:41:28

```yaml
CRP-ID: CRP-518
Title: Review table stepper as a ShowCM action
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 17:41:28
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31 (will come back to it): generalize the stepwise review table (duplicate list CRP-508, open points CRP-517: one row at a time, dispositions, a final closer) into a CM tool, reached by a suitable ShowCM action.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
From ShowCM, "Review table" on an item opens a stepper that goes through the undecided rows of the item's table (a
Markdown table with a `Decision` column), one at a time, and closes the table.

### Invariants and Exit Criteria
From the prototypes (CRP-508, 517, 518, 514, 511): ranges and jumping to a row; own choices per row; free text;
a row can wait on a test (`W`); the file may be edited meanwhile; before closing, what will be handed over is shown
and deletions are marked; `y` always means the suggestion. The tool records decisions and carries nothing out.
Tests for the stepping rules; one live use by the operator.

### Explicit Non-Goals
Creating tables; carrying out decisions; a web page stepper.
