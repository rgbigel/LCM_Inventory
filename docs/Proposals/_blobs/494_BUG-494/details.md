---
CRP-ID: BUG-494
column_name: details
title: "InstallFonts: installer launcher path wrong, exit 0 after failures, Windows PowerShell fallback"
---
Found 2026-12-30 while onboarding (CRP-394), recorded in InstallFonts docs/Implementation.md: InstallFonts_Install.cmd points to a path that does not exist; InstallFonts.ps1 exits 0 when files failed; the launchers fall back to Windows PowerShell (RULE-PS-019).
