# Walkthrough: CRP-405 - LCM method version is major.minor; patch digit per component within the release

Module: docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Walkthrough CRP-405.md
Purpose: Path taken and test evidence for CRP-405.
Path: LCM_Inventory/docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Walkthrough CRP-405.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-13 16:44:27

---

## 1. Path Taken

- Gate 1: Q1 A (release resets the patch digit), Q2 A (alignment keeps the patch digit), DOIT (operator 2026-12-13 00:00:00).
- Consumers of `.agents/version.json` checked before changing it to `10.8` (Specification section 3).
- Gate rewritten from "LCM_AI main documents = maximum component version" to "every component of an LCM core repository within `M.m`"; callers extended to all five core repositories; the old tests (derived from the BUG-342 rule) replaced by tests of the new rule.
- Interruption (operator): CRP-339 compact rule material updated for CRP-405 and the BUG-404 dot-folder principle (Specification CRP-339 section 4, `Rule_Analysis/02`, `03`).
- Alignment by a session script (dry run 363 lines, then 362 applied after exempting `.agents/ACTIVE_SESSION.md`); first gate run found three more cases, fixed: JSDoc header lines (parser), `(LCM Baseline: 10.0.0)` suffix in LCM_Supervision core documents (dropped), `10.8.0-DEPRECATED` (SemVer suffix accepted).
- Rule alignment touched all 21 canonical rule files (version line only); adapters' `Source:` versions re-synced (18) and the hash table updated; drift check clean.
- Observed, not changed: the root repository tracks `LCM_Tools/docs/{Architecture,Implementation,Requirements}.md` and `LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1` (shown changed in both repositories); `Submit-ReviewResult.ps1` declares its version at line 61, outside the gate's 30-line window.
- COMPLETE (Gate 2 accepted): root committed `03ff86f`; LCM_AI refused by the gate itself - Submit-ReviewResult passes the relative path `LCM_AI`, the gate derived an empty workspace root. Fixed in the gate (resolve the path first) with a test; the 103 staged LCM_AI paths of the failed attempt were unstaged (index only) before the rerun.
- Commit note: the 21 rule files are staged rule paths; review submission requires ADMINMODE (RULE-REV-011).

## 2. Test Evidence (2026-12-13 16:44:27)

| Check | Result |
|:---|:---|
| `LcmPackageVersion.Tests.ps1` (10 tests: relative repository path, patch digits within M.m, outside M.m named, three-digit authority, staged vs working tree, exempt paths / line 30 / top-level JSON, JSON meta version, JSDoc / hash / SemVer suffix, malformed, core list) | 10 passed |
| `Assert-LcmPackageVersion -WorkingTree` | LCM_AI 112, LCM_Inventory 222, LCM_Shared 16, LCM_Supervision 5, LCM_Tools 39 components, all within 10.8 |
| Syntax gate over every changed file (181 ps1, 42 psm1, 12 py, 4 json, 127 md, js/css/html) | 0 errors except 2 daemon class files with type-resolution messages identical at HEAD (RULE-PS-020) |
| Version-related suites (LcmDisplayVersion, LcmMajorCleanup, ProposalScaffold, FailureModeAnalysis, ShowFailureAnalysis) | 47 passed, 3 failed - all three pre-existing stale expectations of `10.0.1` (FailureModeAnalysis 2 known; ShowFailureAnalysis template title expected v10.0.1, was v10.2.1 before, v10.8.1 now) |
| `lcm_rule_drift.py` | no drift |
| `lcm_doc_check.py gate` (5 repositories, CRP-405) | exit 0 (LCM_Shared, LCM_Tools by the bundle statement) |
| `lcm_junction_guard.py --check` | OK |