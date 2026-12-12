---
CRP-ID: BUG-402
column_name: details
title: "BCR misses todays backup by reading Macrium reports instead of the disk"
---
Operator 2026-12-12: BCR for BUG-401 refused with "No completed backup for today was found" although today's images exist on disk (B:\Backups\D4P3+4-WDB850-AD\...-07-07.mrimgx, 16:12). Operator: the check must look at the disk, not at Macrium management information.
Root cause: Get-CompletedTodayImage (Invoke-MacriumDailyBcrBaseline.ps1, duplicated in Start-MacriumDailyBackup.ps1) reads Macrium HTML reports in C:\ProgramData\Macrium\Reflect and takes the FIRST .mrimgx path in the report. Today's report first lists the retention purge "Delete Diff File: ...-05-05.mrimgx" (deleted), then the new image; the existence check fails on the deleted file and the report is skipped.
Fix target: the completed image of today is determined from the backup directory on disk (newest .mrimgx not older than the cutoff, not held open by a writer), via the existing atom Get-MacriumBackupStatus (LcmMacriumAtoms.psm1); both tools use it. Related: CRP-397 (baseline choice and pinning) stays separate.
