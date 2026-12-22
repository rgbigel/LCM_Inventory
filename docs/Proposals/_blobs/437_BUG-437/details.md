---
CRP-ID: BUG-437
column_name: details
title: "BUG: PUBLISH lockstep preflight refuses a core repository whose remote the push would create"
---
Operator PUBLISH 2026-12-22 failed before any push: "PUSH lockstep preflight requires 'LCM_Supervision_Inventory' to have a Git remote." The new core repository (CRP-416) has 2 commits and no remote; Invoke-LCM_Push.ps1 marks such a repository NeedsRemote (CRP-406 revision 3: its private remote is created in step 4b right before its push), but Test-LCM_PushCohort (modules/LCM_PushEligibility.psm1) refuses every core repository without HasRemote and ignores NeedsRemote. Target: the lockstep preflight accepts a core repository marked NeedsRemote (remote created by the push itself); every other refusal stays.
