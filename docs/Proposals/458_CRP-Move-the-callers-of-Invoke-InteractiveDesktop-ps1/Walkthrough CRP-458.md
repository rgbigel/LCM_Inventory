# Walkthrough: CRP-458 - Move the callers of Invoke-InteractiveDesktop.ps1 to do.exe and delete the script

Date: 2026-12-27 11:07:38

- Deviation: Register-LcmDesktopDaemon.ps1 is kept (the only installer of the DO logon task), now DO only.
- Added caller: SystemConfiguration ToggleSecure; its dispatcher branch never ran (wrong folder), removed.
- Left: modules/LcmDaemon and tools/modules/LcmDaemonCore (libraries of the removed daemon, loaded by tests).
- Evidence: CheckElevation 0 violations (before: 9).
- Live tests 2026-12-27 00:00:00, confirmed by the operator one at a time: Show-Actions -Open, Show-LastLog, standard display,
  Beyond Compare review, Cmd folder analysis, HaSSD06 viewer builder, lcm:// link without and with elevation.
- Faults found by these tests, both also present with the old launcher, fixed: /open drops arguments (programs now go
  through /execute); the lcm:// `start "title"` wrapper lost its quotes and started nothing.
- Fixed to make the test possible: Build-HaInventoryViewer used two variables it never set.
- Not run: Show-HaInventoryApp's changed branch (only for a second instance, none exists) and ToggleSecure (would change
  a security setting).
