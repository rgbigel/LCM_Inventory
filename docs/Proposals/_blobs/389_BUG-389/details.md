---
CRP-ID: BUG-389
column_name: details
title: "Push Convergence Test Uses Audited Version That Is Always Current"
---
Found 2026-11-20 after the 10.8.4 push: Get-LCM_UnconvergedPushRepositories (BUG-380 review item 10) treats a governed repository as converged when inventory CurrentLCMVersion equals the active LCM version; Invoke-LCM_Audit sets 10.8.4 for every governed repository (from the shared baseline), so the next push would push AuthorizeMasterUser, BackgroundModifier, BGMSAMVInv, BootEntryManager, VolumeInventory against the operator rule "do not push if not brought to LCM convergence". Convergence needs a real criterion (operator decision).
