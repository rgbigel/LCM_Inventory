# Walkthrough: BUG-438 - PUBLISH skips a governed repository without a remote and still marks its item pushed

Date: 2026-12-22 15:44:21

## Cause

SystemConfiguration is held by design (governed outside the LCM core, no convergence record; BUG-389). Two defects:
the hold was not reported (a repository without a remote counts 0 commits ahead), and the pushed transition checked
only repositories ahead of a remote, so CRP-434 became `pushed` while its SystemConfiguration commit stayed local.
The missing release mechanism is a design gap: CRP-439.

## Fix

`Invoke-LCM_Push.ps1` 10.8.16: an item stays completed while one of its repositories holds commits on no remote (held
with commits ahead, or without a remote); a held repository without a remote is reported with its local commit count.
Implementation 10.8.28 (section 3.6, LCM_PushEligibility row).

## Checks

| Check | Result |
|:--|:--|
| Parser `Invoke-LCM_Push.ps1` | 0 errors |
| Pester `LCM_PushEligibility.Tests.ps1` | 25 passed, 0 failed |
| `Invoke-LCM_Push.ps1 -DryRun` | reports "[SystemConfiguration] ... held back, no remote, 11 commit(s) stay local until LCM convergence." |
| Pushed transition | code path checked; live proof at the next PUBLISH with a held repository holding an item's commits |

## Known Effect

CRP-434 is `pushed` in the ledger although its SystemConfiguration commit `94e4069` is local (before this fix); the
ledger has no way back from `pushed` (only reinstate); the commit reaches a remote when CRP-439 releases
SystemConfiguration.