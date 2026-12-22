---
CRP-ID: CRP-431
column_name: details
title: "Retire the PowerShell daemon and the retired dispatch scripts"
---
Operator 2026-12-22 (BUG-429 review): no dead meat. The DO daemon (do.exe) is the running daemon; still present: tools/LcmDesktopDaemon.ps1 and modules/LcmDaemon/ (started by the logon task only when do.exe is missing; called by Register-LcmDesktopDaemon.ps1 -Status/-Stop and Show-LcmDaemon.ps1), tools/Invoke-InteractiveDesktop.ps1 and tools/Invoke-PrivilegedTool.ps1 (retired by RULE-ELEV-006, still catalogued, Invoke-InteractiveDesktop at admin level 3 and called by 7 tools per the elevation policy violations). src/do/legacy_routes.go is not transient: it serves routes the pages use (/set_priority, /query_all_short_names, /print, /abort, /sync_json); its name ("legacy") is misleading. Target: callers migrated to the DO daemon, the retired scripts and the PowerShell daemon removed, legacy_routes.go renamed after its content. Relates to CRP-343 T5 ("carefully kill legacy").
