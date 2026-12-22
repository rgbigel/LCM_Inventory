---
CRP-ID: CRP-440
column_name: details
title: "SystemConfiguration: Claude Code temp folder on D: (CLAUDE_CODE_TMPDIR into LCM_Inventory scratch)"
---
Operator 2026-12-22: describe the change made for Claude Code as its own SystemConfiguration CRP and mark it complete. Change: the Claude Code temp folder (session scratchpad, task outputs) moves off C: by the documented override CLAUDE_CODE_TMPDIR=D:\Git_Repositories\LCM_Inventory\scratch (user environment variable and env block of C:\Users\rgbig\.claude\settings.json; Claude Code appends \claude\); the Everything index excludes D:\Git_Repositories\LCM_Inventory\scratch\claude (operator, Everything profile _LCM). The check after the VS Code restart and the move of the old 3.4 GB from C: stay in CRP-436 (procedure P5).
