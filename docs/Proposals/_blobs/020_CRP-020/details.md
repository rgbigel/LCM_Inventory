---
CRP-ID: CRP-020
column_name: details
title: "Consolidate LCD Platform Engine into Encapsulated .lcd Structure with .tools/internal and tools/links Separation"
---
Consolidate LCD platform governance rules, internal tools, modules, and docs into an encapsulated LCM_Inventory/ structure with separate LCM_Inventory/tools/internal (real code) and LCM_Inventory/tools/links (gitignored symlinks), update %PATH% to LCM_Inventory/Cmd, update child repository junctions, and provide root compatibility junctions.
