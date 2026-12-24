---
CRP-ID: CRP-442
column_name: details
title: "Register LCM_Tools CapsOff.ahk in the tool catalog store"
---
Carried from CRP-441: Update-ToolCatalog.ps1 scans only tools/automation/*.ahk, so the CapsOff.ahk metadata entry added by CRP-441 is never picked up and tools.db has no CapsOffAtom. Extend the scan or remove the unused entry.
