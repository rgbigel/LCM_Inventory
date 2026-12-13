# Walkthrough: CRP-406 - Governed commits take the disk state; the Git index is never a state of its own

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Walkthrough CRP-406.md
Purpose: Path taken and test evidence for CRP-406.
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Walkthrough CRP-406.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-13 16:59:24

---

## 1. Path Taken

- Trigger: CRP-405 COMPLETE, attempt 1 failed after staging 103 LCM_AI paths; attempt 2 refused ("no committable RHS worktree changes") because Submit-ReviewResult only looked at unstaged and untracked paths unless `-StagedOnly` was set; the index had to be reset by hand.
- Q1 A: `-StagedOnly` retired (operator: the root of the problem). No test, rule or main document referred to it; only Complete-Review.ps1 passed it on.
- The path selection moved into the atom `Get-LcmCommitPathSet` (RULE-PS-025) so it is testable against real Git repositories.
- Excluded index leftovers: administrative data stays staged (BUG-395: committed with every commit); other excluded paths are taken back out with `git reset -q -- <path>` (index only).
- History notes of BUG-399 kept and marked retired (comment preservation).

## 2. Test Evidence (2026-12-13 16:59:24)

| Check | Result |
|:---|:---|
| `CommitPathSet.Tests.ps1` (empty index; everything staged after a failed attempt; partly staged; excluded leftover; Submit uses the atom and no `-StagedOnly`) | 5 passed |
| `ReviewStagingIgnoredDirectory.Tests.ps1` (BUG-360 tolerance unchanged) | passed |
| `ProposalCompletion.Tests.ps1` | all passed except "commits only the remaining repositories of a completed item" (pre-existing since 2026-12-12, attention item) |
| Parser (Submit-ReviewResult.ps1, Complete-Review.ps1, LcmReviewCompletionAtoms.psm1, test) | 0 errors || Launcher `Invoke-LcmTask.ps1`: real "Initialize ADMINMODE" from the root and from `BootEntryManager` (exit 0); unknown tool, folder outside the git root (skip messages); readiness at the root for `LCM_Supervision` (ran, passed); switch and named pass-through and positional pass-through (scratch tool) | OK after two fixes (array splat did not bind `-DiagnosticOnFailure`; positional value taken by the launcher - `PositionalBinding = $false`) |
| `.vscode` JSON parse; absolute in-root paths in `.vscode` | OK; 0 (was 5); `LCM_Inventory` in `tasks.json`: 0 (was 6) |