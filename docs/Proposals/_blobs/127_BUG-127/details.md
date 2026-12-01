---
CRP-ID: BUG-127
column_name: details
title: "Control Hub Table and Runtime Tool Version Desynchronization Across Messages, Logs, and UI Tables"
---
For all tools, because the correct version must be used in all messages and logs, tabular displays consistently fail to reflect the changed tool version. Desynchronization between header metadata, script runtime version variables, and UI/dashboard tables in Control Hub (CM_CONTROL_HUB.html, Show-CmControlHub.ps1, and tool documentation parsers) results in stale or hardcoded tool versions being shown.
