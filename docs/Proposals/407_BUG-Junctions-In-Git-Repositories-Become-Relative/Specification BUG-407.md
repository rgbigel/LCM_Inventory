# Specification: BUG-407

Module: docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Specification BUG-407.md  
Purpose: BUG: Junctions In Git_Repositories Become Relative Symlinks  
Path: LCM_Inventory/docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Specification BUG-407.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Review  
Date: 2026-12-14 17:44:09

```yaml
CRP-ID: BUG-407
Title: BUG: Junctions In Git_Repositories Become Relative Symlinks
Scope: LCM_Inventory, LCM_AI, LCM_Tools, LCM_Shared, LCM_Supervision, HaSSD06, HaSSD06_Inventory, workspace root, all repositories (.gitignore)
Baseline-Version: 10.8
Author: Claude
Date: 2026-12-14 17:44:09
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Absolute junction targets (`D:\Git_Repositories\LCM_AI\...`) make every junction inside a mounted Macrium baseline resolve to the live workspace, so BCR compares live against live on every junction path (`.agents`, `.githooks`, `.vscode`, `.venv`, root `.claude`, `.copilot`, `docs`, `.github\agents`, `LCM_AI\.copilot\Rules`). Only the physical `LCM_AI` folders showed the real baseline. Junctions cannot be created on the mounted volume (operator test); directory symlinks can (test 2026-12-14: relative symlink on G: resolved to the image copy).

Operator 2026-12-14: register an IMMEDIATE BUG, convert ALL junctions in `Git_Repositories` into symlinks, test only `.agents` first, no detailed tests, force all changes shortcutting LCM rules, do the same in the mounted baseline, no formal review. Second order the same day: do all corrections found ("IMMEDIATELY is an order to change, no conditions asked"); every tool that creates junctions creates symlinks, all over the Git repositories; the rules record the change; Git ignores match.

## 2. Gate 0 Contract
### Target State
Every link below `Git_Repositories` is a directory symlink with a target relative to its folder (absolute only across drives); every tool that creates links creates such symlinks, every check accepts junctions and symlinks; the rules (RULE-REV-008 item 7 and the dependent wording) record it; Git ignore entries for links carry no trailing slash; the mounted baseline resolves all links inside the image; `-Immediately` reclassifies the item to a BUG unconditionally.

### Invariants and Exit Criteria
- Link targets unchanged (same folders), content behind the links intact; no junction left on D: or G:.
- No link path appears as untracked in any repository.
- On the mounted baseline a rule file read through a link equals the image copy in `LCM_AI`.
- Rule drift check, lifecycle check and documentation audit clean; changed scripts parse; targeted tests pass.

### Explicit Non-Goals
- No BCR review (operator: no formal review); no full test suite run.
- Display texts and file names of utilities (`ReplaceByJunction`, `Update-CRJunctions`, `JunctionState` column) keep their names; only behaviour and documentation change.

## 3. Open Items
- DONE: `-Immediately` reclassification failed (`ShapeError: BUG-407.identity_history: expected object`): `identity_history` is now written as one event object; the reclassification also renames the bundle and its documents to the BUG identity; a `BUG:` title registers a BUG.
- DONE: link-creating tools create relative symlinks: `lcm_junction_guard.py`, `Repair-LCMRules.ps1` (rewritten for the `.agents` link layout; the former version would have deleted `LCM_AI\.agents\rules` as a "redundant physical folder"), `Initialize-GitWorld.ps1`, `ChangeRequestManager.psm1`, LCM_Tools `ReplaceByJunction.ps1`, `RelocateJunctions.ps1`, `Copy-JunctionsOnly.psm1`, `Bad Copy-JunctionsOnly.ps1`, `LcmJunctionFixer.ps1`, `Invoke-LcmRepositoryNamingMigrationStaged.ps1`; checks: `Test-LCMRuleHealth.ps1`, `Clear-BCReviewTemp.ps1`, HaSSD06 / HaSSD06_Inventory `RepoQualityGates.psm1`, LCM_Supervision `Test-RepoReadiness.ps1`.
- DONE: `Test-LcmDeterministicGate.ps1` checks `<repo>\.agents` (the real link) instead of `<repo>\.agents\rules`.
- DONE: rules: RULE-REV-008 item 7 (new), RULE-REV-001, RULE-LCM-004 wording, RuleAuthority discovery and child link verification, RULE-ANA-000, RULE-DEC-001 Stage 0, MethodEfficiency prerequisites, RULE-PS-014; Claude adapters, hash table, `AGENTS.md`, cross-reference, `CLAUDE.md`, WORKPLAN D-49.
- DONE: `.gitignore` entries for links without trailing slash in all repositories (incl. root `.venv`, LCM_AI `.copilot/Rules`); temporary and obsolete `.git/info/exclude` lines removed; `.githooks` stays locally excluded (BUG-395).
