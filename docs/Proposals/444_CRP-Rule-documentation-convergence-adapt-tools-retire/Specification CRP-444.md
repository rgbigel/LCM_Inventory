# Specification: CRP-444

Module: docs/Proposals/444_CRP-Rule-documentation-convergence-adapt-tools-retire/Specification CRP-444.md  
Purpose: Rule documentation convergence: adapt tools, retire cross reference and docs/Rules  
Path: LCM_Inventory/docs/Proposals/444_CRP-Rule-documentation-convergence-adapt-tools-retire/Specification CRP-444.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: Suggested  
Date: 2026-12-24 14:18:43

```yaml
CRP-ID: CRP-444
Title: Rule documentation convergence: adapt tools, retire cross reference and docs/Rules
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-24 14:18:43
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Follow-up of the Rule-Implementation CRP: adapt Show-Rules.ps1, build_offline_docs.py, LcmDisplayDependencies.psm1, Sync-LcmCatalogMacros.ps1 (Show* part generated into the new structure); retire LCM-Rules-Cross-Reference.md and docs/Rules; update RULE-AUTH-001/002, rule headers, host files, AGENTS.md, GEMINI.md. Rules stay in LCM_AI/.agents/rules.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- `LCM_AI/docs/Rule-Implementation/` is the single explanatory documentation of the rules; `LCM-Rules-Cross-Reference.md` and `docs/Rules/` are retired.
- The rules stay in `LCM_AI/.agents/rules/`.
- The `Show*` macro part is generated from the tool catalog into the new structure.

### Invariants and Exit Criteria
- `Show-Rules.ps1`, `build_offline_docs.py`, `LcmDisplayDependencies.psm1` and `Sync-LcmCatalogMacros.ps1` work on the new structure and are verified.
- `RULE-AUTH-001` / `RULE-AUTH-002`, the rule headers, host files, `AGENTS.md`, `GEMINI.md`, `LCM_Supervision/AGENTS.md`, Architecture, `docs/README.md` and `LCM_Inventory/docs/Implementation.md` name no retired document.
- Still valid detail of the retired documents is carried over first (RULE-DOC-008); the README names the last commit holding the full files.

### Explicit Non-Goals
- Changing what any rule demands.

## 3. Open Items
- Decide whether a permanent coverage gate fails on a rule without an entry.
- Depends on CRP-443.
- Finding (CRP-443): RULE-SUB-003 names `Assert-DiskTargetSafety`; no function of that name was found.
- Finding (CRP-443): `Test-LCMIncrementalGovernance.ps1` has no automatic caller.
