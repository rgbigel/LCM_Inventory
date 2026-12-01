---
CRP-ID: BUG-349
column_name: details
title: "Push Bundle Check Ignores LCM Inventory Bundle Home"
---
Blocks PUSH 2026-11-17: Test-LCM_ProposalBundlesInHead (modules/LCM_PushEligibility.psm1) looks for a proposal bundle in the HEAD of the proposal origin_repo; per RULE-LCM-034 / RULE-SUB-008 bundles of governed LCM_* repos (LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision, LCM_Tools) live only in LCM_Inventory. CRP-331 and BUG-342 (origin LCM_AI) are refused although their bundles are committed in LCM_Inventory.
