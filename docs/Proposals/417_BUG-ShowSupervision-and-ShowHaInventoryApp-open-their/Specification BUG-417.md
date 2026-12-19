# Specification: BUG-417

Module: docs/Proposals/417_BUG-ShowSupervision-and-ShowHaInventoryApp-open-their/Specification BUG-417.md  
Purpose: ShowSupervision and ShowHaInventoryApp open their page from disk instead of through the daemon  
Path: LCM_Inventory/docs/Proposals/417_BUG-ShowSupervision-and-ShowHaInventoryApp-open-their/Specification BUG-417.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-19 15:33:33

```yaml
CRP-ID: BUG-417
Title: ShowSupervision and ShowHaInventoryApp open their page from disk instead of through the daemon
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 15:33:33
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-19: "ShowSupervisionHub is still not served yet in LCM Home" (earlier: HaSSD06 inventory "not served yet"). Cause: LCM_Supervision/tools/Show-Supervision.ps1 ends with Start-Process <artifact file>; HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1 hands the artifact file path to Invoke-InteractiveDesktop.ps1 (file:// page, not http://127.0.0.1:9876). Both displays are registered standard displays (supervision, ha_inventory) and served by the daemon; LCM Home links work. Fix: open through Open-LcmStandardDisplay like ShowRules.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- The macros ShowSupervision and ShowHaInventoryApp open their display through the DO daemon
  (`http://127.0.0.1:9876/supervision`, `/ha_inventory`) via `Open-LcmStandardDisplay`, like every other standard
  display; no page is opened from disk.

### Invariants and Exit Criteria
- Rendering with `-NoLaunch` unchanged; the daemon refresh of both displays reaches state Current.
- Readiness of LCM_Supervision and HaSSD06_Inventory passes; Parser 0 errors; UTF-8 without BOM, LF.
- Operator live test: both macros open the served page (address bar `127.0.0.1:9876/...`).

### Explicit Non-Goals
- HaSSD06 instances other than the registered one keep their file launch (no registered display).
