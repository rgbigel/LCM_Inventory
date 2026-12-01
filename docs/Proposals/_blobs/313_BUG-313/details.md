---
CRP-ID: BUG-313
column_name: details
title: "[BUG] Repair Action Gateway Argument Preservation, Macrium CLI Syntax & Universal Daemon Dispatch Architecture"
---
Fix ExecuteActionIntent in DaemonActionController.ps1 to preserve command line arguments when matching tools or executing raw commands, preventing argument dropping (e.g. -CRP). Migrate Control Hub action dispatching to structured DaemonActionIntent DTOs.
