# Walkthrough: BUG-432 - BCR refreshes an open review window that compares an older baseline

Date: 2026-12-22 17:18:48

## Cause (logs `LCM_Inventory/logs/Invoke-MacriumDailyBcrBaseline-20261222_*.log`)

- 10:03:46 "Recorded review window (PID 2472) compares F:, not G:; a new window is needed." -> new window PID 2724 on G:;
  the F: window stayed open, unmarked, next to it (the window the operator saw).
- 14:47:49 the recorded window was closed; the title fallback adopted window PID 31012, which BCR had not started, and
  recorded it as G: (correct by chance).

## Checks

| Check | Result |
|:--|:--|
| Parser `Invoke-MacriumDailyBcrBaseline.ps1` | 0 errors |
| Pester `MacriumBcrReview.Tests.ps1`, `BcrReviewWindowRecord.Tests.ps1` | 18 passed before the new cases; with them `BcrReviewWindowRecord` 6 passed (no adoption after a closed record window, no adoption of a non-BCompare process, single window still adopted without record) |

## Operator Live Test (Gate 2)

1. Close the review window, run `bcr`: a new window opens (no other Beyond Compare window is taken over).
2. With an older baseline window open, run `bcr` after a newer image is mounted: the new window opens, the old one shows
   `[STALE: ...]` in its title.
