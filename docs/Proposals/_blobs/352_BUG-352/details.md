---
CRP-ID: BUG-352
column_name: details
title: "Tool Explorer Run Selection Admin Filter And ToolHelp Fail"
---
Tool Explorer defects found in the CRP-343 live tests 2026-11-17 (split from BUG-351 at its Gate 2, operator 2026-11-18).
(a) Run Selection posts {action:DO,target,parameters} to /api/action; the Go daemon needs a command string; no target resolution.
(b) Admin column filter options true/false vs filter code Admin/User.
(c) ToolHelp: no /tool_help route; fallback 2>&1 misses Write-Host (empty help file); Win11 Notepad opens a background tab in the existing non-elevated window.
[merged 2026-11-18 15:41:05] From analysis 2026-11-18 (topic B, operator option B): the BCR exclusion regex is copied in Submit-ReviewResult.ps1, Invoke-ProposalAction.ps1 and Complete-ReviewCohort.ps1 (the last copy is dead code) - keep one shared copy; the Control Hub calls Submit-ReviewResult.ps1 directly in two places (synthetic COH complete, "reviewed" action), bypassing the multi-repository completion of BUG-351 - route both through Invoke-ProposalAction.
