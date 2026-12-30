---
CRP-ID: CRP-504
column_name: details
title: "Tool Explorer: remove dead actions, restore adapted later"
---
Operator 2026-12-30 (split from CRP-428): Rename, Delete short name, Archive, Cleanup and Add option are offered by the Tool Explorer but not implemented by the DO daemon (501). Remove them from the page; restoring them, adapted to the current layout, is a later option: the old implementation is kept in the bundle folder reference/. Carried open items of CRP-428: staged edits live only in one browser (localStorage); tools/Show-ToolIndex.ps1 calls the missing file tools/Show-Tools.ps1.
