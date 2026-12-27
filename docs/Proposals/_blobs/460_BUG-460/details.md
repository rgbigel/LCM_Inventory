---
CRP-ID: BUG-460
column_name: details
title: "Post-checkout hydration overwrites newer SQLite databases"
---
Incident 2026-12-27: a git checkout of two data files ran lcm_hydrate (.githooks/lcm-hook-lib.sh), which rebuilt proposals.db and tools.db from the 11:30 SQL exports over newer databases (three pushed transitions, the CRP-373 start and a catalog entry were lost and restored by hand; tool usage counts stayed lost). hydrate decides from diff HEAD@{1} HEAD, also for a file-only checkout where HEAD did not move. The disk is the source of truth (RULE-REV-015): a hook must not overwrite a newer database.
