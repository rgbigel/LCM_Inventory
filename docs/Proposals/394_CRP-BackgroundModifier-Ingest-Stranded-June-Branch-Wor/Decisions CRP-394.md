# Decisions: CRP-394 - review of the merged June work

Date: 2026-12-29 18:15:35

Reached = loaded, directly or indirectly, from `Source/BackgroundModifier.ps1` or `Install/Setup.ps1`. Fill the Decision column; empty = accepted.

| No | Files | Finding | Proposed | Decision |
|---:|:---|:---|:---|:---|
| 1 | `-Help/` (7 files) | broken links to `D:/OneDrive/Git_Repositories/...`, a place that no longer holds the repository | delete | delete |
| 2 | `Modules/`: BackgroundStateMgr, BootTools, ConfigTools, InstallerTools, LoggingTools, ProfileTools, SchedulerTools, SystemTools, TaskTools, TimeTools, ValidationTools, WallpaperTools, BackgroundNoBlurReg | June modules not reached; LoggingTools defines a second `Write-Log` | delete (history keeps them) | delete |
| 3 | `Modules/CleanupTools.psm1`, `Install/AdminShell.ps1`, `Install/Verifyer.ps1` | not reached; call four scripts that do not exist | delete | delete |
| 4 | `Install/Cleanup.ps1`, `Disable.ps1`, `Enable.ps1`, `Uninstall.ps1` | not reached by Setup, but plausible maintenance commands you may run by hand | keep | delete |
| 5 | `Source/BackgroundApply.ps1`, `BackgroundSetterStart.ps1`, `BootIdentity.ps1`, `Modules/SetFlagsTool.psm1` | not reached; a copy of BackgroundApply also lies in the runtime folder `D:/OneDrive/cmd/PS` | keep until you confirm nothing starts them | delete |
| 6 | `scripts/check-and-report.ps1` | needs PSScriptAnalyzer, which is not installed; repository readiness covers checks | delete | delete |
| 7 | `Modules/StateTools.psm1`, second half (lines 414 to the end) | a second state interface appended by the merge; no caller | remove that half | delete |
| 8 | `Modules/ModeTools.psm1` `Apply-DebugMode` | has no effect: it sets preferences inside its own scope | report only, fix in a later item | delete |
| 9 | `docs/BackgroundModifier_v5.000.docx`, `Copilot-Anchor.md`, `ModuleDocumentation.md`, `assets/LogonBase.jpg` | documents and a picture, not code | keep | delete, except assets/LogonBase.jpg (installed by Setup.ps1) |
