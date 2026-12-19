# Specification: BUG-418

Module: docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Specification BUG-418.md  
Purpose: Rules Explorer reader stays open after Print Document (X and reader buttons dead)  
Path: LCM_Inventory/docs/Proposals/418_BUG-Rules-Explorer-reader-stays-open-after-Print-Docum/Specification BUG-418.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-19 18:06:02

```yaml
CRP-ID: BUG-418
Title: Rules Explorer reader stays open after Print Document (X and reader buttons dead)
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 18:04:53
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator live test 2026-12-19: in the Rules Explorer reader (DisplayStandardsPolicy.md), Print Document -> cancel the print dialog; afterwards the X does not close the reader and Print Document, Edit and Copy do nothing, the theme button works. Cause: the afterprint handler of Show-Rules.ps1 re-shows the open reader with an inline style display:flex that is never removed; closeModal removes only the open class (reader stays visible) and clears the active rule (reader buttons do nothing).
## 2. Gate 0 Contract

### Target State

After printing a rule from the reader (completed or cancelled print dialog), the reader behaves as before: the X
and Escape close it, and Print Document, Edit in Notepad++ and Copy work on the opened rule.

### Invariants and Exit Criteria

- The afterprint reflow of the open reader stays (it was added against a frozen Chromium layout after printing).
- Exit: reproduction in headless Zen (print stubbed, afterprint fired and not fired): after Print Document the X hides
  the reader (computed display none); operator live test in Zen.

### Explicit Non-Goals

- Other print behaviour of the Rules Explorer and the shared print module.

Documentation impact: none (defect fix; the documented reader behaviour is restored, no interface or data change).
