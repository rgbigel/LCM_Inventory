# Specification: CRP-394

Module: docs/Proposals/394_CRP-BackgroundModifier-Ingest-Stranded-June-Branch-Wor/Specification CRP-394.md  
Purpose: BackgroundModifier Ingest Stranded June Branch Work Into Main  
Path: LCM_Inventory/docs/Proposals/394_CRP-BackgroundModifier-Ingest-Stranded-June-Branch-Wor/Specification CRP-394.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: In Review  
Date: 2026-12-31 14:24:57

```yaml
CRP-ID: CRP-394
Title: Onboard all repositories outside the governed set
Scope: LCM_Inventory
Affected-Repos: BackgroundModifier
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 17:20:37
Status: In Review
Plan-State: in_review
Progress-State: verification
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

1. DONE (operator decisions 2026-12-29, carried out; checked 2026-12-31 14:25:56): Rework the repository after the 2026 crash recoveries (the June files merged in
   `9cee170` were not visually reviewed: `Modules/`, `-Help/`, `Install/`, `docs/`,
   `Source/`, `assets/`, `scripts/`; 35 added, 3 modified).
2. DONE (tests/Modules.Tests.ps1, 18 passed 2026-12-31 14:25:56): New Pester 5 tests for the current modules (the June Pester v4 `Tests/` were removed from the
   merge and remain in history).
3. Operator live test of BackgroundModifier. DROPPED (operator 2026-12-29 18:12:52: only items 1 and 2).

## Onboarding of all repositories outside the governed set (operator 2026-12-29 18:19:46)

Operator: after the current work, prepare the publish of the next major version of LCM. Every repository that is not
governed or not checked as conforming to the current version goes into this one CRP with the work that is needed to
get it properly onboarded. That step is top priority on the next day.

Survey by file presence only (no content or readiness check yet), 18 repositories:

| Repository | Missing | Version line in README | Uncommitted files |
|:---|:---|:---|---:|
| AuthorizeMasterUser | baseline reference | Version: 10.0.1 | 11 |
| BackgroundModifier | Installation, baseline reference | Version: 10.0.1 | 13 |
| BGMSAMVInv | Installation, baseline reference | - **Version**: `10.0.0` (LCM Governed 10.0.0 - Pre-Implement | 9 |
| BootEntryManager | docs 2/3, Installation, baseline reference | Version: 10.0.1 (LCM Governed 10.0.0) | 7 |
| HaSSD06 | AGENTS.md | Version: 12.0.1 (LCM Baseline: 10.8.4) | 3 |
| HaSSD06_Inventory | AGENTS.md, Installation | Version: 12.0.1 (LCM Baseline: 10.8.4) | 2 |
| InstallFonts | AGENTS.md, docs 0/3, Installation, readiness check, baseline reference | - | 0 |
| MacriumTemplateUpdater | AGENTS.md, docs 1/3, Installation, readiness check, baseline reference | - | 0 |
| MSG_file_conversion | AGENTS.md, docs 0/3, Installation, readiness check, README, baseline reference | - | 0 |
| NextBootTray | AGENTS.md, docs 2/3, Installation, readiness check, baseline reference | # NextBootTray Version 3.0.0 | 0 |
| OneDriveMaintenance | AGENTS.md, readiness check, baseline reference | Version: 1.0.1 | 15 |
| OutlookVBAConversion | AGENTS.md, docs 0/3, Installation, readiness check, baseline reference | - | 1 |
| ReEnableRadeonRx580 | AGENTS.md, docs 0/3, Installation, readiness check, baseline reference | - | 0 |
| Rename_ByContent | Installation, readiness check | Version: 1.0.0 (LCM Baseline: 10.8.4) | 3 |
| RollingCalendar | AGENTS.md, readiness check, baseline reference | - | 5 |
| SystemConfiguration | readiness check, baseline reference | Version: 10.2.5 | 68 |
| TimeStamper | AGENTS.md, docs 0/3, Installation, readiness check, baseline reference | - | 0 |
| VolumeInventory | docs 1/3, Installation, baseline reference | Version: 10.0.1 | 9 |

## Carried from CRP-392 (2026-12-29 18:34:36)

- inventory.json classifies General_Tools and HaSSD06 as standard-git although both are used as governed tool sources.
- Classification, path and version of the 8 external executables registered for documentation only (from CRP-345).
- DiskAssignmentStatus.ps1 exists twice with different content (General_Tools, VolumeInventory): which one stays, and does it
  need elevation? Until then only the General_Tools copy has a launcher.
- AuthorizeMasterUser.ps1 has a second script of the same name in another repository; the new launcher of the repository
  script carries the long name AuthorizeMasterUserAuthorizeMasterUser.
- Publish gate (CRP-371) fails on 13 lines with the absolute git root in tests/LcmMacriumAtoms.Tests.ps1, tests/test_lcm_sandbox.py and tools/lcm_sandbox.py (from CRP-477 and BUG-482); fix or register as exceptions before the next publish.
- Logging (operator 2026-12-30): one set of logging tools for all tools under LCM. Findings: LCM_Shared Logging.psm1 lost Write-LogHeader, Write-TraceLog, Write-LogFinalStatus and Close-LogContext in 2f72277 (2026-08-16; d05f283 had them; its own documents still list them); about 90 local log function definitions, 53 of them Write-ToolLog. VolumeInventory.ps1 has no logging, needs administrator rights but is registered without (no elevation permission), so it was not run elevated yet. Carried to CRP-485.
- Installer elevation (operator 2026-12-30 08:59:04): installers will need self-elevation, also the future LCM installer. Four installers self-elevate today, each in its own way (BackgroundModifier CleanSlate and Setup, NextBootTray, TimeStamper). Proposed: one shared atom in LCM_Shared; decision pending.
- Next problem child (operator 2026-12-30 09:39:28): 11 scripts of General_Tools call 17 functions defined nowhere. 15 of them were in the June modules of BackgroundModifier (in history at 9cee170, deleted 2026-12-29); Write-BootIdentityLog and Write-VerboseLog were not found. The installer scripts are copies of the BackgroundModifier scripts deleted there.

## 3. Onboarding of the remaining repositories (2026-12-31 14:24:57)

Operator 2026-12-31: the item does what its title says, not only BackgroundModifier.

- Target: HaSSD06, HaSSD06_Inventory, MacriumTemplateUpdater, MSG_file_conversion, NextBootTray, OneDriveMaintenance, OutlookVBAConversion, ReEnableRadeonRx580, RollingCalendar are classified `lcm-governed` (AGENTS.md with an Elevation line, `.agents` link, tripartite documents).
- Exit: the audit classifies them; readiness is run for each; documents state what the code does, nothing is changed in it.
- Non-goals: no code repair; existing documents are not rewritten.
