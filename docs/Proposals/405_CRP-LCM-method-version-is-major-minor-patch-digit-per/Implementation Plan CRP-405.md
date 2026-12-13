# Implementation Plan: CRP-405 - LCM method version is major.minor; patch digit per component within the release

Module: docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Implementation Plan CRP-405.md
Purpose: Concrete changes per file for CRP-405.
Path: LCM_Inventory/docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Implementation Plan CRP-405.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-13 16:43:34

---

| Repository | Path | Change |
|:---|:---|:---|
| LCM_AI | `.agents/rules/ReviewCommitGovernancePolicy.md` | RULE-REV-007 item 1: LCM method version `M.m`, per-component patch, release resets patch, exemptions, enforcement |
| LCM_AI | `.agents/rules/DocumentationStandardsPolicy.md` | RULE-DOC-005 item 2: release and commit arithmetic |
| LCM_AI | `.agents/rules/InvariantRules.md` | `single-commit-version-increment-invariant` |
| LCM_AI | `.claude/rules/` (3 projections, 18 `Source:` versions), `.claude/translation/CANONICAL_HASHES.md` | adapter sync, `lcm_rule_drift.py --update-hashes` |
| LCM_AI | `docs/LCM-Rules-Cross-Reference.md`, `docs/Requirements.md`, `docs/Implementation.md`, `README.md` | rule summary, method version requirement, gate description, baseline `10.8` |
| LCM_AI | `.agents/version.json`, `.agents/ACTIVE_CONTEXT.md` | method version `10.8` |
| Git_Repositories (root) | `AGENTS.md` | quick reference row `RULE-REV-007` |
| LCM_Inventory | `modules/LcmPackageVersion.psm1`, `tests/LcmPackageVersion.Tests.ps1` | gate: every component of an LCM core repository within `M.m`; 9 tests |
| LCM_Inventory | `tools/Submit-ReviewResult.ps1`, `tools/Test-ReviewCommitGate.ps1` | gate for every LCM core repository |
| LCM_Inventory | `docs/Implementation.md` | module row |
| LCM_Inventory | `docs/Proposals/339_*` | CRP-339 compact rules (pilot `RULE-REV-007`, cross-reference rows, dot-folder principle of BUG-404) |
| all five LCM core repositories | 362 component header lines | alignment to `10.8.p` (patch kept, Q2 A) |