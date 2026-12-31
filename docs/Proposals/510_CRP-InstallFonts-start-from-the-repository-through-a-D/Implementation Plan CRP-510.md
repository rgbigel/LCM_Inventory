# Implementation Plan: CRP-510

Module: docs/Proposals/510/Implementation Plan CRP-510.md  
Purpose: Start cmd-folder tools from their repositories  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 14:56:51

---

| Repository | Change |
|:---|:---|
| LCM_Inventory | scan entries for InstallFonts, TimeStamper, NextBootTray, MacriumTemplateUpdater; DoT regenerated |
| InstallFonts, TimeStamper | installer and setup scripts removed; docs |
| MacriumTemplateUpdater | installer, setup and deployment contract removed; help text, contracts, inventory, docs |
| NextBootTray | installer only registers the logon task; launcher uses its own folder; runtime files ignored |
| BackgroundModifier | deploying installer removed, Setup.ps1 runs from the repository; docs |
| BootEntryManager | copy installer and its test removed; docs |
