---
CRP-ID: CRP-436
column_name: details
title: "SystemConfiguration: machine procedure findings and further procedures (after CRP-434)"
---
Operator 2026-12-22: findings of CRP-434 handled later (CRP-434 scripts procedures P1-P4 now). 1. Set-GitRoot.ps1 adds external tool folders to the Machine PATH but never removes a stale one (D:\Tools\rg\ripgrep-15.2.0-x86_64-pc-windows-msvc still in the Machine PATH, folder gone); remove PATH entries of external tools that no longer exist. 2. Set-GitRoot.ps1 -h (10.0.0) says it puts LCM_Inventory\Cmd on the PATH; it adds LCM_Inventory\DoT (stale help text; learned advice 2026-12-22: headers and help are documentation). 3. npm install-script policy (allowScripts) skips install scripts: a procedure states per package whether its script is needed. Further machine procedures are added here (operator: "this and the next").
