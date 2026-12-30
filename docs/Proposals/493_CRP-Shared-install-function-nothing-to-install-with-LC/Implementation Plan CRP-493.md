# Implementation Plan CRP-493

Date: 2026-12-30 12:29:34

1. `LCM_Shared/Modules/Install.psm1`: `Install-LcmTool` (LCM present: check trampoline and machine path; else standalone package below `<OneDrive>\DoT`), path helpers.
2. `Install-VolumeInventory.ps1` uses it (supersedes the launcher of BUG-491).
3. `VolumeInventory.ps1`: no crash without `Git_Root`.
4. Tests, tripartite docs of LCM_Shared, README of VolumeInventory; standalone test under `J:\Archiv-CMD\DoT`.

Open: the other installers (TimeStamper, InstallFonts, MacriumTemplateUpdater, BackgroundModifier) do not use the function yet.
