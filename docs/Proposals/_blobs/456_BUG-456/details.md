---
CRP-ID: BUG-456
column_name: details
title: "Push: elevated registry push time and BC_Review cleanup while Beyond Compare runs"
---
Operator 2026-12-27: (1) Beyond Compare does not need the BC_Review scratch folders: include them in the post-push and scratch cleanup even while BCompare.exe runs; keep review-window.json and the receipts of an open cohort. (2) The HKLM\SOFTWARE\LCM\MRPushTimeStamp write fails non-elevated: treat it as authorized and run it through DO with the existing Set-LcmMachineRegistry.ps1, declared per RULE-ELEV-001/007.
