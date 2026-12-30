---
CRP-ID: CRP-487
column_name: details
title: "Move the remaining tools to the shared logging"
---
Carried from CRP-485: about 90 local log function definitions, 53 of them Write-ToolLog, move group by group to LCM_Shared Logging.psm1; Python, Go and script logs outside PowerShell are not decided.
