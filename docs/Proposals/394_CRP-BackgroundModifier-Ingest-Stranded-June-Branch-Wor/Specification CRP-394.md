# Specification: CRP-394

Module: docs/Proposals/394_CRP-BackgroundModifier-Ingest-Stranded-June-Branch-Wor/Specification CRP-394.md  
Purpose: BackgroundModifier Ingest Stranded June Branch Work Into Main  
Path: LCM_Inventory/docs/Proposals/394_CRP-BackgroundModifier-Ingest-Stranded-June-Branch-Wor/Specification CRP-394.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Suggested  
Date: 2026-12-09 17:20:37

```yaml
CRP-ID: CRP-394
Title: BackgroundModifier Ingest Stranded June Branch Work Into Main
Scope: LCM_Inventory
Affected-Repos: BackgroundModifier
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 17:20:37
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 1
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-09: the BackgroundModifier work of 2026-05-29 00:00:00..06-05 lives only on the remote branch
`origin/backup/local-snapshot-20260601_140543` (38 commits; it fully contains `origin/fix/flatten-root`,
3 commits). None of it is in `main`: `main` continued separately from merge base `186f165`
(2026-06-12 00:00:00..2026-11-19, 91 commits). The work is to be ingested into `main`; later work wins. The
divergences are decided by trying the actual merge result in a normal BCR review (Gate 2), not by
analysis in advance.

- Review: this Specification only (Plan and Walkthrough carry the merge evidence and the BCR outcome).
- Sequence: top priority; BUG-395 (git writes through junctions) follows right after.

Facts found 2026-12-09 00:00:00 (read-only, `git merge-tree`, `git cherry`):

- 0 of the 38 commits are patch-equivalent to a commit in `main`; 0 share a subject with one.
- The dry merge reports content conflicts in about 25 files (Install, Modules, Source, docs).
- The branch adds 102 files that `main` never had (e.g. `-Help/` scripts, `.runlogs/*`, `reports/pssa-results.txt`).
- The branch modifies no file that `main` deleted.
- Neither the branch nor the merge base tracks `.agents/` (no junction exposure, see BUG-395).

## 2. Gate 0 Contract

### Target State

- `BackgroundModifier` `main` contains the work of `origin/backup/local-snapshot-20260601_140543`
  (and thereby `origin/fix/flatten-root`) as one merge commit with both histories as parents.
- Where both sides changed the same content, the `main` side (later work) wins (`-X ours`).
- Everything else from the branch (non-conflicting edits, the 102 branch-only files) is proposed to
  the operator in the BCR review; the review decides per file (accept, edit, or discard).
- The two branches are retired by BUG-395 step A (tag, then delete), not by this CRP.

### Invariants and Exit Criteria

- No checkout of the old branch into the working tree; the merge runs on `main` with `--no-commit`,
  so the result is reviewable before any commit (RULE-REV-001).
- No change outside `BackgroundModifier`; no write under `.agents/` (verified before and after).
- The merged tree passes the syntax gate for every changed `*.ps1`/`*.psm1`/`*.psd1`
  (`Parser::ParseInput`, zero errors) before Gate 2.
- Gate 2: BCR at workspace root (`_LCM` profile); disposition recorded; commit only via the governed
  completion path after acceptance.
- Live test of BackgroundModifier by the operator after the review (June code mixed into the
  November structure is the main risk).

### Explicit Non-Goals

- No rewrite of history, no rebase, no force push.
- No refactoring of BackgroundModifier beyond what the review decides.
- No branch or tag handling (BUG-395).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Open Items (resumption, priority 1)

Divergence closed 2026-12-09 00:00:00 (merge `9cee170`, completed without visual review, see Walkthrough
section 4). Reopened by the operator for a much later rework of BackgroundModifier:

1. Rework the repository after the 2026 crash recoveries (the June files merged in
   `9cee170` were not visually reviewed: `Modules/`, `-Help/`, `Install/`, `docs/`,
   `Source/`, `assets/`, `scripts/`; 35 added, 3 modified).
2. New Pester 5 tests for the current modules (the June Pester v4 `Tests/` were removed from the
   merge and remain in history).
3. Operator live test of BackgroundModifier. DROPPED (operator 2026-12-29 18:12:52: only items 1 and 2).
