# Specification: BUG-399

Module: docs/Proposals/399_BUG-Commit-routes-after-completion-and-junction-guard/Specification BUG-399.md  
Purpose: Commit routes after completion and junction guard for new repositories  
Path: LCM_Inventory/docs/Proposals/399_BUG-Commit-routes-after-completion-and-junction-guard/Specification BUG-399.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: In Review  
Date: 2026-12-09 22:30:33

```yaml
CRP-ID: BUG-399
Title: Commit routes after completion and junction guard for new repositories
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 22:30:33
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent

Found in CRP-396 (2026-12-09). (1) Submit-ReviewResult.ps1 -StagedOnly refuses once the item is completed, and Complete-Review.ps1 commits the whole worktree of each repo: no route commits only an item's own paths in its remaining repos (foreign WIP of CRP-358/397/398 in LCM_Inventory and LCM_AI would ride along). Workaround used: reinstate -Changes, then staged-only with -SkipLifecycleSynchronization, origin last. (2) The staged-only manifest rejects administrative paths (data/inventory.json, logs/cm_activity.log, docs/Proposals/_blobs/<item>/) although RULE-EFF-002 (BUG-395) requires administrative data to be committed with every commit; they stay uncommitted in LCM_Inventory. (3) A new repository gets no junction-guard patterns: the pre-push guard of Rename_ByContent reported missing /*, !/.agents/, !/.githooks/ (onboarding tool absent, CRP-298); the push itself succeeded.

- Correction of finding (1) during analysis: for a completed item, Complete-Review.ps1 already commits the remaining
  repositories (cross-repository obligation, CRP-346 R1); the defect is that it can only commit whole worktrees.
- Review: this Specification and the Walkthrough. No Implementation Plan (nothing beyond this Specification).

## 2. Gate 0 Contract

### Target State

- T1 `Complete-Review.ps1 <item> -StagedOnly` commits only the staged manifest of each repository; repositories without
  staged paths are skipped; works for open and for completed items (remaining repositories); the bookkeeping commit
  (BUG-395) still commits the administrative data the run writes.
- T2 `Submit-ReviewResult.ps1 -StagedOnly` accepts administrative data (`Test-LcmAdministrativePath`) in the staged
  manifest; other review-excluded paths (virtual environments, build output, temporary files) still refuse it.
- T3 The junction guard is set in `Rename_ByContent` (`lcm_junction_guard.py --apply`; `--check` clean); the steps a new
  repository needs are recorded as accepted learned advice until an onboarding tool exists.

### Invariants and Exit Criteria

- Without `-StagedOnly` both tools behave as before.
- Parse gate clean for both scripts; filter cases (administrative data accepted, never-commit paths refused) pass.
- `lcm_junction_guard.py --check` exit 0.

### Explicit Non-Goals

- No onboarding tool (CRP-298 scope); no change to `Test-LcmBcrExcludedPath` or `Test-LcmAdministrativePath`.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Disclosure for the Review

- `tools/Complete-Review.ps1` already carried an uncommitted CRP-358 change (`lcm_db_store.py --action purge --items`,
  header version 10.7.10, CRP-358 Implementation Choices line). The BUG-399 change is in the same file; the version
  stays 10.7.10 (one increment per commit cycle). Both changes show in the review together.

## Live Test

| # | Action | Expected | Gate 0 |
|:--|:--|:--|:--|
| 1 | Stage the CRP-396 leftovers in LCM_Inventory (`data/inventory.json`, `logs/cm_activity.log`, `docs/Proposals/_blobs/396_CRP-396/`), then `Complete-Review.ps1 CRP-396 -StagedOnly` | Only LCM_Inventory takes part; one commit with exactly the staged paths; CRP-358/397/398 work stays uncommitted | T1, T2 |
| 2 | `git push` dry run of `Rename_ByContent` (pre-push hook) | No junction guard alarm | T3 |

## Live Review Findings

- 2026-12-09 22:36:44 run 3 step 1 (Stage the CRP-396 leftovers in LCM_Inventory (`data/inventory.json`, `logs/cm_activity.log`, `docs/Proposals/_blobs/396_CRP-396/`), then `Complete-Review.ps1 CRP-396 -StagedOnly`): Checked by Claude: plan correct (only LCM_Inventory), but Submit-ReviewResult refused CRP-396 as completed: Register-LcmCrossRepositoryReviewObligation returns null for the origin repository (LCM_Inventory), so no obligation exists; nothing committed
