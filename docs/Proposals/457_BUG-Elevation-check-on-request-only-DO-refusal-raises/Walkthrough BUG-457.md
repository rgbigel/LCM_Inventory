# Walkthrough: BUG-457 - Elevation check on request only, DO refusal raises, link guard entry and message

Date: 2026-12-27 10:50:25

Path taken:
- New `tools/Test-LcmElevationConsistency.py` (`CheckElevation`); check removed from `Export-LcmElevationPolicy.py`.
- One sentence in RULE-ELEV-001 names the check and when it runs.
- Catalog: mount worker permission added; launcher built. `lcm_junction_guard.py --apply` run.

Evidence:
- `CheckElevation`: 9 findings (before 11). All are real script runs by non-eligible tools.
- Link guard check OK; rule drift check OK.
- A refused elevated request through `Invoke-LcmDaemonCommand` raised `DO REFUSED` with the daemon's reason.

Open (operator decision): 7 tools run the retired `Invoke-InteractiveDesktop.ps1`, still marked elevated;
`Invoke-LcmAction` and `Show-LcmDaemon` run the daemon scripts, also marked elevated.
