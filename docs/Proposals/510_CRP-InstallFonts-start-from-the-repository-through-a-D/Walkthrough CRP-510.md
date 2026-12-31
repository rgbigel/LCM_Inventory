# Walkthrough: CRP-510

Module: docs/Proposals/510/Walkthrough CRP-510.md  
Purpose: Start cmd-folder tools from their repositories  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 14:56:51

---

## Test evidence (2026-12-31 14:56:51)
- DoT launcher help call exit 0: InstallFonts, TimeStamper, MacriumTemplateUpdater, BootEntryManager, BackgroundModifier. NextBootTray has no help call (it would start the tray) and was not run.
- Pester: DotIntegrity, ToolPermissionLevels, ToolValidation, TrampolineBanner, BootEntryManager: all passed (20 of 20).
- FileMenu Tools commands 1/4-1/6 now start DoT\TimeStamper.cmd (old values: FileMenuTools-before.reg).
- Logon task NextBootTray-LogonElevated: DO refused elevation; NextBootTray\Install-NextBootTray.ps1 run on operator instruction with the Windows prompt (2026-12-31 15:34:12); the task now starts the repository script.

## Cmd-folder files waiting for the operator's confirmation
TimeStamper.cmd, MacriumTemplateUpdater.cmd, MacriumTemplateUpdater_Install.cmd, runtimes\TimeStamper, runtimes\MacriumTemplateUpdater, runtimes\BackgroundModifier.

## Closing
Completed: 2026-12-31 15:34:39

| Result | |
|:---|:---|
| Target state | met: six tools start from their repositories through DoT launchers |
| Help call through the launcher | met for five; NextBootTray not run (no help call) |
| DoT integrity | met (integrity test passed) |
| Outside callers repointed | met: FileMenu Tools entries, logon task |
| Cmd-folder files removed only after confirmation | nothing removed; confirmation still open |

Commits: LCM_Inventory 65dd8482, LCM_AI 977d798, General_Tools 8f62268, InstallFonts 136b7c6, TimeStamper df14a0b, NextBootTray de51458, BackgroundModifier b8caa02, BootEntryManager 30e453c, MacriumTemplateUpdater 7586fd2.
