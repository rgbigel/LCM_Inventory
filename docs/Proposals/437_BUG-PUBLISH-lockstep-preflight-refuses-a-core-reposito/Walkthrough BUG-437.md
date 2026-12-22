# Walkthrough: BUG-437 - PUBLISH lockstep preflight refuses a core repository whose remote the push would create

Date: 2026-12-22 15:17:53

Cause: `Test-LCM_PushCohort` refused every core repository without `HasRemote`; `Invoke-LCM_Push.ps1` marks a
repository with commits and no remote `NeedsRemote` and creates its private remote in step 4b (CRP-406 revision 3).
Operator rule: a missing remote is always created first, then pushed.

| Check | Result |
|:--|:--|
| Parser `LCM_PushEligibility.psm1`, `LCM_PushEligibility.Tests.ps1` | 0 errors |
| Pester `LCM_PushEligibility.Tests.ps1` | 25 passed, 0 failed (new: accepts NeedsRemote core repository; still refuses one without NeedsRemote) |
| `Invoke-LCM_Push.ps1 -DryRun` | preflight passes, dry run lists the push cohort |