---
CRP-ID: BUG-438
column_name: bcr_disposition_notes
title: "BUG: PUBLISH skips a governed repository without a remote and still marks its item pushed"
---
[CRP-436, BUG-438, CRP-439] Operator acceptance 2026-12-22 (complete 436 438 439). CRP-436: SystemConfiguration procedure P5 (Claude Code temp folder on D:, scratchpad and task outputs below LCM_Inventory\scratch\claude, old 3.4 GB moved from C:, Everything exclusion dropped by operator decision; 5.6 auto-compact user settings); open item 2 dropped (no permanent collector), open item 3 done (Implementation 10.2.7 catalog link to tools.db). BUG-438: an item stays completed while one of its repositories holds commits on no remote; held repository without remote reported (Invoke-LCM_Push 10.8.16). CRP-439: no held repositories - readiness decides PUBLISH; gate 1 / gate 2 repairs with checkpoint commit (Repair-LcmLineEndings 10.8.7 --strip-bom); not-governed repositories not pushed, listed with onboarding steps (LCM_PushEligibility 10.8.6); Requirements REQ-WINV-020, Implementation 3.6. Code of BUG-438 / CRP-439 was already in local commit 55e6dda (CRP-440 disk-state commit).
