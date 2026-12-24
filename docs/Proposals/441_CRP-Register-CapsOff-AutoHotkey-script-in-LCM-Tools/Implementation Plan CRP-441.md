# Implementation Plan: CRP-441 - Register CapsOff AutoHotkey script in LCM_Tools

Date: 2026-12-24 13:46:55

- LCM_Tools/tools/AHK/CapsOff.ahk: new script.
- LCM_Tools/docs/Implementation.md: constituent manifest row AutoHotkey.
- LCM_Inventory/tools/Update-ToolCatalog.ps1: metadata entry CapsOff.ahk.
- Startup shortcut CapsOff.lnk (outside the repositories): target moved to LCM_Tools.
