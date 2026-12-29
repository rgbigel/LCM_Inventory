# Walkthrough: BUG-403 - Main documentation not updated at completion

Module: docs/Proposals/403_BUG-Main-documentation-not-updated-at-completion/Walkthrough BUG-403.md
Purpose: Path taken and test evidence for BUG-403.
Path: LCM_Inventory/docs/Proposals/403_BUG-Main-documentation-not-updated-at-completion/Walkthrough BUG-403.md
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-12 20:24:46

---

## 1. Path Taken

- 2026-12-12: found while absorbing CRP-397 (Implementation 3.4 still described BUG-348). Registered, measured
  (Specification), operator scope remark (runtime and administration data are no documentation), Q1 A, Q2 A, DOIT.
- The checker is Python (language direction); stem text match for "names the file"; STALE by commit times.
- First gate run on the live trees refused LCM_Tools (BUG-401 mirror undocumented): correct; passed after the
  LCM_Tools App 1 update.
- Loophole found and closed: PUSH stamps `docs/README.md` (Updated line); header-stamp-only changes no longer count.
- `*_test.go`, `*.Tests.ps1`, `test_*.py` excluded from functional code after the first audit listed Go tests.
- Descriptions of the 38 components are taken from each file's own header (Purpose / SYNOPSIS) and checked against
  file names and known callers; files without a header (assets, Go sources) were read at their first lines.

## 2. Test Evidence (2026-12-12 00:00:00)

- `lcm_doc_check.py`, `test_lcm_doc_check.py`: py_compile 0, flake8 (E9,F63,F7,F82,F401,F541,F841) 0; unit tests 10/10 OK
  (classification, audit, gate refuse/pass, runtime only, header stamp only, bundle statement with and without reason).
- `Complete-Review.ps1`: Parser 0 errors.
- Rule drift: hash row updated, no drift.
- Live gate: LCM_Inventory 0, LCM_AI 0, Git_Repositories 0, LCM_Tools 1 (refused) -> 0 after its documentation.
- Audit before -> after segment 3a: LCM_Inventory UNDOCUMENTED 47 -> 0 (tests excluded: 44 functional); STALE 7, of which
  LcmMacriumAtoms, LcmReviewCompletionAtoms, legacy_routes are described in uncommitted documentation (resolve at commit).

## 3. Segment 3b: LCM_Inventory STALE review (2026-12-12 00:00:00)

Changes after the describing documents, from the diffs since each document's last commit:

| File | Changed by | Documentation before | Corrected in |
|:---|:---|:---|:---|
| `assets/CM_CONTROL_HUB.html` | CRP-354 (rev. 2), BUG-380 B13 | Architecture 1.2 still named the removed "Edit Original CRP" action | Architecture 1.2: status line, Show CRP (Notepad++ tabs via DO), synchronous wait (590 s) |
| `modules/ProposalManager.psm1` | BUG-393 | lifecycle refusal of `verified` with open items not described | Requirements REQ-WINV-017, Implementation 3.8 (completion gates incl. CRP-386 live review and BUG-403) |
| `src/do/client.go`, `src/do/route.go` | CRP-361 (DO-Little) | local/daemon routing, `-daemon`, `-explain` not described | Requirements REQ-WINV-016, Implementation 3.7 (route table), Installation `do.exe` row |

- Audit after 3b: LCM_Inventory UNDOCUMENTED 0; STALE 5, all five described in the uncommitted documentation
  (CM_CONTROL_HUB, LcmMacriumAtoms, LcmReviewCompletionAtoms, ProposalManager, legacy_routes); STALE compares commit
  times, so they clear with the commit.
- Operator 2026-12-12: pause after the inventory checks; review before the other repositories (segments 3c, 3d).

## 4. Segments 3c, 3d and final audit (2026-12-12 00:00:00)

- Operator: "finish all work on bugs and crps 400+, they are all ACCEPTed, complete them, then goodnight push".
- 3c: Implementation "Tools (BUG-403)" sections in LCM_AI (`.githooks/lcm-preflight.ps1`), LCM_Shared
  (`Invoke-ElevatedTest.ps1`, `RepoQualityGates.psm1`) and LCM_Supervision (`Test-RepoReadiness.ps1`). Only the Date
  line of those documents changed: LCM core components keep the active LCM version (PUBLISH convergence).
- 3d: LCM_Tools Implementation App 2 "Tool Inventory": 143 tools in 13 areas, one line each, taken from each file's
  header comments or, without a header, from its commands; legacy scripts marked. The 26 STALE entries came from
  mechanical changes (BUG-365 line-ending normalisation, version alignment, root-resolution and syntax fixes, BUG-401):
  behaviour unchanged, descriptions valid.
- Observation (not fixed, outside this item): `LCM_Tools/tools/Test-PowerShellHklmState.ps1` carries the header of
  `Set-MachineWideExecutionPolicy.ps1`; documented as found.
- Checker revised: a main document whose content changed in the working tree counts as newer than every commit
  (local disk first); before, STALE listed every newly described file until the commit (73 in LCM_Tools).
- Evidence: unit tests 11/11 OK (new case: STALE until the description changes on disk); flake8 0.
- Final audit `lcm_doc_check.py audit` (exit criteria): LCM_AI 1 / LCM_Inventory 221 / LCM_Shared 3 / LCM_Supervision 5 /
  LCM_Tools 172 functional code files, UNDOCUMENTED 0, STALE 0 each; TOTAL discrepancies 0.
- Pre-existing failure noted while running the completion suites: ProposalCompletion "commits only the remaining
  repositories of a completed item" (CRP-346 R1) fails identically with the committed Complete-Review.ps1.
