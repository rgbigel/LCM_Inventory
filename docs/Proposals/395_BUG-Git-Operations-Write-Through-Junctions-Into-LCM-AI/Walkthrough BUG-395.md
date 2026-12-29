# Walkthrough: BUG-395 - Git Operations Write Through Junctions Into LCM_AI

Module: docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Walkthrough BUG-395.md  
Purpose: Path taken and evidence for BUG-395.  
Path: LCM_Inventory/docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Walkthrough BUG-395.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-09 20:07:52

---

## 1. Incident analysis (2026-12-09 00:00:00, read-only)

- Evidence: RollingCalendar reflog (`checkout: moving from NewStructure to main` and
  `merge NewStructure: Fast-forward`, both 2026-12-08 16:15:07); `git ls-tree 4d04cef:.agents/rules`
  = exactly the 17 deleted files; the 9 other repositories tracked nothing under `.agents/rules/` in
  their old `main`; Antigravity transcript `52ad2b52` steps 283 (operator instruction), 286 (check),
  292 (loop), final reply "zero changes to LCM methodology or tools".
- Restore: `git -C LCM_AI restore -- .agents/rules` from HEAD `0003e26`; 21 files, all hashes equal
  to `.claude/translation/CANONICAL_HASHES.md` (Check 0 OK).

## 2. Scratch replay (`scratchpad/bug395/Test-JunctionGuard.ps1`)

Repository with an old commit tracking `.agents/rules/r1.md` and a newer commit that ignores
`.agents/`; `.agents` replaced by a junction to a target with `r1=CANON`, `r2=NEWER`.

| Scenario | Unguarded | Guarded |
|:---|:---|:---|
| checkout old, then main (incident) | r1 deleted | intact (git refuses the second switch) |
| reset --hard old | r1 overwritten | intact |
| checkout -B tmp old, merge --ff-only main | r1 deleted | intact (git refuses the merge) |
| restore --source old . | r1 overwritten | r1 overwritten (residual gap, Spec open item 1) |
| checkout old -- . | r1 overwritten | r1 overwritten (residual gap, Spec open item 1) |
| restore of a normal file + commit | intact | intact |
| stash + stash pop | intact | intact |

## 3. B: guard (2026-12-09 17:1x-17:2x)

- Junction inventory: root `.agents`, `.claude`, `.copilot`, `docs`, `.github/agents`; 22 child
  repositories `.agents`; LCM_AI `.copilot/Rules` (junction to its own `.agents/rules`). Only root
  `docs/` was tracked (39 files).
- Root: `git rm -r --cached docs` (index only; `LCM_AI/docs` 39 files, 991282 bytes before and
  after); `/docs/` and `/docs` added to the root `.gitignore`.
- `lcm_junction_guard.py --apply`: guard set in 23 repositories. LCM_AI junction targets
  fingerprint before and after: 145 files `A4A0BE4243E2791A` = `A4A0BE4243E2791A`.
- No repository has skip-worktree entries outside the junctioned paths; no hidden changes.

## 4. A: single branch (2026-12-09 00:00:00)

`git fetch --prune` everywhere, then each leftover branch tagged `archive/<branch>` (annotated,
pushed), deleted on GitHub and locally. All were ancestors of `main` (nothing lost):

| Repository | Branch | Commit |
|:---|:---|:---|
| Git_Repositories | recovery/main-pre-newstructure-20261005-153653 (local + remote) | 0b10099 |
| Git_Repositories | NewStructure (remote) | 15e746d |
| BackgroundModifier | backup/local-snapshot-20260601_140543 (remote) | e3e3f2d |
| BackgroundModifier | fix/flatten-root (remote) | 5fff694 |
| LCM_AI | recovery/main-pre-newstructure-20261005-153653 (local + remote) | 16d8185 |
| LCM_Inventory | recovery/main-pre-newstructure-20261005-153653 (local + remote) | 2b1c4cd |
| VolumeInventory | copilot/fix-github-actions-job (remote) | e431e20 |

Direct `git push` of tags and branch deletions (not a content push; operator decision Q3 A,
2026-12-09 00:00:00). VolumeInventory's pre-push hook ran and passed.

## 5. C: alarm hooks

- `lcm_junction_guard.py --install-hooks`: 23 repositories, 69 hook files. Tracked `.githooks`
  (root, BootEntryManager, LCM_Inventory, LCM_Shared, VolumeInventory): block inserted at the top of
  existing hooks or new hook created; other repositories: local `.git/hooks` (untracked).
- Interpreter from `Get-LcmRuntime.py get python` = `D:/Tools/Python314/python.exe` (RULE-PY-010).

## 6. Tests

- `py_compile` and flake8 (E9,F63,F7,F82,F401,F541,F841): clean.
- RollingCalendar `git checkout main` with nothing wrong: hook silent.
- Same with a test branch `bug395-alarm-test` present (no switch): alarm printed
  (`local branches besides main: bug395-alarm-test`); test branch deleted afterwards.
- `--install-hooks` run twice: second run reports every hook `unchanged` (idempotent).
- `--check` on the whole workspace: `[OK] Junction guard active, single branch main, LCM_AI junction
  targets complete.` (exit 0).
- Deletion alarm: `LCM_AI/docs/LCM_Rules.txt` moved aside, `--check` reported
  `[ALARM] LCM_AI file missing on disk: docs/LCM_Rules.txt` (exit 1); file moved back, hash identical.

## 7. Amendment deltas (2026-12-09 00:00:00)

- Delta 1 (accepted 17:4x): `Test-ReviewCommitGate.ps1` passes commits of administrative data only. Live proof:
  LCM_Inventory `7da8b10` through the normal pre-commit hook. Completed `e43dc28`; that completion again left the
  CM log, blobs and the Specification stamp behind (the reason for open item 5).
- Delta 2 (open item 5): `Invoke-LcmBookkeepingCommit` / `Test-LcmAdministrativePath` in the atoms module, called
  as the last step of `Complete-Review.ps1`; the gate uses the shared list. Parse: 0 errors in all three files.
  Classification check: ledger, log, blobs, reviews = administrative; tools, bundle documents, `tools.db` = not.
  No Pester tests exist for these files. Live proof: the completion of this delta must leave LCM_Inventory clean.
- Delta 2 completed 2026-12-09 00:00:00 (root `6020d30`, LCM_AI `128d55c`, LCM_Inventory `afe3601`), but the live proof
  failed: the same bookkeeping stayed behind. Cause: `Invoke-ProposalAction.ps1` always passes `-SubmitScriptPath`
  explicitly; `Complete-Review.ps1` read the bound parameter as a test stub and skipped its whole final block in
  production (bookkeeping commit, and since CRP-386 / CRP-358 also the live-review check and the backup purge).
- Delta 3: production is detected by comparing `-SubmitScriptPath` with the real `Submit-ReviewResult.ps1`.
  Parse 0 errors; `lcm_live_review.py check BUG-395` = no live test script (exit 0), so the now active
  CRP-386 check does not block this completion. Live proof: the completion of delta 3 must leave LCM_Inventory clean.

## 8. Delta 4: one physical hook set (2026-12-09 00:00:00)

- Inventory before: 22 identical `post-checkout` / `post-merge`, 19 identical `pre-push` (alarm only), 3 identical
  `pre-push` with preflight; own sets in LCM_Inventory (4) and the root (`pre-commit`).
- Read-only preflight impact (old method vs tracked files): root 523 walked vs 2 tracked; 4 apparent blockers, all
  false positives (2 `TypeNotFound` class files in LCM_Inventory, a comment in `Sync-LcmCatalogMacros.Tests.ps1`,
  a test title in `SupervisionEngine.Tests.ps1`).
- New preflight: 0 of 23 repositories fail; positive test (scratch repository): broken file and `Should Be` /
  `Should Not BeNullOrEmpty` found (lines 4, 6), comment, title and `Should -Be` ignored; exit 1.
- `sh -n`: 5 shell files clean; `lcm-preflight.ps1` parse 0 errors; `lcm_junction_guard.py` py_compile / flake8 clean.
- 5 tracked `.githooks` folders: `git rm -r --cached` and removed; `--install-hooks`: 22 junctions created,
  `core.hooksPath=.githooks` in 23 repositories, 51 former alarm hooks removed from `.git/hooks`; `--apply`: guard
  now `!/.githooks/` everywhere; `--check` OK (after fixing the junction comparison: `os.readlink` returns the
  `\\?\` form); second `--install-hooks` run: no change.
- Live: alarm through the shared `post-checkout` (RollingCalendar, test branch); HaSSD06 `pre-push` direct run:
  preflight PASSED (4 files), exit 0; `pre-commit` HaSSD06 exit 0 (no gate); LCM_Inventory `pre-commit` reaches the
  review gate (mixed staged paths: blocked, as before).
