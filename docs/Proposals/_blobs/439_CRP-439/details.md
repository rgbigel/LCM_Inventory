---
CRP-ID: CRP-439
column_name: details
title: "Convergence record releases a governed repository for PUBLISH"
---
Found with BUG-438 (2026-12-22): a governed repository outside the LCM core is held from push "until a convergence record releases it" (operator 2026-11-20, BUG-389), but no release record exists yet (LCM_PushEligibility.psm1: "the release record arrives with the first convergence CRP"), so SystemConfiguration, BackgroundModifier, AuthorizeMasterUser, BGMSAMVInv, BootEntryManager, Rename_ByContent, VolumeInventory stay local for good (SystemConfiguration: no remote, 11 local commits incl. CRP-434). Target: a convergence record (where, who sets it, what it certifies) that releases a repository; a released repository gets its private remote first and is pushed (operator rule).
