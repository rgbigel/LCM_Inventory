# Implementation Plan BUG-494

Date: 2026-12-30 12:35:54

1. `InstallFonts/Install/Setup.ps1`: installer launcher uses `%Git_Root%`; no Windows PowerShell; `-CmdRoot` for testing.
2. `InstallFonts/Source/InstallFonts.ps1`: exit 1 after failures.
3. `docs/Implementation.md` updated.
