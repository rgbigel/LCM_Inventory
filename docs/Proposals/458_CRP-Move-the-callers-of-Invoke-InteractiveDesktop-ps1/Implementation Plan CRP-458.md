# Implementation Plan: CRP-458 - Move the callers of Invoke-InteractiveDesktop.ps1 to do.exe and delete the script

Date: 2026-12-27 11:07:38

- `modules/LcmDoClient.psm1`: `Open-LcmDesktopTarget` (DO /open) and `Start-LcmDaemon` (logon task).
- Callers moved: LcmStandardDisplay, Show-Actions, Show-LastLog, Invoke-LcmProtocol, Invoke-CompactBCompareReview,
  Show-CmdFolderAnalysis, HaSSD06_Inventory (two), ToggleSecure, Invoke-LcmAction, Show-LcmDaemon.
- Deleted: Invoke-InteractiveDesktop.ps1, LcmDesktopDaemon.ps1, Invoke-PrivilegedTool.ps1, their launchers and
  permission entries.
