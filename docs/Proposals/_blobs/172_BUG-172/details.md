---
CRP-ID: BUG-172
column_name: details
title: "Remediate Get-Content Parameter Conflict in Apply-AllCustomizations"
---
Remediates mutually exclusive -Raw and -TotalCount parameters passed to Get-Content in Apply-AllCustomizations.ps1, Update-ToolCatalog.ps1, and Flush-LcmLegacyLogs.ps1.
