---
CRP-ID: CRP-006
column_name: details
title: "Merge Enter-CmdAdmin UAC Elevation Functionality into GoAdm.cmd"
---
Merge the robust modern UAC elevation mechanism from Enter-CmdAdmin.cmd into GoAdm.cmd (replacing legacy runas /user:Administrator with PowerShell Start-Process cmd.exe -Verb RunAs and SID S-1-5-32-544 check), unifying CMD elevation under GoAdm and archiving/consolidating Enter-CmdAdmin.cmd.
