# Walkthrough: CRP-427 - Elevation model correction: tools.admin as primary eligibility, atom check secondary

Date: 2026-12-22 12:01:49

## Path Taken (2026-12-25 00:00:00, Claude)

- Converted from the accepted review: 76 tools yes (73 level 3, 3 level 2), 279 no, 86 permission rows, 22 elevated
  intent keys cleared (no eligible tool lists them). Backup `scratch/db-backups/tools-20261225_165758_020109.sql`;
  previous daemon `scratch/do-build/do-before-crp427.exe`. Daemon 10.2.22 deployed.
- Own decisions: the DO client and gateway processes are not callers (their command lines carry the request); an
  eligible tool without a list gets its own action; `Admin` entries removed from the overrides file (6 tools);
  `Write-Host` lines are not calls; `atom_permissions` stays, empty.

## Test Evidence

- `go test` (elevation decision, grant and deny cases) passed, `test_lcm_atoms.py` 13 / 13, Pester
  `ToolPermissionLevels` and `LcmElevatedDaemon` 19 / 19, syntax checks clean (the two daemon class files report only
  their cross-file types when parsed alone).

## Launchers (operator decision 2026-12-25 00:00:00, option A)

A script that runs another in the same process hides it from the daemon, so the outermost script is the caller. Made
eligible with the actions they reach: `Invoke-MacriumBcrReview`, `Fix-Documentation`, `Invoke-ProposalAction`,
`Invoke-BcrDispatcher`, `Invoke-LCM_GoodMorning` (mount worker, registry atom), `Start-MacriumDailyBackup` and
`Mount-MacriumLatestBaseline` (same two), `Repair-ExternalToolPaths` (`Set-GitRoot`). Store now 82 yes, 274 no, 99
permission rows; daemon redeployed. A new launcher of these scripts needs the same entry.

Dry run through `GET /api/elevation/verify`: granted for the BCR, proposal-action, GoodMorning, backup and repair
callers; refused for a not eligible caller and for an unlisted action. Pester 19 / 19, Python 13 / 13, `go test` passed.

## Live Test (operator)

| # | Action | Expected | Result |
|--:|:--|:--|:--|
| 1 | non-elevated console: `DiskAssignmentStatus` | an elevated console opens and shows the status | pass 2026-12-26 00:00:00 (operator) |
| 2 | `do.cmd "pwsh.exe -File LCM_Inventory\tools\Make-Admin.ps1" -elevated -sync` | `REFUSED`, nothing runs | pass 2026-12-26 00:00:00 (run by Claude): exit 1, refused, nothing run; reason: the command names no elevated atom |

## Open Items

1. 11 findings of the consistency check remain, accepted with option A as part of the retirement of
   `Invoke-InteractiveDesktop.ps1` and the old daemon scripts (carried in CRP-373): 7 name the retired dispatcher, 3 the
   old daemon scripts, 1 the AHK helper of the mount worker. The exit criterion "zero" is not met until then.
2. `LcmDesktopDaemon` / `Invoke-InteractiveDesktop` retirement stays a separate item (section 4 of the Specification). Carried to CRP-373.
