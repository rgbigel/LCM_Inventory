# Specification: CRP-532

Module: docs/Proposals/532_CRP-Review-table-as-a-standard-display-with-a-request/Specification CRP-532.md  
Purpose: Review table as a standard display with a request channel to the AI  
Path: LCM_Inventory/docs/Proposals/532_CRP-Review-table-as-a-standard-display-with-a-request/Specification CRP-532.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 12:20:24

```yaml
CRP-ID: CRP-532
Title: Review table as a standard display with a request channel to the AI
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 12:20:24
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Prototype for review (POC): mark off review table rows and ask for do from a page; a waiting command wakes the AI. New item because: Operator 2027-01-01: register it; no running item has this goal.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Prototype for review (proof of concept, operator 2027-01-01): a page shows a review table; each row can be marked,
and "do" can be asked for. The Markdown table stays the only record, written through `lcm_review_table.py`. A request
reaches the AI through a waiting background command (`tools/lcm_review_wait.py`), whose end resumes it.

### Invariants and Exit Criteria
The waiting command is tested first. The AI channel authorizes `do` only; the page says whether an AI listens.
Accept, delete (withdraw) and publish (operator choice B, 2027-01-01) run in the daemon after the Windows prompt.

### Explicit Non-Goals
Hosts other than Claude Code; SQLite copy of the table.
