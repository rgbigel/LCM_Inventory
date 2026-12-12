---
CRP-ID: BUG-401
column_name: reinstatement_changes
title: "Google Drive mirror diverges from the workspace after GoodNight"
---
Revision 2 (PUBLISH 2026-12-12 19:0x): 2456 empty mirror folders stay Prune Deferred on every run; they carry the ReadOnly attribute (copied BC_Review baseline exports) and Directory.Delete refuses read-only folders. Clear ReadOnly on mirror-owned files and folders before deleting them.
