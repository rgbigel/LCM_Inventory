# Walkthrough: BUG-402 - BCR misses todays backup by reading Macrium reports instead of the disk

Module: docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Walkthrough BUG-402.md  
Purpose: Path taken and test evidence for BUG-402.  
Path: LCM_Inventory/docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Walkthrough BUG-402.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-12 18:11:23

---

## 1. Path Taken

- 2026-12-12 18:0x: `bcr 401` failed at `Invoke-MacriumDailyBcrBaseline.ps1:900` ("No completed backup for today").
  Claude first reported this as a missing backup; the operator corrected: the backup exists, the tool looks at
  management information instead of the disk.
- Evidence: `B:\Backups\D4P3+4-WDB850-AD\...-07-07.mrimgx` written 16:12:34; report
  `C:\ProgramData\Macrium\Reflect\D827E2C81E236BE3-@B_D4P3+4-WDB850-AD-07-07.html` (16:12:49) names the definition
  and contains two image paths: first `Delete Diff File: ...0BFC8B1DF80AFC5F-...-05-05.mrimgx` (purged, absent), then
  `...-07-07.mrimgx`. The first match was taken and failed `Test-Path`.
- CRP-397 checked first (operator: "follow the appropriate CRP that already exists"): it covers drive allocation and
  pinning, is `suggested`, priority 2 and analysis-first; it would not unblock today's review. Registered as BUG-402
  (RULE-LCM-010), DOIT.
- The existing atom `Get-MacriumBackupStatus` already read the disk but had no production caller and no in-progress
  check; it became the single authority for both tools instead of a third copy of the logic.

- 18:12 first BCR attempt after the fix: today's image found and mounted at F: (...-07-07.mrimgx), BC window opened, then `Invoke-MacriumBcrReview.ps1` failed: `The property 'ImagePath' cannot be found`. Cause: line 913 started the mount tool as a child pwsh without redirecting its output; its console lines were returned together with the result object (array), and `.ImagePath` failed under StrictMode. Fixed in this BUG (same flow, same exit criterion): `| Out-Host`.

## 2. Test Evidence (2026-12-12 00:00:00)

- Parse gate (`Parser::ParseInput`): `LcmMacriumAtoms.psm1`, `Invoke-MacriumDailyBcrBaseline.ps1`,
  `Start-MacriumDailyBackup.ps1`, `LcmMacriumAtoms.Tests.ps1`: 0 errors each.
- Pester v5: `LcmMacriumAtoms.Tests.ps1`, `MacriumBaselineAtoms.Tests.ps1`, `MacriumBackupType.Tests.ps1`,
  `MacriumBcrReview.Tests.ps1`: Passed 29, Failed 0, Skipped 0 (incl. the two new BUG-402 cases); rerun after the Out-Host fix: Passed 29, Failed 0.
- Live: `Get-MacriumBackupStatus` -> `CompletedToday: True`, `LatestImage: ...-07-07.mrimgx`,
  `CompletionTime: 2026-12-12 16:12:34`, `InProgressImage:` empty.
