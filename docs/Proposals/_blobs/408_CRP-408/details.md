---
CRP-ID: CRP-408
column_name: details
title: "Rename Column JunctionState To LinkState"
---
Operator 2026-12-14 (during CRP-371): the rule-health column JunctionState (Test-LCMRuleHealth.ps1 results, latest_rule_health.json receipt, RuleHealth.Tests.ps1, dashboards and every consumer) is renamed to LinkState, since workspace links are relative symlinks (BUG-407) and "link" is the umbrella term. A separate CRP because consumers, receipts and generated artifacts follow. Other names (ReplaceByJunction.ps1, lcm_junction_guard.py, RelocateJunctions, Copy-JunctionsOnly, Update-CRJunctions) stay unchanged (operator 2026-12-14).
