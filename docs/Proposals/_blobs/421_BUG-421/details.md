---
CRP-ID: BUG-421
column_name: details
title: "BUG: Admin trampolines loop because DO -elevated runs non-elevated"
---
Operator 2026-12-21: GoAdm in a command window opened new terminal windows in an endless loop; register and fix both causes immediately.
(a) Elevation: the DO daemon runs non-elevated (live PID 9568, Session 1, handle openable from a non-elevated shell); do.exe -elevated is dispatched with Elevated=false (do log 13:09:56 reg add, 13:16:07 GoAdm.cmd), contrary to do.exe -h ("Dispatches with Administrator elevation"). Target: -elevated runs the command elevated, or fails with a clear error; it never runs it non-elevated.
(b) Loop: the generated admin trampoline template (Update-ToolCatalog; 101 files in LCM_Inventory/DoT, e.g. GoAdm.cmd lines 3-7) re-dispatches itself through do.cmd -Elevated whenever net session fails, with no recursion guard. Target: a dispatched call never re-dispatches; it stops with an error.
Found while setting the Caps Lock Scancode Map through DO (still pending; retried after the fix).
