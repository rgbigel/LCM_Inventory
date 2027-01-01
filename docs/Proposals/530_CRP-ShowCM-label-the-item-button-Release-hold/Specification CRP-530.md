# Specification: CRP-530

Module: docs/Proposals/530_CRP-ShowCM-label-the-item-button-Release-hold/Specification CRP-530.md  
Purpose: ShowCM: label the item button Resume  
Path: LCM_Inventory/docs/Proposals/530_CRP-ShowCM-label-the-item-button-Release-hold/Specification CRP-530.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 09:57:04

```yaml
CRP-ID: CRP-530
Title: ShowCM: label the item button Resume
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 09:57:04
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
The button that releases a held item reads ReOpen ITEM; label it Resume. New item because: Operator 2027-01-01; no running item changes the Control Hub page.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The ShowCM item button that releases a held item reads "Resume"; its refusal message uses the same words.

### Invariants and Exit Criteria
The button still dispatches the same action and appears only for held items.

### Explicit Non-Goals
Typed commands and cohort buttons.
