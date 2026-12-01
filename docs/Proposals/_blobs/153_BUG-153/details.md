---
CRP-ID: BUG-153
column_name: details
title: "Reverse-Dependency Scanner Self-Match Exclusion for Automations and Scripts"
---
In Show-HaInventoryApp.ps1 and Invoke-HaRenameCascade.ps1, the reverse dependency reference scanner (countEntityReferences, scanEntityReverseDependencies, scanDeviceReverseDependencies) matched the target entity against itself during automation and script renaming/deletion scans, falsely reporting active self-references. Implement strict self-match exclusion guards.
