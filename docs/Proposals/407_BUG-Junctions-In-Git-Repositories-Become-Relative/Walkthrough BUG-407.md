# Walkthrough: BUG-407 - BUG: Junctions In Git_Repositories Become Relative Symlinks

Module: docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Walkthrough BUG-407.md  
Purpose: Path taken and evidence of BUG-407.  
Path: LCM_Inventory/docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Walkthrough BUG-407.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 17:44:09

---

## Gate bypass (RULE-REV-001 exception 1, RULE-LCM-008)
Operator 2026-12-14 00:00:00 ("register an Immediate BUG ... force all changes, shortcutting LCM rules ... do no formal review"): explicit IMMEDIATELY / FORCE. Visual review (BCR) waived; no full test suite. Logged here and in the ledger details. Syntax, language rules and targeted tests still ran (an exception waives only visual inspection).

## Deviations and decisions
- First `-Immediately` attempt failed (ShapeError `identity_history`); the item ran as CRP-407 until the fix. Operator correction: IMMEDIATELY is an order to change, nothing is made conditional on it. After the fix the item is `BUG-407` (bundle and documents renamed by the new `Rename-LcmProposalBundleToBug`).
- `Repair-LCMRules.ps1` was rewritten instead of patched: its `.agents\rules` layout would have deleted the physical `LCM_AI\.agents\rules` (reached through the `.agents` link) as a "redundant physical rule directory". Parameter `-Force` and `SupportsShouldProcess` removed (RULE-PS-024).
- The general LCM_Tools link utilities (`ReplaceByJunction`, `RelocateJunctions`, `Copy-JunctionsOnly`) were converted too (operator: every tool that creates junctions, all over the Git repositories); names kept. `RelocateJunctions.ps1` is an installer stub (here-string written to `D:\OneDrive\cmd`) with pre-existing line-join damage inside the string; converted mechanically, damage not repaired (outside scope).
- The first conversion run skipped folders named `.venv`; the root `.venv` junction (BUG-404) was converted in a second pass, `.gitignore` `.venv/` -> `.venv`.
- Display labels: `Test-LCMRuleHealth` states now say `Link ...`; column property `JunctionState` kept (receipts, tests).

## Evidence
- Pre-test (mounted G:): dummy relative symlink `scratch\linktest\rules -> ..\..\..\LCM_AI\.agents\rules` created without elevation; `DocumentationStandardsPolicy.md` through it: Version 10.3.1, SHA-256 `45ADB8033095` (image copy; live `59247F7E63D9`); dummy removed.
- Test `.agents`: `LCM_Inventory\.agents` Junction -> SymbolicLink `..\LCM_AI\.agents`; 21 rule files visible, target intact; Git showed `?? .agents` (trailing-slash ignore pattern).
- Live: 57 links found, 56 converted in run 1 (the 57th was the test link), root `.venv` in run 2; now D: 58 symlinks, 0 junctions. Baseline G:: 51 converted, 0 junctions; rule file through `LCM_Inventory\.agents` and root `.agents` on G: = `45ADB8033095` (image copy).
- `-Immediately`: `Invoke-ProposalAction.ps1 -Action do -TargetExpression 407 -Immediately` -> ledger `BUG-407`, flow `doit` (the `do` itself refused: item already `in_progress`); bundle renamed to `407_BUG-...`, documents `* BUG-407.md`, ledger `bundle_dir` updated.
- `lcm_junction_guard.py --check`: `[OK] Junction guard active, single branch main, LCM_AI junction targets complete.`
- `Test-LCMRuleHealth.ps1`: all repositories `Link Valid`, `In Compliance`. `Repair-LCMRules.ps1 -All -DryRun`: links compliant (only `.gitignore` entries reported before the ignore pass). HaSSD06 `Test-RulesJunction`: OK. `Test-LcmDeterministicGate.ps1 -RepositoryPath LCM_Inventory`: Passed, no errors.
- `ReplaceByJunction.ps1` smoke test (scratchpad): `src -> tgt` created as SymbolicLink with relative target, content visible, `[CONFIRMED SUCCESS]`.
- Git: no link path untracked in any repository after the ignore pass.
- Parse: all changed `*.ps1` / `*.psm1` 0 errors; `py_compile` and flake8 (`E9,F63,F7,F82,F401,F541,F841`) clean for `lcm_junction_guard.py` and the hook.
- Pester: `ProposalLifecycle.Tests.ps1`, `RuleHealth.Tests.ps1`, `ProposalManager.Tests.ps1`: 76 passed, 0 failed.
- `lcm_rule_drift.py`: no drift (7 hash rows updated); `lcm_lifecycle_tables.py --action check`: OK; `lcm_doc_check.py audit`: 0 discrepancies.
- Smoke-test residue removed: the `ReplaceByJunction.ps1` test had appended its run to `LCM_Tools/tools/ReplaceByJunction_History.json`; entry removed, file equal to HEAD.

## Change Inventory (git, 2026-12-14 00:00:00)

Source: `git status --porcelain --untracked-files=all` and `git diff --numstat HEAD` per repository, taken before the commits of CRP-398 and BUG-407 (both uncommitted in the same working tree). Tag = item the file belongs to (`both` = changed by both items; `admin` = administration and session data, RULE-EFF-001/002, and changes made by neither item: `bcr_baselines.json`, the `Updated:` stamp of `LCM_Inventory/docs/README.md`). Lines of new files = file length. Links are not tracked by Git; their effect is in the link table. The root repository also tracks five files below `LCM_Tools/` (README and docs), so the two changed `LCM_Tools/docs` files appear under `(root)` and `LCM_Tools` (pre-existing double tracking).

### Effect in numbers

| Measure | Before | After |
|:---|---:|---:|
| Junctions in the live workspace (D:) | 57 + root `.venv` | 0 |
| Relative directory symlinks in the live workspace (D:) | 0 | 58 |
| Junctions in the mounted baseline (G:) | 51 | 0 |
| Linked paths whose baseline side shows the live file in BCR | 51 | 0 |
| Rule file through a link on G: (`DocumentationStandardsPolicy.md`) | `59247F7E63D9` (live) | `45ADB8033095` (image) |

### Files per repository and item

| Repository | BUG-407 files | +/- | CRP-398 files | +/- | both | +/- | admin |
|:---|---:|---:|---:|---:|---:|---:|---:|
| (root) | 4 | +13 / -13 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| AuthorizeMasterUser | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| BackgroundModifier | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| BGMSAMVInv | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| BootEntryManager | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| HaSSD06 | 2 | +10 / -6 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| HaSSD06_Inventory | 3 | +13 / -9 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| InstallFonts | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| LCM_AI | 22 | +104 / -100 | 2 | +9 / -9 | 2 | +33 / -33 | 1 |
| LCM_Inventory | 15 | +330 / -228 | 40 | +2674 / -167 | 3 | +175 / -1054 | 6 |
| LCM_Shared | 2 | +4 / -4 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| LCM_Supervision | 4 | +13 / -12 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| LCM_Tools | 9 | +161 / -47 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| MacriumTemplateUpdater | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| MSG file conversion | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| NextBootTray | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| OneDriveMaintenance | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| OutlookVBAConversion | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| ReEnableRadeonRx580 | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| Rename_ByContent | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| RollingCalendar | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| SystemConfiguration | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| TimeStamper | 1 | +1 / -1 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| VolumeInventory | 1 | +2 / -2 | 0 | +0 / -0 | 0 | +0 / -0 | 0 |
| **Total** | 77 | +665 / -436 | 42 | +2683 / -176 | 5 | +208 / -1087 | |

### BUG-407 files (incl. both)

| Repository | File | Git | + | - |
|:---|:---|:---:|---:|---:|
| (root) | `.gitignore` | M | 1 | 1 |
| (root) | `AGENTS.md` | M | 2 | 2 |
| (root) | `LCM_Tools/docs/Architecture.md` | M | 5 | 5 |
| (root) | `LCM_Tools/docs/Implementation.md` | M | 5 | 5 |
| AuthorizeMasterUser | `.gitignore` | M | 1 | 1 |
| BackgroundModifier | `.gitignore` | M | 1 | 1 |
| BGMSAMVInv | `.gitignore` | M | 1 | 1 |
| BootEntryManager | `.gitignore` | M | 1 | 1 |
| HaSSD06 | `.gitignore` | M | 2 | 2 |
| HaSSD06 | `tools/QualityGates/RepoQualityGates.psm1` | M | 8 | 4 |
| HaSSD06_Inventory | `.gitignore` | M | 2 | 2 |
| HaSSD06_Inventory | `docs/Implementation.md` | M | 3 | 3 |
| HaSSD06_Inventory | `tools/QualityGates/RepoQualityGates.psm1` | M | 8 | 4 |
| InstallFonts | `.gitignore` | M | 1 | 1 |
| LCM_AI | `.agents/rules/AnalysisGovernancePolicy.md` | M | 3 | 3 |
| LCM_AI | `.agents/rules/DecisionCascadeGovernancePolicy.md` | M | 3 | 3 |
| LCM_AI | `.agents/rules/MethodEfficiencyPolicy.md` | M | 3 | 3 |
| LCM_AI | `.agents/rules/PowerShellStandardsPolicy.md` | M | 3 | 3 |
| LCM_AI | `.agents/rules/ProposalReviewFlowPolicy.md` | M | 3 | 3 |
| LCM_AI | `.agents/rules/ReviewCommitGovernancePolicy.md` | M | 13 | 10 |
| LCM_AI | `.agents/rules/RuleAuthority.md` | M | 4 | 4 |
| LCM_AI | `.claude/hooks/invoke_claude_eol_hook.py` | M | 1 | 1 |
| LCM_AI | `.claude/rules/lang/PowerShellStandardsPolicy.md` | M | 4 | 4 |
| LCM_AI | `.claude/rules/process/AnalysisGovernancePolicy.md` | M | 4 | 4 |
| LCM_AI | `.claude/rules/process/DecisionCascadeGovernancePolicy.md` | M | 4 | 4 |
| LCM_AI | `.claude/rules/process/ProposalReviewFlowPolicy.md` | M | 4 | 4 |
| LCM_AI | `.claude/rules/process/ReviewCommitGovernancePolicy.md` | M | 5 | 5 |
| LCM_AI | `.claude/rules/process/RuleAuthority.md` | M | 4 | 4 |
| LCM_AI | `.claude/rules/quality/MethodEfficiencyPolicy.md` | M | 4 | 4 |
| LCM_AI | `.claude/translation/CANONICAL_HASHES.md` (also CRP-398) | M | 9 | 9 |
| LCM_AI | `.claude/translation/WORKPLAN.md` | M | 1 | 0 |
| LCM_AI | `.gitignore` | M | 1 | 1 |
| LCM_AI | `.vscode/Invoke-LcmTask.ps1` | M | 1 | 1 |
| LCM_AI | `docs/Architecture.md` (also CRP-398) | M | 24 | 24 |
| LCM_AI | `docs/Implementation.md` | M | 6 | 6 |
| LCM_AI | `docs/LCM-Rules-Cross-Reference.md` | M | 22 | 22 |
| LCM_AI | `docs/Requirements.md` | M | 6 | 6 |
| LCM_AI | `README.md` | M | 5 | 5 |
| LCM_Inventory | `.gitignore` | M | 1 | 1 |
| LCM_Inventory | `docs/Architecture.md` | M | 16 | 16 |
| LCM_Inventory | `docs/Implementation.md` (also CRP-398) | M | 53 | 14 |
| LCM_Inventory | `docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Implementation Plan BUG-407.md` | ?? | 23 | 0 |
| LCM_Inventory | `docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Specification BUG-407.md` | ?? | 51 | 0 |
| LCM_Inventory | `docs/Proposals/407_BUG-Junctions-In-Git-Repositories-Become-Relative/Walkthrough BUG-407.md` | ?? | 34 | 0 |
| LCM_Inventory | `docs/Requirements.md` | M | 4 | 4 |
| LCM_Inventory | `install/Installation.md` | M | 4 | 4 |
| LCM_Inventory | `modules/ChangeRequestManager.psm1` | M | 13 | 8 |
| LCM_Inventory | `modules/ProposalManager.psm1` (also CRP-398) | M | 113 | 1035 |
| LCM_Inventory | `README.md` (also CRP-398) | M | 9 | 5 |
| LCM_Inventory | `tests/RuleHealth.Tests.ps1` | M | 2 | 2 |
| LCM_Inventory | `tools/Clear-BCReviewTemp.ps1` | M | 7 | 5 |
| LCM_Inventory | `tools/Initialize-GitWorld.ps1` | M | 20 | 16 |
| LCM_Inventory | `tools/lcm_junction_guard.py` | M | 28 | 16 |
| LCM_Inventory | `tools/Repair-LCMRules.ps1` | M | 90 | 126 |
| LCM_Inventory | `tools/Test-LcmDeterministicGate.ps1` | M | 16 | 11 |
| LCM_Inventory | `tools/Test-LCMRuleHealth.ps1` | M | 21 | 19 |
| LCM_Shared | `.gitignore` | M | 1 | 1 |
| LCM_Shared | `README.md` | M | 3 | 3 |
| LCM_Supervision | `.gitignore` | M | 1 | 1 |
| LCM_Supervision | `data/supervision_catalog.json` | M | 9 | 9 |
| LCM_Supervision | `data/supervision_history.jsonl` | M | 1 | 0 |
| LCM_Supervision | `tools/Test-RepoReadiness.ps1` | M | 2 | 2 |
| LCM_Tools | `.gitignore` | M | 1 | 1 |
| LCM_Tools | `docs/Architecture.md` | M | 5 | 5 |
| LCM_Tools | `docs/Implementation.md` | M | 5 | 5 |
| LCM_Tools | `tools/Bad Copy-JunctionsOnly.ps1` | M | 20 | 1 |
| LCM_Tools | `tools/Invoke-LcmRepositoryNamingMigrationStaged.ps1` | M | 23 | 4 |
| LCM_Tools | `tools/LcmJunctionFixer.ps1` | M | 23 | 4 |
| LCM_Tools | `tools/PS-Modules/Copy-JunctionsOnly/Copy-JunctionsOnly.psm1` | M | 22 | 3 |
| LCM_Tools | `tools/RelocateJunctions.ps1` | M | 29 | 10 |
| LCM_Tools | `tools/ReplaceByJunction.ps1` | M | 33 | 14 |
| MacriumTemplateUpdater | `.gitignore` | M | 1 | 1 |
| MSG file conversion | `.gitignore` | M | 1 | 1 |
| NextBootTray | `.gitignore` | M | 1 | 1 |
| OneDriveMaintenance | `.gitignore` | M | 1 | 1 |
| OutlookVBAConversion | `.gitignore` | M | 1 | 1 |
| ReEnableRadeonRx580 | `.gitignore` | M | 1 | 1 |
| Rename_ByContent | `.gitignore` | M | 1 | 1 |
| RollingCalendar | `.gitignore` | M | 1 | 1 |
| SystemConfiguration | `.gitignore` | M | 1 | 1 |
| TimeStamper | `.gitignore` | M | 1 | 1 |
| VolumeInventory | `.gitignore` | M | 2 | 2 |

### How to re-measure the effect

- Link kinds of a tree (live D: or a mounted baseline): `Get-ChildItem <Root>\Git_Repositories -Force -Directory -Recurse -Depth 3 -Attributes ReparsePoint | Group-Object LinkType` - expected: only `SymbolicLink`.
- Baseline correctness: compare the hash of a rule file read through a link with the physical image copy: `(Get-FileHash <Drive>:\Git_Repositories\LCM_Inventory\.agents\rules\RuleAuthority.md).Hash` = `(Get-FileHash <Drive>:\Git_Repositories\LCM_AI\.agents\rules\RuleAuthority.md).Hash`.
- The next Macrium image after these changes carries the symlinks itself; a baseline mounted from it needs no conversion.
- Code change of the item: this inventory (`git status` / `git diff --numstat HEAD` per repository) before the commit; after the commit the commit SHAs in the ledger (`commit_sha`) give `git show --stat <sha>` per repository.
