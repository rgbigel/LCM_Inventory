# Specification: CRP-406

Module: docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Specification CRP-406.md  
Purpose: Governed commits take the disk state; the Git index is never a state of its own  
Path: LCM_Inventory/docs/Proposals/406_CRP-Governed-commits-take-the-disk-state-the-Git-index/Specification CRP-406.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-15 15:08:29

```yaml
CRP-ID: CRP-406
Title: Governed commits take the disk state; the Git index is never a state of its own
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-15 15:08:29
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-13 00:00:00 (during CRP-405 COMPLETE): LCM looks only at the disk, never at Git internals; Git should consider everything on disk automatically as staged. Evidence: a failed COMPLETE left 103 paths staged in LCM_AI; the rerun refused ("no committable RHS worktree changes") until the index was reset by hand.
- Review: this Specification only (Plan and Walkthrough follow after Gate 1).

## 2. Gate 0 Contract
### Target State
- A governed commit (COMPLETE / `Submit-ReviewResult.ps1`) always commits the disk state of the repository: right before the commit it stages every committable path from disk itself (changed, new and deleted files, minus BCR-excluded paths and junction-guarded paths); whatever the Git index held before (leftovers of a failed attempt, manual `git add`) has no effect.
- A failed attempt leaves nothing that blocks the next attempt; reruns need no index repair.
- The operator and the AI hosts never handle the index; "staged" is not an LCM concept.

### Invariants and Exit Criteria
- Rerun after a failed COMPLETE with a partly staged index commits the same disk state as a clean run (test).
- Deletions on disk are committed as deletions; junctioned paths and administrative exclusions keep their current treatment.
- `-StagedOnly` (BUG-399) resolved per Q1.

### Explicit Non-Goals
- No change to the review (BCR compares disk against the Macrium baseline, already disk-based); no change to push.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Gate 1 Decisions (operator 2026-12-13: "Q1 A, doit 406. that flag -stagedonly is the root of the problem.")
- Q1 = A (retired). Question was: `-StagedOnly` (BUG-399) commits a deliberately staged subset of a repository. A) retire it (the disk state is always committed whole); B) keep it as the only, explicit exception.
- Operator 2026-12-13: Git deadlocks met while completing an item are fixed inside that item; no new CRP is started for them (CRP-406 itself stays, as decided).
- Scope addition (operator 2026-12-13 00:00:00 during Gate 2, Q2 A, with CRP-371 and the CRP-253 sandbox in mind): `.vscode` text references made root-relative before COMPLETE - `settings.json` paths use `${workspaceFolder}` (dead `SharedModules` search path removed), tasks name tools only through the new launcher `.vscode/Invoke-LcmTask.ps1` (one git-root lookup, no `LCM_Inventory` path in `tasks.json`), readiness pick list = the 11 repositories with `tools/Test-RepoReadiness.ps1`. Q1 B (junctions stay, the sandbox tool redirects them) recorded in CRP-253.

## 3. Revision 1: a commit is a checkpoint, not a review statement

### Absorbed Operator Remarks
- Operator 2026-12-15: "at good night, anything non-verified (admin data) remains unverified. goodnight's goal is to "not forget" the state. Commit is a checkpoint of a state, not related to reviews (admin data). quality gates are completely different items."
- Operator 2026-12-15: "fix any rules you think are "offended" by my previous clarification and propose corrections, as part of an existig bug or crp (not a new one)."
- Settles ACTIVE_CONTEXT remark 2026-10-20 00:00:00 item 2 ("Conflicting commit routes", GoodNight `--no-verify` against the exact review authorization) and item 5 (lifecycle versus commit semantics).

### Gate 0 Contract (revision 1)
Target State:
- Two kinds of commit, one disk: a **checkpoint commit** (GoodNight, push bookkeeping, administrative data) records the disk state so that nothing is forgotten; it makes no review statement, changes no lifecycle state and no version. A **review-acceptance commit** (COMPLETE / `Submit-ReviewResult.ps1`) records a review disposition (Gate 2) for exactly its item.
- Review status lives in the ledger (`proposals.db`, review receipts), never in the commit history: unverified work stays unverified after any number of checkpoint commits.
- Quality gates (syntax, readiness, tests) are separate from both: they bind state transitions (verified, Gate 2, COMPLETE, PUSH), not checkpoint commits.

Invariants and Exit Criteria:
- The rules below say so in the same change set (RULE-AUTH-002: AGENTS.md quick reference, `LCM-Rules-Cross-Reference.md`, `.claude/rules/`, `GEMINI.md`, drift hashes).
- The pre-commit hook accepts a checkpoint commit without the review authorization and without `--no-verify`; a checkpoint commit never runs the version gate or bumps a version (test).
- A checkpoint commit of a `held` / `rejected` item leaves its state unchanged and is not refused (test).

Explicit Non-Goals:
- No change to Gate 2, BCR, COMPLETE semantics or PUSH; no change to what GoodNight commits.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Rules offended by the clarification, with proposed corrections
1. **RULE-REV-001** (ReviewCommitGovernancePolicy item 1): "Every commit of code, config, tools, ... needs a prior validated review disposition". Correction: "Every **review-acceptance commit** (COMPLETE / `Submit-ReviewResult.ps1`) needs a prior validated review disposition ... A **checkpoint commit** (GoodNight, push bookkeeping, administrative data per RULE-EFF-002) records the disk state only; it needs no disposition, makes no review statement and changes no lifecycle state."
2. **RULE-REV-003** item 2: "Committing or pushing changes in a rejected or deferred state IS FORBIDDEN unless ... forced override". Correction: "Review-acceptance commits and pushes ... forbidden ...; checkpoint commits stay allowed and leave the state `rejected` / `held` unchanged."
3. **RULE-REV-004**: precedence of REV-001..003 over background execution policies. Correction: add "precedence applies to review-acceptance commits; checkpoint commits are not review actions."
4. **RULE-REV-007** item "Commit (Patch +0.0.1): on commit completion, once per commit cycle"; **InvariantRules single-commit-version-increment-invariant** ("strictly bound to commit, not push"); **DocumentationStandardsPolicy** "Commit Bumps ... once per commit cycle"; **RULE-PS-008** "one version increment per commit cycle". Correction (all four): bind the increment to the **review-acceptance commit** of the item; checkpoint commits never increment.
5. **RULE-LCM-030** (6) / LEARNED_ADVICE "Good Night ends at Committed": consistent; add the term "checkpoint commit" to RULE-LCM-030 so GoodNight's commit has a name.
6. Tooling (no rule text): `Invoke-LCM_GoodNight.ps1` and `Invoke-LCM_Push.ps1` bookkeeping commit with `--no-verify`; target: the hook recognizes a declared checkpoint commit (e.g. `LCM_COMMIT_KIND=checkpoint`) and lets it through without skipping other hooks.

7. Found on the way (2026-12-15 00:00:00): `Invoke-ProposalAction.ps1 -Action reinstate -Preview` executed the reinstate (ledger mutation at 12:12:11, `cm_activity.log` ACTION_DISPATCH) instead of only showing it. Target: `-Preview` never mutates (test).

Review: Specification section 3 only (Gate 1).

## 4. Revision 2 (operator 2026-12-15 00:00:00, Q7 a)

Found at the CRP-406 publish: `Invoke-LCM_Push.ps1 -Repositories Git_Repositories,LCM_AI,LCM_Inventory` moved CRP-371, CRP-398, BUG-407 and BUG-409 to `pushed` although their accepted commits in LCM_Shared, LCM_Supervision, LCM_Tools, HaSSD06, HaSSD06_Inventory, OneDriveMaintenance and RollingCalendar were still local. Cause: the transition checks only the item's origin repository against the pushed set (`Invoke-LCM_Push.ps1`, "Transition only completed proposals"), not every repository that holds its accepted commits (`review_obligations.repository` / `commit_sha`).

Gate 0:
- Target state: an item becomes `pushed` only when every repository holding its accepted commits is on the remote; repositories waiting for LCM convergence are excepted (their commits stay local by design).
- A `-Repositories` list narrower than the completed items it covers widens to their repositories (lockstep, RULE-LCM-016), with a notice.
- Invariants: tooling-made bookkeeping commits are never a reason to report or block; the push itself is unchanged.
- Exit criteria: test with an item holding commits in two repositories and a push naming one: the second is pushed too, or the item stays `completed`; never `pushed` with local accepted commits.
- Non-Goals: convergence release of held repositories; push reporting layout.

## 5. Revision 3 (operator 2026-12-15 00:00:00, Q9 a)

Operator: "a push on a repo that has no remote is NORMAL: it will just create the remote"; visibility private.

Gate 0:
- Target state: PUBLISH treats a repository with commits but without a remote as a push target; it creates a private GitHub remote (owner of the `LCM_Inventory` remote, repository name = folder name; an existing GitHub repository of that name is linked instead) and the first push sets the upstream. Held repositories stay local.
- Carried along (found at the revision 2 publish): a single `-Repositories` name stays an array (StrictMode `.Count` crash); `COMPLETE` records every repository committed with an item as a completed obligation, so the revision 2 pushed check knows all repositories of the item.
- Exit criteria: DryRun lists "Would create the private remote" for every repository without a remote (held ones excepted); a single-name push runs; live: the next PUBLISH creates the 7 remotes and pushes them.
- Non-Goals: changing the visibility of existing GitHub repositories; SystemConfiguration (held until convergence).

## 6. Revision 4 (operator 2026-12-15 00:00:00, Q11 b, Q12 b)

Found at the revision 3 publish: InstallFonts, MacriumTemplateUpdater, NextBootTray, TimeStamper already existed on GitHub (2026-04..07) with histories unrelated to the local ones (local re-initialized 2026-08-21 00:00:00, "initial LCM onboarding baseline"); the push was refused, and the remote step said "created" although it linked. Operator: local overwrites (Q11 b); NextBootTray private (Q12 b, done with `gh repo edit`).

Gate 0:
- Target state: `PUBLISH -Repositories <names> -OverwriteRemote` replaces the remote history of the named repositories outside the LCM core with the local one (fetch, `--force-with-lease`, upstream set); refused without `-Repositories` and for the LCM core. A remote without upstream is a push target whose push sets the upstream. The remote step says "linked" for an existing GitHub repository.
- Exit criteria: the four repositories pushed (forced update) and tracking `origin/main`; core refusal tested.
- Non-Goals: merging the old GitHub histories (operator chose overwrite).

Revision 4 extension (operator 2026-12-15 00:00:00): "this test must be done for every repo published! add a rule if missing and safeguard that it is done. note: i said publish, not push!! they are not the same thing."
- Target state: RULE-LCM-013 item 4 - publish is not push; every PUBLISH runs the general readiness check for each repository it publishes, before remote creation or push; a failing repository is not published; no bypass. The check covers the repository's own files (the git root scanned all child repositories).
- Found by the check (2026-12-15 00:00:00): LCM_Supervision empty `scratch/` (removed); root `testResults.xml` (Pester output from 2026-10-15 00:00:00, tracked; deleted and ignored); OutlookVBAConversion 58 `scripts/*.py` (mechanically converted VBA, not compilable) - not published until fixed or excluded (operator decision).