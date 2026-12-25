---
CRP-ID: CRP-448
column_name: details
title: "Automatic Scratch And Temp Cleanup At GoodNight"
---
Operator 2026-12-24: maintenance never enters scratch subfolders, so temp session folders (scratch/claude), old build output and code files stay forever; cleanup should run automatically, at least before GoodNight (proposed: remove by age, e.g. 7 days; backup copies are temporary and go after a push). Deleted with a removed temporary item: other temporary items inside `scratch` and links that only it used. Inventory administration data (ledger, tool catalog, inventory, review receipts, logs, SQL projections) is never deleted or changed by the cleanup.
