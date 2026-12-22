---
CRP-ID: CRP-422
column_name: details
title: "Documentation of all LCM_* repositories consistent with the current code"
---
Operator 2026-12-22: all governed LCM_* repositories (LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision, LCM_Supervision_Inventory, LCM_Tools) documented first and consistent with the current code, in the order Implementation -> Architecture -> Requirements (RULE-DOC-001/002/011); nothing is reviewable that is not documented; may be split into reviewable parts if too big for one run.
Order (operator Q2 = A): document the current state first; model corrections (elevation, Tool Explorer audience) follow in separate CRPs; the admin model target (operator Q3) is decided only on this documented basis.
Known undocumented mechanisms (found 2026-12-22): (1) CRP-343 elevation: tools.admin levels 0 TBD / 1 granted / 2 controlled / 3 admin, tool_intents.elevated, elevation_policy.json export, DO daemon verifyLegalElevation fast/slow path and caller table, BUG-421 refusal and trampoline elevation branch (86 level-3 tools, 101 trampolines); the four levels never reached RULE-ELEV-001/003/006/007 (CRP-343 T6 not done). (2) Tool Explorer audience: column holds only User/Developer; the Internal selection is derived in lcm-tool-explorer.js from audience/category/group/domain starting with "intern" plus the Int. button.
Input: CRP-382 gap audit LCM_Inventory/data/analysis/doc-gap-audit-20261221.md (carried gaps CRP-419, CRP-410, CRP-261, CRP-320, BUG-351, CRP-211). Non-goal: no code or catalog change in this CRP.
