---
CRP-ID: CRP-017
column_name: details
title: "Resolve Broken Path Delegation in Numbered Legacy Alias Wrappers (@21-FixMouseFlickerInvariants.ps1 & @20-KillLogitechUpdateFull.ps1)"
---
Fix invalid target path resolution in @21-FixMouseFlickerInvariants.ps1 (ShortName FixMouseFlicker) and @20-KillLogitechUpdateFull.ps1 (ShortName KillLogitechFull) where relative fallback ..\..\tools\ resolves to non-existent paths when launched from tools/ or ShowTools web dashboard. Implement dynamic multi-candidate path resolution.
