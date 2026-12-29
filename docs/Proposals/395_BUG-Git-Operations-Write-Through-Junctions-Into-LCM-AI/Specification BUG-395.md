# Specification: BUG-395

Module: docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Specification BUG-395.md  
Purpose: Git Operations Write Through Junctions Into LCM_AI  
Path: LCM_Inventory/docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Specification BUG-395.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-09 20:07:52

```yaml
CRP-ID: BUG-395
Title: Git Operations Write Through Junctions Into LCM_AI
Scope: LCM_Inventory
Affected-Repos: Git_Repositories, LCM_Inventory, all repositories with junctions to LCM_AI (local git configuration and hooks)
Severity: critical (canonical rules deleted)
Root-Cause: git treats a junction as an ordinary folder; any git command that changes the working tree writes or deletes through it when some commit in the repository tracks files at the junctioned path
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 20:07:52
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent

Incident 2026-12-08 16:15:07: an Antigravity loop (conversation `52ad2b52`, task 292; operator
instruction: merge all `NewStructure` branches into `main`, delete them, no change to LCM) switched
10 repositories from `NewStructure` to the old `main` and fast-forwarded. In RollingCalendar the old
`main` (`4d04cef`, 2026-09-30 00:00:00) still tracked 17 files under `.agents/rules/`; `NewStructure` had
untracked them (`5b1bec1`, 2026-10-08 00:00:00) when `.agents` became a junction to `LCM_AI\.agents`. The
switch wrote the September copies through the junction, the fast-forward deleted them: 17 of 21
canonical rule files were gone from `LCM_AI/.agents/rules/`. The 4 survivors were created after
2026-09-30 00:00:00. Restored 2026-12-09 00:00:00 from LCM_AI HEAD `0003e26`; Check 0 OK.

Operator goal: git must never again write or delete through a junction into LCM_AI; only `main`
exists; an alarm warns if it is ever attempted. Operator order: B, then A, then C.

- Review: this Specification and the new tool `LCM_Inventory/tools/lcm_junction_guard.py`; the
  Walkthrough holds the test evidence.

## 2. Gate 0 Contract

### Target State

- **B** Every repository with a junction has git's sparse-checkout (non-cone) set to `/*` plus one
  `!/<junction>/` per junctioned path (local `.git` configuration, not tracked). The workspace root no
  longer tracks `docs/` (junction to `LCM_AI/docs`; `docs/` added to the root `.gitignore`).
- **A** Only `main` exists locally and on GitHub; every leftover branch is kept as tag
  `archive/<branch>` and deleted locally and remotely.
- **C** `post-checkout`, `post-merge` and `pre-push` of every repository with a junction run an alarm
  (guard missing, branch other than `main`, extra local branches, LCM_AI junction-target files
  missing on disk). Alarm only: it never blocks.
- One tool carries all three: `lcm_junction_guard.py --apply | --install-hooks | --check | --hook`.

### Invariants and Exit Criteria

- The content of the LCM_AI junction targets (`.agents`, `.claude`, `.copilot`, `docs`,
  `.github/agents`) is identical before and after every step (file-hash fingerprint).
- `--apply` refuses any repository that still tracks files under a junctioned path.
- Scratch replay of the incident: without the guard the target is damaged, with the guard it stays
  intact for branch switch, fast-forward merge, `reset --hard` and stash.
- `--check` exits 0 for the whole workspace; the alarm fires on an extra branch and on a missing
  LCM_AI file, and stays silent otherwise.
- Syntax gate: `py_compile` and flake8 (E9,F63,F7,F82,F401,F541,F841) clean.

### Explicit Non-Goals

- No rewrite of git history (old commits that track junctioned paths stay; the guard makes them
  harmless for the covered operations).
- No change to LCM methodology or rules; no replacement of junctions by other link types.
- The existing hooks keep their own content (bare `python`, RULE-PY-010 attention item, unchanged).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Open Items

1. Residual gap of the guard: an explicit whole-tree restore from an old commit -> carried into CRP-253 (BUG-393, 2026-12-09 00:00:00)
   (`git restore --source <old> .`, `git checkout <old> -- .`) still writes through a junction
   (old paths are not in the current index). `git restore` runs no hook; the alarm detects only
   deletions. Mitigation today: never restore the whole tree from an old commit in a repository
   with junctions.
2. New repositories and fresh clones need the guard and the hooks: run -> carried into CRP-253 (BUG-393, 2026-12-09 00:00:00)
   `lcm_junction_guard.py --apply` and `--install-hooks` as part of onboarding (CRP-298 scope).
3. Register `lcm_junction_guard.py` in the tool catalog (`tools.db`) and decide whether GoodMorning -> carried into CRP-392 (BUG-393, 2026-12-09 00:00:00)
   runs `--check` (sequenced with BUG-391 / CRP-392, held).
4. Found in CRP-394 (learned advice B1): `Invoke-ProposalAction.ps1 -Action complete -Immediately` -> carried into CRP-387 (BUG-393, 2026-12-09 00:00:00)
   on a single CRP converts it to a BUG and the ledger import then fails
   (`BUG-394.identity_history: expected object`; nothing written). `-Force` worked.

## 4. Amendment (operator 2026-12-09 00:00:00): administrative data is always committed

Operator: the review gate blocking LCM_Inventory bookkeeping is wrong; `proposals.sql` and
`cm_activity.log` MUST always be committed whenever any commit is made, or the LCM administrative
data becomes corrupt. Part of BUG-395.

- Finding: the canonical rules already exempt this data (RULE-EFF-001: no review gate; RULE-EFF-002:
  bookkeeping never aborts a commit, BUG-349). `LCM_Inventory/tools/Test-ReviewCommitGate.ps1`
  ignored that and demanded a one-use review authorization for every staged path. `COMPLETE` writes
  the ledger projection and the CM log after its own commit, so every completion left bookkeeping
  behind that no governed path could commit.
- Fix (in this amendment): `Test-ReviewCommitGate.ps1` passes a commit whose staged paths are all
  administrative data of a `*_Inventory` repository (ledger projections `data/**/*.sql`,
  `data/proposals/*.json`, `data/inventory.json`, `data/baselines/*.json`, `data/reviews/`,
  `data/artifacts/`, `data/logs/`, `logs/*.log`, `docs/INVENTORY_DASHBOARD.md`,
  `docs/Proposals/_blobs/`, `scratch/`). Mixed commits still need the review authorization.
  Evidence: LCM_Inventory `7da8b10` (proposals.sql, cm_activity.log, BUG-395 disposition notes)
  committed through the normal pre-commit hook. No further tests (operator).
- Rule change (applied 2026-12-09 00:00:00 by operator instruction, part of this BUG): RULE-EFF-002 gains
  "Administrative data MUST be committed together with every commit of its repository; no gate or
  hook may block such a commit." `MethodEfficiencyPolicy.md` 10.2.3; same change set per RULE-AUTH-002:
  root `AGENTS.md` quick reference, `LCM_AI/docs/LCM-Rules-Cross-Reference.md`, Claude adapter
  `.claude/rules/quality/MethodEfficiencyPolicy.md` and `CANONICAL_HASHES.md` (Check 0 OK); `GEMINI.md`
  does not cite RULE-EFF-002. Also corrected: Claude's RULE-AUTH-002 annotation and WORKPLAN section 2
  ("on its own" qualifies the rule edits too; an operator goal is an instruction).
- Open item 5 (DONE 2026-12-09 00:00:00, operator: asap): the governed commit paths (`COMPLETE` / `Submit-ReviewResult.ps1`) commit the
  bookkeeping they write themselves in the same run, so nothing is left behind after a completion.
  Implemented: `Complete-Review.ps1` (10.7.8) ends with `Invoke-LcmBookkeepingCommit`
  (`modules/LcmReviewCompletionAtoms.psm1` 10.7.7) for LCM_Inventory: pending administrative data plus the members'
  own bundle documents, one commit, self-authorized like `Submit-ReviewResult.ps1`; unrelated pending work stays
  untouched. The administrative path list exists once (`Test-LcmAdministrativePath`) and the commit gate uses it.
- Rule naming (operator 2026-12-09 00:00:00): `-EFF-` is the wrong family for this methodology rule; recorded on CRP-374.

## 5. Amendment (operator 2026-12-09 00:00:00): one physical hook set

- Operator: the hooks are redundant across repositories; one copy in LCM_AI, junctions instead of copies (Q1 B);
  repository-specific parts behind presence gates (SQLite / .sql present), all others skip them; the preflight runs
  in all repositories (Q2 B).
- Target: `LCM_AI/.githooks` (`post-checkout`, `post-merge`, `pre-push`, `pre-commit`, `lcm-hook-lib.sh`,
  `lcm-preflight.ps1`) is the only physical hook set; every other repository has a `.githooks` junction to it
  (excluded in `.git/info/exclude`) and `core.hooksPath=.githooks`; the guard covers the new junctions; the tracked
  `.githooks` folders of the root, BootEntryManager, LCM_Inventory, LCM_Shared and VolumeInventory are removed.
- Presence gates reproduce today's behavior exactly: ledger hydration, SQL export and Guardrail only where
  `tools/sync_proposals_db.py` / `sync_tool_catalog_db.py` / `Test-Guardrail.ps1` exist (LCM_Inventory); the
  review commit gate where `Test-ReviewCommitGate.ps1` is reachable (root, LCM_Inventory).
- Preflight corrections: tracked files only (the root checked 523 files of its child repositories), `TypeNotFound`
  is no syntax error (RULE-PS-020), Pester v4 found in the syntax tree (comments and test titles no longer count).
- The shared hooks call the registered interpreter (RULE-PY-010); the former bare `python` calls of the LCM_Inventory
  hooks are gone. DONE (BUG-393 marker: attention item "Git hooks call bare python" resolved).
- Open item 6: the ported LCM_Inventory pre-push aborts the push when the SQL projection is uncommitted after the
  export, contrary to RULE-EFF-002 (bookkeeping never aborts a push) -> carried into CRP-358 (BUG-393 gate, 2026-12-09 00:00:00)
