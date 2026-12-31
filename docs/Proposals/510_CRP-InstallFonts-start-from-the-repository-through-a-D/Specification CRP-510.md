# Specification: CRP-510

Module: docs/Proposals/510_CRP-InstallFonts-start-from-the-repository-through-a-D/Specification CRP-510.md  
Purpose: Start cmd-folder tools from their repositories through DoT launchers, drop the deployment to the cmd folder  
Path: LCM_Inventory/docs/Proposals/510_CRP-InstallFonts-start-from-the-repository-through-a-D/Specification CRP-510.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-31 14:51:06

```yaml
CRP-ID: CRP-510
Title: Start cmd-folder tools from their repositories through DoT launchers, drop the deployment to the cmd folder
Scope: InstallFonts, TimeStamper, NextBootTray, BackgroundModifier, BootEntryManager, MacriumTemplateUpdater
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-31 14:51:06
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-31: these six tools install launchers (and partly runtime copies) into `D:\OneDrive\cmd`. They are to start from their repositories through generated DoT launchers instead.
- Review: this Specification; Plan and Walkthrough follow with `do`.

## 2. Gate 0 Contract
### Target State
Each of the six tools starts from its repository through a generated DoT launcher; its installer writes no launcher and no runtime copy into the cmd folder; README and docs say so.

### Invariants and Exit Criteria
- Each tool's help call works through its DoT launcher; DoT integrity has 0 dangling and 0 unowned.
- Every outside caller points to the new target before the old file is removed.
- Files in the cmd folder are removed only after the operator confirms the list.

### Explicit Non-Goals
- Moving DoT itself (CRP-509).
- Changing what the tools do.
- Cmd-folder files that belong to none of the six tools.

## 3. Known Findings (2026-12-31)
| Tool | DoT launcher | Finding |
|:---|:---|:---|
| InstallFonts | none | no launcher and no runtime copy on this PC |
| TimeStamper | none | FileMenu Tools entry calls cmd\TimeStamper.cmd |
| NextBootTray | none | logon task points to cmd\NextBootTray.ps1, which is missing |
| MacriumTemplateUpdater | none seen | installer uses C:\OneDrive\cmd |
| BackgroundModifier | yes | runtime copy still exists |
| BootEntryManager | yes | only the installer is left over |

Not yet checked: registry entries, shortcuts and context menu entries that the installers create.
