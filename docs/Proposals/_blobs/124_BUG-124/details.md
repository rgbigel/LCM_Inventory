---
CRP-ID: BUG-124
column_name: details
title: "BCR Junction Exclusion Filter Defect and Directory Root Boundary Isolation"
---
Invoke-BeyondCompareReview.ps1 primary review session only excluded -.agents\rules\ instead of -.agents\, causing .agents junction directories to redundantly appear in the primary comparison window alongside the secondary comparison session.
