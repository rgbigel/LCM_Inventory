# Specification: CRP-474

Module: docs/Proposals/474_CRP-Compare-documentation-prose-with-behaviour-line-by/Specification CRP-474.md  
Purpose: Compare documentation prose with behaviour line by line  
Path: LCM_Inventory/docs/Proposals/474_CRP-Compare-documentation-prose-with-behaviour-line-by/Specification CRP-474.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-27 17:44:19

```yaml
CRP-ID: CRP-474
Title: Compare documentation prose with behaviour line by line
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 17:44:19
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Open from CRP-424..426: missing units and wrong file names are closed; prose was not compared with behaviour line by line, and Architecture was only marked. Scope: the six LCM repositories.
- Review: this Specification only (Plan and Walkthrough not written yet).

- Operator 2027-01-01: done as the last step when the CRP-528 step table is closed.

- Goal (operator 2027-01-01): document the code functionality bottom up. The dead code elimination of CRP-516 comes first to reduce that work; a tool found to be wrongly archived is unarchived (CRP-516).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
