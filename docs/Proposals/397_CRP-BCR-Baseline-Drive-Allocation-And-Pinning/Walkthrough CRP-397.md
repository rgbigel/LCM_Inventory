# Walkthrough: CRP-397 - BCR Baseline Drive Allocation And Pinning

Module: docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Walkthrough CRP-397.md
Purpose: Path taken and test evidence for CRP-397.
Path: LCM_Inventory/docs/Proposals/397_CRP-BCR-Baseline-Drive-Allocation-And-Pinning/Walkthrough CRP-397.md
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-12 20:17:25

---

## 1. Path Taken

- 2026-12-12: operator `do 397` after BUG-401/402. Analysis first (Gate 0), recorded in the Specification; operator
  decisions Q1 A, Q2 A (with "a system restart unmounts, a hibernate restart does not"), Q3 A.
- Store for records and pin: `HKCU:\Software\LCM\BcrBaselines` (written by the non-elevated caller after the mount;
  the HKLM telemetry needs the daemon). Not a JSON table and not a ledger table: per-boot state, invalid after a
  restart by design.
- `-Drive` selects a baseline that is already mounted; the letter of a new mount is Reflect's first free letter
  (E: is in use, so G: follows F:). Recorded as a non-goal.
- First run adopts the mount of the previous design from its HKLM telemetry (only when the record store does not
  exist yet), so today's F: was not mounted a second time.
- `Mount-MacriumLatestBaseline.ps1` passed `-NewBaseline` to the workflow (detach all); found while tracing
  `Start-MacriumDailyBackup -Mount` and changed in this CRP (work list item 2).
- The rewrite first dropped the push-newer notice (`MRPushTimeStamp`) and the `ActMTimeStamp` telemetry (read by
  `Get-MacriumBaselineState`); both restored before testing.
- Eight source-text tests asserted the replaced design (detach code, log currency, fast-path strings); rewritten to
  assert the new design. The detach check is limited to the mount path: the operator's dismount atom keeps its detach.
- Comments of the replaced code are kept verbatim at the end of `Invoke-MacriumDailyBcrBaseline.ps1` (RULE-DOC-009).

## 2. Test Evidence (2026-12-12 00:00:00)

- Parse gate (`Parser::ParseInput`): all seven changed PowerShell files 0 errors.
- Pester v5, suites touching the changed files (BaselineModifications, BcrReviewWindowRecord, FailureModeAnalysis,
  LcmMacriumAtoms, MacriumBackupType, MacriumBaselineAtoms, MacriumBcrReview, ReasoningAnalysis,
  Sync-LcmCatalogMacros, ToolPermissionLevels): Passed 87, Failed 2. The 2 failures are the known FailureModeAnalysis
  cases expecting tool version 10.0.1 (listed in the Claude attention items, not caused here).
- New atom cases (test key under HKCU): record kept while boot/drive/label hold; restart (older boot time) drops the
  record and the pin (reason "system restart since the mount"); absent drive dropped ("dismounted"); other label
  dropped; D: label read live.
- Rule drift: `lcm_rule_drift.py --update-hashes` -> 2 hash rows updated, "No drift". `Test-LCMRuleHealth.ps1`: In Compliance.
- Live, non-mounting (2026-12-12 19:05:00-19:06):
  - `bcr -ListBaselines`: adopted `F: = ...-07-07.mrimgx` (boot 2026-12-10 21:30:21), listed.
  - `bcr -Drive F: -NoLaunch`: pinned, `[BASELINE] Using mounted Macrium baseline (F:) [PINNED]`.
  - `bcr -NoLaunch`: "Using the pinned baseline F:".
  - `bcr -Unpin -ListBaselines`: pin cleared, F: listed.
  - `bcr -Drive G: -NoLaunch`: refused, "No BCR baseline with a known image is mounted on G:", list shown.
  - `bcr 402 -NoLaunch` (BUG-402 is pushed): accepted, title/identity BUG-402.

## 3. Revision: content identity (2026-12-12 00:00:00 evening)

- Operator: mounts and unmounts also happen outside LCM; the record written at an LCM mount cannot be the authority;
  the log date inside the image is the sole identifier (no per-mount ID); store = JSON file at the LCM_Inventory root,
  current situation only, not a log. CRP-397 reopened (in_review -> in_progress).
- The first-draft per-boot registry records were never committed; replaced, their store removed on the first run.
- Evidence: Parser 0 for all changed scripts; Pester (suites touching the changed files): Passed 88, Failed 3 - the two
  known FailureModeAnalysis cases (expect 10.0.1) and ProposalCompletion "commits only the remaining repositories of a
  completed item" (CRP-346 R1), which fails identically with the committed Complete-Review.ps1 (pre-existing, not
  caused here). New identity/catalog cases green.
- Live (20:16): first run seeded the catalog: F: = identity 2026-12-10 13:55:55 = ...-07-07.mrimgx (LCM, adopted);
  ``-Drive F:`` pinned; plain ``bcr`` used the pin; catalog shows Pin, one Mount, one Image; ``-Unpin`` cleared it;
  first-draft HKCU store gone. Rule drift: no drift. Diagrams: all node references defined.
