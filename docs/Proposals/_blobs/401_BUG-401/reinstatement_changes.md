---
CRP-ID: BUG-401
column_name: reinstatement_changes
title: "Google Drive mirror diverges from the workspace after GoodNight"
---
Found in the first real run (PUBLISH 2026-12-12 18:37): (1) Sync-LCMResearchSnapshot.ps1 empty-folder removal threw Access denied on a Google Drive folder and ended the run FAILED before MANIFEST.txt; folder and file deletion must be best-effort (WARN, retried next run). (2) lcm_db_store.py line 352: the [PURGE] print sits outside the purge branch; every --action dump ends with UnboundLocalError.
