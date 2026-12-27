---
CRP-ID: CRP-458
column_name: details
title: "Move the callers of Invoke-InteractiveDesktop.ps1 to do.exe and delete the script"
---
Operator 2026-12-27. CRP-320 introduced do.exe to replace the script but set no migration task; RULE-ELEV-006 / RULE-DSP-008 call it retired while callers remain (CRP-343 step 7 never done, carried CRP-427 to CRP-373). Callers: Show-Actions, Show-LastLog, Invoke-LcmProtocol (passes -Elevated), Invoke-CompactBCompareReview, Show-CmdFolderAnalysis, Invoke-PrivilegedTool (retired itself), modules/LcmStandardDisplay.psm1, HaSSD06_Inventory Build-HaInventoryViewer and Show-HaInventoryApp; test LcmStandardDisplay.Tests.ps1, trampoline InteractiveDesktop.cmd, tool_intents and permissions. Moved here from CRP-373.
