---
CRP-ID: CRP-476
column_name: details
title: "A subsystem may share the LCM_Inventory inventory"
---
Operator 2026-12-27: exception to RULE-SUB-001 / 002. General_Tools use the LCM_Inventory inventory, keep none of their own and are never installed as a bundle; other subsystems may share too, but only the inventory of LCM_Inventory. Carries also the restore of General_Tools/tools/BootIdentity.ps1 and the withdrawal of CRP-475.
