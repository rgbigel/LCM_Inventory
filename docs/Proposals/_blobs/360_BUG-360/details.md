---
CRP-ID: BUG-360
column_name: details
title: "Completion Aborts On Tracked File Under Ignored Directory"
---
Found 2026-11-18 while completing CRP-346: Submit-ReviewResult.ps1 (line ~276) stages each reviewed path with "git add -A -- <path>" and throws when git exits non-zero. In LCM_AI, .gitignore line 9 "logs/" matches docs/Logs case-insensitively (core.ignorecase); the tracked file docs/Logs/03_Propagation-and-Continuous-History/Major_Version_Milestone_Rollup.md is staged but git exits 1 with the "paths are ignored" advice, so completion aborts after the root repository was committed. Fix: treat the add as successful when the path has no unstaged change left; untracked ignored paths still fail.
