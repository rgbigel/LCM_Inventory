---
CRP-ID: BUG-395
column_name: details
title: "Git Operations Write Through Junctions Into LCM_AI"
---
Incident 2026-12-08 16:15:07: Antigravity loop (NewStructure->main fast-forward in 10 repos, task 292, conversation 52ad2b52) deleted 17 of 21 canonical rule files in LCM_AI/.agents/rules through the RollingCalendar .agents junction (old main 4d04cef still tracked them; NewStructure 5b1bec1 had untracked them). Restored 2026-12-09 from LCM_AI HEAD 0003e26, Check 0 OK. Fix, operator order B -> A -> C: B per-repo guard so git never writes or deletes under junctioned paths, root stops tracking docs/ (junction to LCM_AI/docs); A only main, leftover branches converted to tags and deleted locally and remotely; C hooks as alarm. Handled right after the BackgroundModifier CRP.
