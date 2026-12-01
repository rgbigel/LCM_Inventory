---
CRP-ID: CRP-362
column_name: details
title: "Macrium Backup Type Parameter Defaulting To Incremental"
---
Operator 2026-11-18: Start-MacriumDailyBackup.ps1 runs Reflect.exe -e <definition> without a backup type, so Reflect makes a full backup (many hours). New optional parameter -BackupType Full|Diff|Inc, default Diff, passed to Reflect as -full / -diff / -inc.
