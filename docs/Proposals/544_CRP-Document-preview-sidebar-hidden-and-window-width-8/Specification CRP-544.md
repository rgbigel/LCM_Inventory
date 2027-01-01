# Specification: CRP-544

Module: docs/Proposals/544_CRP-Document-preview-sidebar-hidden-and-window-width-8/Specification CRP-544.md  
Purpose: Document preview: sidebar hidden and window width 80 percent  
Path: LCM_Inventory/docs/Proposals/544_CRP-Document-preview-sidebar-hidden-and-window-width-8/Specification CRP-544.md  
Authors: rgbig  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 20:41:32

```yaml
CRP-ID: CRP-544
Title: Document preview: sidebar hidden and window width 80 percent
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig
Date: 2027-01-01 20:41:32
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2027-01-01 (urgent): a document preview window hides the explorer sidebar by default and opens at 80 % of its present default width. Opener: SystemConfiguration/tools/Open-InIdePreview.ps1 (preview window of VS Code Insiders with its own data folder). New item because: Operator instruction: urgent new CRP (2027-01-01).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
A document preview window opens with the explorer sidebar hidden and at 80 % of the width it opens with today.

### Invariants and Exit Criteria
Only the preview window is affected, not the operator's editor. Opening a further document in an existing preview
window does not shrink it again. Documents and the window title (`LCM Preview - <folder> - <file>`) stay as today.
Verified by opening the documents of one item twice.

### Explicit Non-Goals
No other change to the preview window or to `SystemConfiguration` beyond its preview opener. Cause no havoc; ask
rather than invent or infer, and avoid unnecessary complexity.
