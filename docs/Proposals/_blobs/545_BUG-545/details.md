---
CRP-ID: BUG-545
column_name: details
title: "Sync-ToolSymlinks links into the wrong folder"
---
tools/Sync-ToolSymlinks.ps1 makes its links in LCM_Inventory/tools instead of General_Tools, removes links there that it does not know, would overwrite a file of the same name, and its catalog fallback uses an undefined variable. Found by reading it (row 43 of the CRP-516 table); operator 2027-01-01: fix it immediately. New item because: Operator instruction: fix the row 43 bug immediately (2027-01-01).
