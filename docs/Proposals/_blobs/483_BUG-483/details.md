---
CRP-ID: BUG-483
column_name: details
title: "BUG: General readiness crashes in a repository without Python files"
---
Get-LcmRuntimePath is imported only inside the loop over Python files; the publish check of the root repository fails.
