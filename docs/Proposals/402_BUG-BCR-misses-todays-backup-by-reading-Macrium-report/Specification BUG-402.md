# Specification: BUG-402

Module: docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Specification BUG-402.md  
Purpose: BCR misses todays backup by reading Macrium reports instead of the disk  
Path: LCM_Inventory/docs/Proposals/402_BUG-BCR-misses-todays-backup-by-reading-Macrium-report/Specification BUG-402.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: In Review  
Date: 2026-12-12 18:11:23

```yaml
CRP-ID: BUG-402
Title: BCR misses todays backup by reading Macrium reports instead of the disk
Scope: LCM_Inventory
Affected-Repos: [LCM_Inventory]
Severity: High
Root-Cause: Get-CompletedTodayImage parsed Macrium HTML reports and took the first .mrimgx path, which can be a file the same backup purged.
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-12 18:09:38
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-12: BCR for BUG-401 refused with "No completed backup for today was found" although today's image
`B:\Backups\D4P3+4-WDB850-AD\D827E2C81E236BE3-@B_D4P3+4-WDB850-AD-07-07.mrimgx` (16:12:34) exists. Operator: the
check must look at the disk, not at Macrium management information.

Root cause: `Get-CompletedTodayImage` (`tools/Invoke-MacriumDailyBcrBaseline.ps1`, duplicated in
`tools/Start-MacriumDailyBackup.ps1`) read the HTML reports in `C:\ProgramData\Macrium\Reflect` and took the first
`.mrimgx` path in the report naming the definition. Today's report first lists the retention purge
`Delete Diff File: ...-05-05.mrimgx`, then the new image; the purged file fails the existence check, the report is
skipped, and no image is found. Every backup whose run purges an older file hits this.

Relation: CRP-397 (baseline choice and pinning, `suggested`) stays separate; it chooses among images, this BUG makes
the image found at all.

## 2. Gate 0 Contract

### Target State

Today's completed image is determined from the backup directory on disk: the newest `*.mrimgx` not older than the
cutoff (today 00:00, or the backup request time while polling) that no writer holds open. Both tools use the
existing atom `Get-MacriumBackupStatus` (`modules/LcmMacriumAtoms.psm1`); Macrium reports are not read.

### Invariants and Exit Criteria

- An image still being written (open by Macrium) is never returned as completed; it is reported as in progress.
- Callers keep the returned shape (`ImagePath`, `ReportPath`, `CompletionTime`); `ReportPath` is empty.
- Exit: unit tests for newest-image choice, in-use skip and cutoff; existing Macrium suites green; live: the atom
  returns `...-07-07.mrimgx` for today; BCR for BUG-401 starts without `-StartBackupIfMissing`.

### Explicit Non-Goals

- No change to mounting, drive allocation or pinning (CRP-397).
- No check of the definition name inside the image (the backup directory belongs to one definition).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.
