# Walkthrough: CRP-517

Module: docs/Proposals/517/Walkthrough CRP-517.md  
Purpose: Open points of recent items  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 21:22:33

---

- Row 1: searched Start menu, desktop, SendTo, scheduled tasks, class and run registry keys, FileMenu Tools for the cmd folder. Found: task DesktopBGInfo_AutoGenerate; URL handlers bootnow and setdefault -> cmd\NextBoot-*.ps1 (missing); FileMenu commands 14 and 27 -> SaveClipboard.ps1 (missing). No shortcut; nothing pointed at the row 4 files.
- Row 4: deleted permanently TimeStamper.cmd, MacriumTemplateUpdater.cmd, MacriumTemplateUpdater_Install.cmd, runtimes TimeStamper, MacriumTemplateUpdater, BackgroundModifier.
- Row 5: the closing record of a cohort lists repository and commit; Pester 3 of 3.
- Row 8: help call of the 29 converted scripts: exit 0 for 24; fails for Invoke-LcmProtocol and Remove-LcmShortName (mandatory parameter); not run: Git_Restore_HubToLocal_All (no help switch), Archive-Conversations and Show-ToolsExplorer (work before help is handled); one script no longer exists.
- Row 11: RelocateJunctions -Undo on a temporary link: restored, both folders intact.

## Closing
### Result
- D rows: done (above). C row: CRP-523. K and untested T rows: CRP-524. Row 9 dropped. Rows 6, 7 seen by the operator.
- Open: all carried in CRP-524; the cohort path was not run.

### Completion record
Completed: 2026-12-31 21:28:42  
Accepted by: rgbig  
Commits: LCM_Inventory b37db4de
