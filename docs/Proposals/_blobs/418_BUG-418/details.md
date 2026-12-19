---
CRP-ID: BUG-418
column_name: details
title: "Rules Explorer reader stays open after Print Document (X and reader buttons dead)"
---
Operator live test 2026-12-19: in the Rules Explorer reader (DisplayStandardsPolicy.md), Print Document -> cancel the print dialog; afterwards the X does not close the reader and Print Document, Edit and Copy do nothing, the theme button works. Cause: the afterprint handler of Show-Rules.ps1 re-shows the open reader with an inline style display:flex that is never removed; closeModal removes only the open class (reader stays visible) and clears the active rule (reader buttons do nothing).
