# Walkthrough: CRP-441 - Register CapsOff AutoHotkey script in LCM_Tools

Date: 2026-12-24 13:46:55

## Evidence
- Script process running from LCM_Tools/tools/AHK/CapsOff.ahk (PID 33184).
- Update-ToolCatalog.ps1 run with exit code 0.
- Operator confirmed the Caps Lock behaviour of the first version; operator accepted the review on 2026-12-24 00:00:00.

## Deviations
- Catalog registration not achieved: only tools/automation/*.ahk is scanned, so the added entry is unused. Carried into a follow-up proposal.
- The first script version exited at once (no timer); a 500 ms timer was added.
- D:\Tools\CapsOff\CapsOff.ahk (original copy) still exists.
