# Implementation Plan BUG-491

Date: 2026-12-30 12:08:49

1. `VolumeInventory/scripts/Install-VolumeInventory.ps1` writes a `VolumeInventory.cmd` launcher (`%Git_Root%`) instead of copying the script.
2. `README.md` and `docs/README.md` state the current behaviour and structure.
3. Delete `VolumeInventory.ps1` and `Get-RecoveryVolume.ps1` in `D:\OneDrive\cmd\@Archived_Legacy_Onboarded`.
