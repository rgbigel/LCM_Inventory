# Implementation Plan: BUG-402 - BCR misses todays backup by reading Macrium reports instead of the disk

Module: docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Implementation Plan BUG-402.md  
Purpose: Concrete changes per file for BUG-402 and their Gate 0 traceability.  
Path: LCM_Inventory/docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Implementation Plan BUG-402.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-12 18:11:23

---

| File | Change | Serves (Specification section 2) |
|:---|:---|:---|
| `modules/LcmMacriumAtoms.psm1` (10.2.4 -> 10.2.5) | New exported atom `Test-MacriumImageInUse` (open with `FileShare.Read` fails while a writer holds the file); `Get-MacriumBackupStatus` skips in-use images, returns the newest closed one and the new property `InProgressImage`. | Target state; invariant 1 |
| `tools/Invoke-MacriumDailyBcrBaseline.ps1` (10.2.12 -> 10.2.13) | `Get-CompletedTodayImage` calls `Get-MacriumBackupStatus` (cutoff = max(today, NotBefore)); report parsing removed; same return shape. | Target state; invariant 2 |
| `tools/Invoke-MacriumDailyBcrBaseline.ps1` (same version) | Found during the Gate 2 attempt: the mount child process (`Mount-MacriumLatestBaseline.ps1`) wrote its console lines into the tool's return value; piped to `Out-Host`. | Exit criterion "BCR starts" |
| `tools/Start-MacriumDailyBackup.ps1` (10.2.2 -> 10.2.3) | Imports `LcmMacriumAtoms.psm1`; `Get-CompletedTodayImage` calls the atom; report parsing removed. | Target state; invariant 2 |
| `tests/LcmMacriumAtoms.Tests.ps1` (10.2.0 -> 10.2.1) | Cases: newest image chosen, in-use image skipped and reported, cutoff respected. | Exit criteria |
