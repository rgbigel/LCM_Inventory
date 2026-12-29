# Walkthrough: CRP-406 - Governed commits take the disk state; the Git index is never a state of its own

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Walkthrough CRP-406.md
Purpose: Path taken and test evidence for CRP-406.
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Walkthrough CRP-406.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-15 15:08:29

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
| `ProposalCompletion.Tests.ps1` | all passed except "commits only the remaining repositories of a completed item" (pre-existing since 2026-12-12 00:00:00, attention item) |
| Parser (Submit-ReviewResult.ps1, Complete-Review.ps1, LcmReviewCompletionAtoms.psm1, test) | 0 errors || Launcher `Invoke-LcmTask.ps1`: real "Initialize ADMINMODE" from the root and from `BootEntryManager` (exit 0); unknown tool, folder outside the git root (skip messages); readiness at the root for `LCM_Supervision` (ran, passed); switch and named pass-through and positional pass-through (scratch tool) | OK after two fixes (array splat did not bind `-DiagnosticOnFailure`; positional value taken by the launcher - `PositionalBinding = $false`) |
| `.vscode` JSON parse; absolute in-root paths in `.vscode` | OK; 0 (was 5); `LCM_Inventory` in `tasks.json`: 0 (was 6) |

## Revision 1 (2026-12-15 00:00:00): checkpoint commits

Path taken:
- Operator 2026-12-15 00:00:00 `do 406` after Specification section 3 (Gate 1 accepted by `do`).
- Found while answering the operator: `Invoke-LCM_GoodNight.ps1` committed only a hard-coded list of 11 repositories; that is why `MSG file conversion/.gitignore` (BUG-407 ignore entry) and `LCM_Supervision` stayed uncommitted after the 2026-12-14 00:00:00 GoodNight. Fixed here (all repositories), since "not forget the state" is the GoodNight goal of this revision.
- `-Preview` defect (item 7): the refusal sits before `Set-LCMMode` / `Set-TestingMode` and the `ACTION_DISPATCH` log line, so nothing changes.
- Not changed (Non-Goal): `Invoke-LCM_Push.ps1` `git push --no-verify` (push, not commit); the completion tool's refusal of repository names with spaces (`Register-LcmCrossRepositoryReviewObligation` ValidatePattern) - after this revision GoodNight checkpoints such repositories, the review-acceptance path is unchanged.

Test evidence (2026-12-15 12:26:10):
- `Invoke-Pester tests/CheckpointCommit.Tests.ps1`: Passed=6 Failed=0 (checkpoint passes gate without authorization; checkpoint skips version gate for an LCM core name; normal commit still `REVIEW GATE BLOCKED`; GoodNight repository set = Git_Repositories, LCM_AI, MSG file conversion, Plain (dot folder and non-repository excluded); no `git commit --no-verify` command in GoodNight or Push (AST); `-Preview reinstate` refuses, `cm_activity.log` unchanged).
- `Invoke-Pester tests/MacriumBcrReview.Tests.ps1, tests/Test-LcmPushRequalification.Tests.ps1`: Passed=24 Failed=0.
- Parser: `Invoke-LCM_GoodNight.ps1`, `Invoke-LCM_Push.ps1`, `Test-ReviewCommitGate.ps1`, `Invoke-ProposalAction.ps1`: 0 errors.
- `lcm_rule_drift.py --update-hashes`: 5 rows updated, no drift. `Test-LCMRuleHealth.ps1`: exit 0, all repositories in compliance.
- `lcm_doc_check.py gate --repo LCM_Inventory --repo LCM_AI --items CRP-406`: exit 0.
- Live test (operator): next GoodNight commits every repository with changes without `--no-verify`; `git log -1` in `MSG_file_conversion` (renamed from `MSG file conversion` 2026-12-15 00:00:00, operator) shows the GoodNight message.

## Revision 2 (2026-12-15 00:00:00)

- Trigger: the CRP-406 publish with `-Repositories Git_Repositories,LCM_AI,LCM_Inventory` marked CRP-371, CRP-398, BUG-407, BUG-409 pushed while 7 repositories still held their accepted commits; the operator then published them (second push).
- `Invoke-Pester tests/LCM_PushEligibility.Tests.ps1, tests/CheckpointCommit.Tests.ps1`: Passed=24 Failed=0.
- `Invoke-Pester tests/*Push*.Tests.ps1` (eligibility + requalification): Passed=27 Failed=0.
- Parser: `Invoke-LCM_Push.ps1`, `LCM_PushEligibility.psm1` 0 errors.
- `lcm_doc_check.py gate --repo LCM_Inventory --items CRP-406`: exit 0.
- Live test (operator Q8 a, 2026-12-15 00:00:00): `MSG_file_conversion` (non-governed, BUG-407 `.gitignore` entry) is a remaining repository of CRP-406 (review obligation `CRP-406::MSG_file_conversion`); after "accept 406", `PUBLISH` with `-Repositories LCM_Inventory` must report "Push widened to the repositories of the completed items: MSG_file_conversion", and CRP-406 becomes `pushed` only after that repository is on its remote.
- Completion (2026-12-15, fixed inside the item): (1) `Complete-Review.ps1` 10.8.15 resolves a repository's review obligation right after its commit also while the item is open (the MSG_file_conversion commit 9cf23c7 left it open and LCM_AI refused "blocking 1 - REVIEW"); (2) `Submit-ReviewResult.ps1` 10.8.13 returns its receipt also when the content was already committed, so the rerun resolved the obligation with the existing HEAD; (3) version alignment (RULE-REV-007 (4)): `Update-ToolCatalog.ps1` wrote `Version: 10.0.1` into `docs/README.md`, now 10.8.16. `tests/ProposalCompletion.Tests.ps1` aligned to BUG-399 (remaining repository of a completed item: `SkipLifecycleSynchronization` True). Tests: Submit-related 32/32, ProposalCompletion 8/8. Commits: MSG_file_conversion 9cf23c7, LCM_AI 4644223, LCM_Inventory a5e0886.

## Revision 3 (2026-12-15 00:00:00)

- Revision 2 publish: `-Repositories LCM_Inventory` widened to LCM_AI ("Push widened to the repositories of the completed items (CRP-406 revision 2): LCM_AI"); LCM_AI and LCM_Inventory pushed; CRP-406 pushed 14:40:10. Before that, the single-name push crashed (`.Count` under StrictMode) and LCM_AI was unknown to the item (no obligation for repositories committed while the item was open); both fixed here, CRP-406 LCM_AI obligation backfilled (4644223).
- DryRun `-Repositories MSG_file_conversion`: "Would create the private remote rgbigel/MSG_file_conversion and push 3 commit(s)".
- DryRun without list: 7 remotes would be created (InstallFonts, MacriumTemplateUpdater, MSG_file_conversion, NextBootTray, OutlookVBAConversion, ReEnableRadeonRx580, TimeStamper); SystemConfiguration held.
- `Invoke-Pester` LCM_PushEligibility, ProposalCompletion, CheckpointCommit: Passed=34 Failed=0. Parser 0 errors.
- Live test (operator, PUBLISH after acceptance): the 7 private remotes appear on GitHub and the repositories are pushed with upstream.

## Revision 4 (2026-12-15 00:00:00)

- Revision 3 publish: MSG_file_conversion, OutlookVBAConversion, ReEnableRadeonRx580 got new private remotes and were pushed with upstream (live test passed); CRP-406 and CRP-408 pushed. InstallFonts, MacriumTemplateUpdater, NextBootTray, TimeStamper refused ("fetch first"): existing GitHub repositories, no common history (remote-only 1/4/19/2 commits).
- NextBootTray switched to private (`gh repo edit --visibility private`), verified PRIVATE.
- DryRun `-OverwriteRemote` on the four: targets listed with their local commits; `-Repositories LCM_AI -OverwriteRemote` refused ("never applies to the LCM core").
- Real run (operator Q11 b): all four "+ ... main -> main (forced update)", upstream set; LCM_AI pushed along.
- Found on the way and fixed before the real run: the upstream-setting push argument overrode the forced push (order); now `--force-with-lease -u` for overwritten repositories.
- `Invoke-Pester tests/LCM_PushEligibility.Tests.ps1`: Passed=21 Failed=0. Parser 0. Drift check OK, Test-LCMRuleHealth exit 0.
- Publish readiness (operator 2026-12-15 00:00:00): general check of all 17 repositories published today: 14 passed; LCM_Supervision (empty `scratch/`, removed), root (scope error: scanned child repositories; own files: `testResults.xml`, deleted and ignored), OutlookVBAConversion (58 converted VBA `.py`, open). After the scope correction the root passes.
- Rule RULE-LCM-013 item 4 written (canonical 10.8.9, adapter 10.8.10, AGENTS.md, cross-reference 10.8.11, drift hashes, drift OK). Step 4a in `Invoke-LCM_Push.ps1`; DryRun: "[PUBLISH CHECK] [LCM_Inventory] general readiness passed" before the push line.
- `Invoke-Pester` LCM_PushEligibility (23), CheckpointCommit, ProposalCompletion: Passed=37 Failed=0 (incl. nested-repository scope test in a throwaway repository).