---
CRP-ID: BUG-457
column_name: details
title: "Elevation check on request only, DO refusal raises, link guard entry and message"
---
Operator 2026-12-27: (1) the elevation consistency check does not run in runtime procedures (catalog build); it runs on operator request or when elevation rules change, under the name CheckElevation. (2) It counts only real calls; Invoke-MacriumMountWorker lists mount-macriumbrowsedialog. (3) A refused elevated DO request raises an error in the PowerShell client. (4) Link guard: set the missing exclusion and remove the Stop-and-tell sentence (RULE-REV-015). (5) Retired Invoke-InteractiveDesktop.ps1 still elevated and referenced: list for operator decision.
