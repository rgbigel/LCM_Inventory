# Specification: BUG-432

Module: docs/Proposals/432_BUG-BCR-refreshes-an-open-review-window-that-compares/Specification BUG-432.md  
Purpose: BUG: BCR refreshes an open review window that compares an older baseline  
Path: LCM_Inventory/docs/Proposals/432_BUG-BCR-refreshes-an-open-review-window-that-compares/Specification BUG-432.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 17:18:48

```yaml
CRP-ID: BUG-432
Title: BUG: BCR refreshes an open review window that compares an older baseline
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:27
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 00:00:00 (BUG-429 review): bcr_baselines.json names the newest baseline on G: (identity 2026-12-21 14:29:52), but BCR for BUG-429 refreshed the review window opened yesterday against F: (identity 2026-12-20 16:15:12), so the review compared the older baseline. RULE-REV-012: without a pin the newest completed image is the baseline; a refresh is only for the same review (same compare roots). Target: an open window whose baseline is not the one BCR resolves is not refreshed; BCR opens the review against the resolved baseline (the old window is left to the operator, never closed by the tool).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract

### Target State

- BCR refreshes only the window it recorded for the resolved baseline; when that window is closed it launches a new one and
  adopts no window it did not start (unknown baseline).
- A recorded window that compares another baseline stays open (RULE-REV-012: tools never close review windows) and is marked
  stale in its title, so the operator does not review in it.

### Invariants and Exit Criteria

- RULE-REV-012 unchanged: refresh instead of relaunch for the same review (same compare roots); no window closed by a tool.
- Logs 2026-12-22 00:00:00 (evidence): 10:03 the F: window (PID 2472) was correctly not reused, a G: window (PID 2724) was opened;
  14:47 a window BCR had not started (PID 31012) was adopted by the title fallback after the recorded one had closed.
- Parser clean; Pester BcrReviewWindowRecord (new cases) and MacriumBcrReview green.

### Explicit Non-Goals

- No automatic closing of stale windows; no change of the baseline choice (it chose G: correctly).
