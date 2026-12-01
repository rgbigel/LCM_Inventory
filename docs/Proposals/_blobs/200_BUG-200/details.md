---
CRP-ID: BUG-200
column_name: details
title: "BCompare staging audit fails for single-line baseline files"
---
Audit-BeyondCompareReviewStaging accessed Count on a scalar string when a baseline file contained one meaningful line under StrictMode.
