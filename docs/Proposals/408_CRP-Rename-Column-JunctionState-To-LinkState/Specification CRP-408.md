# Specification: CRP-408

Module: docs/Proposals/408_CRP-Rename-Column-JunctionState-To-LinkState/Specification CRP-408.md  
Purpose: Rename Column JunctionState To LinkState  
Path: LCM_Inventory/docs/Proposals/408_CRP-Rename-Column-JunctionState-To-LinkState/Specification CRP-408.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-14 18:30:15

```yaml
CRP-ID: CRP-408
Title: Rename Column JunctionState To LinkState
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-14 18:30:15
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-14 00:00:00 (during CRP-371): the rule-health column JunctionState (Test-LCMRuleHealth.ps1 results, latest_rule_health.json receipt, RuleHealth.Tests.ps1, dashboards and every consumer) is renamed to LinkState, since workspace links are relative symlinks (BUG-407) and "link" is the umbrella term. A separate CRP because consumers, receipts and generated artifacts follow. Other names (ReplaceByJunction.ps1, lcm_junction_guard.py, RelocateJunctions, Copy-JunctionsOnly, Update-CRJunctions) stay unchanged (operator 2026-12-14 00:00:00).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
