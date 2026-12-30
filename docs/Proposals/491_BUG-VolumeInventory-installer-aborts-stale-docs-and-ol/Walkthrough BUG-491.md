# Walkthrough BUG-491

Date: 2026-12-30 12:08:49

- Installer: parse 0 errors; installed into a scratch folder; the launcher ran the script with -PassThru.
- Pester `VolumeInventory/tests`: 11 passed, 0 failed.
- Both archive copies deleted (operator 2026-12-30). Their code equals the repository scripts apart from header and comments (Get-RecoveryVolume.ps1) or was the outdated May version (VolumeInventory.ps1).
- Not run: installation into D:\OneDrive\cmd.
