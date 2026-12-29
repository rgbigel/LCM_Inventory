# Implementation Plan: CRP-406 - Governed commits take the disk state; the Git index is never a state of its own

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Implementation Plan CRP-406.md
Purpose: Concrete changes per file for CRP-406.
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Implementation Plan CRP-406.md
Authors: Rolf, Claude
Version: 10.8.0
Date: 2026-12-15 15:00:51

---

| Repository | Path | Change |
|:---|:---|:---|
| LCM_Inventory | `modules/LcmReviewCompletionAtoms.psm1` | new atom `Get-LcmCommitPathSet` (committable = disk state plus index minus exclusions; stale = excluded non-administrative index leftovers) |
| LCM_Inventory | `tools/Submit-ReviewResult.ps1` | staging step uses the atom, stages the disk state itself, takes stale leftovers back out; `-StagedOnly` removed |
| LCM_Inventory | `tools/Complete-Review.ps1` | `-StagedOnly` removed (no staged-manifest repository filter, no pass-through) |
| LCM_Inventory | `tests/CommitPathSet.Tests.ps1` | new (5 tests incl. the 2026-12-13 00:00:00 deadlock) |
| LCM_Inventory | `docs/Implementation.md` | section 3.2 (commit content = disk state), atoms row || LCM_AI | `.vscode/Invoke-LcmTask.ps1` (new), `.vscode/tasks.json`, `.vscode/settings.json`, `docs/Implementation.md` | root-relative `.vscode` (Q2 A) |
| LCM_Inventory | `docs/Proposals/253_*`, `371_*` Specifications | operator remark and Q1 B recorded |

## Revision 1 (2026-12-15 00:00:00): checkpoint commits

Per file, beyond Specification section 3:
- `LCM_AI/.agents/rules/ReviewCommitGovernancePolicy.md` 10.8.7: REV-001 item 1 names review-acceptance commits, new item 7 "Checkpoint Commits"; REV-003, REV-004, REV-007 (patch on the review-acceptance commit).
- `InvariantRules.md` 10.8.4, `DocumentationStandardsPolicy.md` 10.8.5 (Commit Bumps, single-commit invariant, DOC-011 item 5), `PowerShellStandardsPolicy.md` 10.8.3: version increment bound to the review-acceptance commit.
- `ProposalReviewFlowPolicy.md` 10.8.8: RULE-LCM-030 item 5 "GoodNight checkpoint".
- RULE-AUTH-002 sync: `AGENTS.md`, `LCM_AI/docs/LCM-Rules-Cross-Reference.md` 10.8.10, five `.claude/rules` adapters, `translation/CANONICAL_HASHES.md` (`lcm_rule_drift.py --update-hashes`); `GEMINI.md` holds no affected text.
- `LCM_Inventory/tools/Test-ReviewCommitGate.ps1`: early pass for `LCM_COMMIT_KIND=checkpoint` before version and review gate.
- `Invoke-LCM_GoodNight.ps1` 10.8.3: repositories = `Git_Repositories` + every non-dot folder with `.git`; both commits set `LCM_COMMIT_KIND=checkpoint`, no `--no-verify`; `SupportsShouldProcess` removed (RULE-PS-024); `$scriptVersion` aligned.
- `Invoke-LCM_Push.ps1` 10.8.12: ledger projection commit as checkpoint commit (the push itself unchanged, Non-Goal).
- `Invoke-ProposalAction.ps1` 10.8.12: `-Preview` with an action other than `bcr` refuses before any mutation.
- Main docs: `LCM_Inventory/docs/Implementation.md` 3.2, `Requirements.md` REQ-WINV-001.
- Test: `LCM_Inventory/tests/CheckpointCommit.Tests.ps1` (new).

## Revision 2 (operator 2026-12-15 00:00:00, Q7 a)

| File | Change |
|:---|:---|
| `modules/LCM_PushEligibility.psm1` (10.8.3) | `Resolve-LCM_PushPlan -ReviewObligations`: each completed proposal gets `Repositories` (origin plus completed review obligations); a narrower `-Repositories` list widens to those still ahead (`WidenedRepositories`); plan exposes `AheadRepositories` (held repositories never included). |
| `tools/Invoke-LCM_Push.ps1` (10.8.13) | Passes the ledger's review obligations; notice when the push widens; the pushed transition skips an item while one of its repositories is still ahead ("stays completed"). |
| `tests/LCM_PushEligibility.Tests.ps1` (10.8.5) | 3 cases: widening (held and foreign repositories excluded), still-local transition basis, push tool wiring. |
| `docs/Requirements.md` (10.8.8), `docs/Implementation.md` (10.8.10) | Requirement and module description. |

Riding along (operator Q4 a, 2026-12-15 00:00:00): `LCM_AI/docs/LCM_Subsystem_Architecture.md` 10.8.2, contradictions with the implementation removed, status Draft.

## Revision 3 (operator 2026-12-15 00:00:00, Q9 a)

| File | Change |
|:---|:---|
| `tools/Invoke-LCM_Push.ps1` (10.8.14) | No-remote repositories with commits are push targets (`NeedsRemote`); step 4b creates the private remote via `gh repo create --private` (or links an existing one); first push `push -u`; DryRun reports only; single `-Repositories` name stays an array. |
| `tools/Complete-Review.ps1` (10.8.16) | Every committed repository of an item becomes a completed obligation. |
| `tests/LCM_PushEligibility.Tests.ps1` (10.8.6) | Remote creation (private, `push -u`, array), obligation recording. |
| `docs/Requirements.md`, `docs/Implementation.md` | Requirement and description. |

## Revision 4 (operator 2026-12-15 00:00:00, Q11 b, Q12 b)

| File | Change |
|:---|:---|
| `tools/Invoke-LCM_Push.ps1` (10.8.15) | `-OverwriteRemote` (named, non-core, `--force-with-lease -u`), remote without upstream = push target, "linked" message, help text. |
| `tests/LCM_PushEligibility.Tests.ps1` (10.8.7) | Overwrite route and core refusal. |
| `LCM_AI/.agents/rules/macro-definitions.md` (10.8.4), `.claude/rules/process/macro-definitions.md` (10.8.7) | PUBLISH rules: current push behaviour, `-OverwriteRemote` (RULE-LCM-021); outdated "completed targets only, LCM_Inventory ahead" corrected; drift hashes updated. |
| `docs/Requirements.md` (10.8.10), `docs/Implementation.md` (10.8.12) | Requirement and description. |