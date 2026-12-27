---
CRP-ID: BUG-472
column_name: details
title: "Control Hub bulk push calls a script that does not exist"
---
Found by CRP-423: assets/CM_CONTROL_HUB.html builds Invoke-WorkspacePush.ps1 for the bulk push action; the publish script is tools/Invoke-LCM_Push.ps1.
