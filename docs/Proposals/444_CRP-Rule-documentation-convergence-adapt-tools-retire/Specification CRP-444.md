# Specification: CRP-444

Module: docs/Proposals/444_CRP-Rule-documentation-convergence-adapt-tools-retire/Specification CRP-444.md  
Purpose: Rule documentation convergence: adapt tools, retire cross reference and docs/Rules  
Path: LCM_Inventory/docs/Proposals/444_CRP-Rule-documentation-convergence-adapt-tools-retire/Specification CRP-444.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: Suggested  
Date: 2026-12-24 15:36:31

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

### Page Refresh
- Every page of `Rule-Implementation/` is refreshed from the rules as they stand after the restructuring and code corrections: goal, demand and enforcement of each row are checked against the current rule text and tools; every rule identifier has exactly one entry and all links resolve.
- Manual corrections already made to the pages are kept (the pages are not regenerated over them).

### Added by the operator (2027-01-01): the cross reference becomes a display
- `ShowRules` shows per rule its tag from the rule file and "Goal" and "Enforced by" from `Rule-Implementation`,
  filterable, built from these two sources each time. No hand-kept or generated index document replaces the cross
  reference.
- Checks: a rule without a row fails; a hook, test or tool named under "Enforced by" that does not exist fails.
- The link layout and the rule precedence of the cross reference move to the `Rule-Implementation` README.
- Found 2027-01-01, no row by ID: RULE-LCM-035 to 038, RULE-EFF-011, RULE-REV-015 (others may use rule names).

### Explicit Non-Goals
- Changing what any rule demands.

## 3. Open Items
- Decide whether a permanent coverage gate fails on a rule without an entry.
- Depends on CRP-443.
- Finding (CRP-443): RULE-SUB-003 names `Assert-DiskTargetSafety`; no function of that name was found.
- Finding (CRP-443): `Test-LCMIncrementalGovernance.ps1` has no automatic caller.
- Refresh item (after CRP-443): `RULE-REV-015` (added by CRP-445) has no entry in `ReviewCommitGovernancePolicy.md`.
- Refresh item: one page row has a stray space before a period (left where `(inferred)` was removed).
