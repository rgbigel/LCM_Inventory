---
CRP-ID: BUG-351
column_name: details
title: "Review Completion Flow And Proposal Registration Defects"
---
One BUG for the tool defects found during the CRP-350 completion attempt and the CRP-343 live tests (operator 2026-11-17 / 2026-11-18, option C of the meta analysis).
(a) Cohort generation for reviews never calls Register-LcmCrossRepositoryReviewObligation; a multi-repo CRP becomes completed after its first repo commit (Submit-ReviewResult -CRP CRP-350 committed only the root repo, LCM_AI and LCM_Inventory were refused).
(b) Proposal registration: Invoke-ProposalAction -Action bug|suggest requires an existing -TargetExpression; registering must allocate a new ID or merge into an existing BUG.
(c) Tool Explorer Run Selection posts {action:DO,target,parameters} to /api/action; the Go daemon needs a command string; no target resolution.
(d) Tool Explorer admin column filter options true/false vs filter code Admin/User.
(e) ToolHelp: no /tool_help route; fallback 2>&1 misses Write-Host (empty help file); Win11 Notepad opens a background tab in the existing non-elevated window.
