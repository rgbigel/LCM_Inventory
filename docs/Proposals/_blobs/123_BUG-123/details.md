---
CRP-ID: BUG-123
column_name: details
title: "Beyond Compare Review Junction Left Pane Baseline Resolution Defect"
---
When Invoke-BeyondCompareReview.ps1 opens a second review session for .agents junctions, the left baseline pane loads an empty or unlinked directory instead of the committed baseline from Git_Repositories (LCM_Inventory/.agents).
