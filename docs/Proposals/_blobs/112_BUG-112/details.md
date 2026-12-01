---
CRP-ID: BUG-112
column_name: details
title: "Fix Unresolved %Git_Root% Variable in CMD Launchers and Script Dispatchers"
---
Remediates argument resolution failure when %Git_Root% is undefined in CMD wrappers (e.g. ShowCrpDates.cmd), adding dynamic relative anchor fallback (%~dp0..\..) and D:\Git_Repositories default.
