---
CRP-ID: CRP-346
column_name: bcr_disposition_notes
title: "BCR Window Ownership And Tab Refresh Instead Of Relaunch"
---
CRP-346 revision (LCM 10.7.4): review window record matched by start time as an instant (Test-LcmSameProcessStart); before, the JSON date conversion made it never match and a Text Compare tab in front caused a second BC window; stale MacriumBcrReview assertions updated. Shared worktree of the operator Gate 2 2026-11-18 (CRP-346, CRP-354, BUG-356, CRP-359; CRP-343/CRP-361 documents ride as WIP): this commit carries all their changes in this repository.
