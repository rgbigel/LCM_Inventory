---
CRP-ID: CRP-306
column_name: details
title: "Normalize Legacy Workspace Tool and Launcher Naming to LCM_ Prefix"
---
Rename core tools (Invoke-WorkspacePush to Invoke-LCM_Push.ps1, Invoke-WorkspaceMaintenance to Invoke-LCM_Maintenance.ps1, Invoke-WorkspaceGoodMorning to Invoke-LCM_GoodMorning.ps1, Invoke-WorkspaceGoodNight to Invoke-LCM_GoodNight.ps1, Show-WorkspaceReadiness to Show-LCM_Readiness.ps1, etc.), modules (WorkspacePushEligibility to LCM_PushEligibility, WorkspaceCM to LCM_CM), and CMD wrappers to use the explicit LCM_ prefix, updating all internal catalog entries, macros, and callers.
