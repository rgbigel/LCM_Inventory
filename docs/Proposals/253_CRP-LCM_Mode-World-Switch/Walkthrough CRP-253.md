# CRP-253 Walkthrough

## Initial Exploratory & Setup Steps Completed (2026-10-13 00:00:00)

1. **Physical Copy**:
   - Initialized `D:\Git_World` via `robocopy /E /XJ` from `D:\Git_Repositories` (32,562 files transferred, 879.26 MB).

2. **Storage Separation**:
   - Removed all 19 Git Root core assets and `LCM_*` directories (`.git`, `docs`, `LCM_Tools`, `LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Backup`, etc.) from `D:\Git_World`.
   - Verified `D:\Git_World` contains strictly the 15 child application/utility repositories.

3. **Tool Implementation & Execution**:
   - Implemented `LCM_Inventory/tools/Initialize-GitWorld.ps1` following all LCM PowerShell standards (`RULE-PS-001` - `RULE-PS-021`).
   - Executed `Initialize-GitWorld.ps1`, establishing:
     - 15 valid `.agents/rules` NTFS junctions pointing to `D:\Git_Repositories\LCM_AI\.agents\rules`.
     - 1 updated `.gitignore` (`RollingCalendar`).
     - Global Git `safe.directory` configured for `D:/Git_World/*`.

4. **Git Root Invariant Maintained**:
   - `D:\Git_Repositories` was completely untouched and remains 100% operational as-is.
   - All further linkage into Git Root is deferred to the future operational switch.

---

## 5. Status & Design Update (2026-11-09 00:00:00)
- **Status**: Postponed (`HELD`), actively retained in the proposal registry.
- **Operator Direction**: The proposal will incorporate an exposed/configurable `Git_Root` variable pointing to sandbox copies, integrating the operator's existing scripts that switch internal junctions to sandbox targets.

## 2026-12-28: Sandbox on a mounted image or saved copy

Built `tools/lcm_sandbox.py` and the guard that keeps `bcr` and the dismount tool off sandbox drives.

Decisions taken on the way: one live script, no copy on `C:`; the second pull of a sandbox is refused by its creation time; `_blobs` is never rewritten.

Test evidence: `tests/test_lcm_sandbox.py` 16 of 16; `tests/LcmSandboxDrive.Tests.ps1` 3 of 3; `flake8` clean; PowerShell parser clean. The older Macrium tests were not run.

Not tested live: no command has run against a real sandbox drive. The open items are carried by the follow-up proposal.

Accepted by the operator 2026-12-28 00:00:00 ("accept 253") after the `bcr` review.
