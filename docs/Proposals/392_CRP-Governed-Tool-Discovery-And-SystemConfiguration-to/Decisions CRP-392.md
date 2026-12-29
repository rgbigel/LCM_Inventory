# Decisions: CRP-392 - classification choices

Date: 2026-12-29 18:05:00

Decided by the operator 2026-12-29 18:24:05: all as proposed, except row 9 = I (kept, no launcher).
Fill the Decision column; empty = the proposal is accepted. Codes: **T** tool (trampoline), **A** App entry, **I** internal (no trampoline), **M** manual instruction (listed, not launched), **L** move to LCM_Inventory, **R** retire (Git history keeps it).

## SystemConfiguration\Source

| No | Files | Proposed | Why | Decision |
|---:|:---|:---|:---|:---|
| 1 | `@00` to `@22` scripts, `.reg`, `.lnk` | T | numbered customization steps | as proposed |
| 2 | `@01-...Encryption.txt`, `@09-...Folder_Comments.txt`, `Use_OneNote_...Dev_Port-SM29D6P3.txt` | M | manual instructions | as proposed |
| 3 | `Apply-AllCustomizations.ps1` | A | runs all `@nn` steps | as proposed |
| 4 | `Get-InternetConnectivityData.ps1`, `Get-vEthernetData.ps1`, `Set-BluetoothAlwaysOn.ps1` | T | current versions | as proposed |
| 5 | `GetInternetConnectivityData.ps1`, `GetvEthernetData.ps1`, `SetBluetoothAlwaysOn.ps1` | R | older versions of row 4 | as proposed |
| 6 | `AcronisMiniFilterCleanup.cmd`, `Forced USO Unlock.cmd`, `PS_SystemPrivilege.cmd`, `XY_SystemPrivilege.cmd`, `Diagnose-OneDriveSync.ps1` | R | byte-identical to their renamed versions (checked 2026-12-29) | as proposed |
| 7 | `asus-debloater.ps1` | R | replaced by `Invoke-AsusDebloater.ps1` | as proposed |
| 8 | `@19-DefineSecureD.ps1` and `Set-SecureDVolume.ps1` | keep both as T | they differ; no proof that one replaces the other | as proposed |
| 9 | `9_Use_Stylefolder_for_Folder_Comments.txt`, `New Text Document.txt` | R | empty and stray files | I |
| 10 | `-- 2c ... Segoe.reg` | R | identical to `--_2c_...` | as proposed |
| 11 | `-- 2`, `-- 2a`, `-- 2b` and `--_2`, `--_2a`, `--_2b` `.reg` | keep, no trampoline | each pair differs | as proposed |
| 12 | `11_Restore_the_classic_context_menus...`, `Add_all_folders...`, `Restore Extra Folders...`, `force_office_links_desktop.reg` | T | usable registry steps without `@` number | as proposed |
| 13 | `ConvertTo-WorkspaceUtf8.ps1`, `Test-WorkspaceAsciiCompliance.ps1`, `Fix-LocalizedNames.ps1`, `Set-OneDriveGitExclusions.ps1`, `Stop-StuckGitProcess.ps1` | L | workspace rules, not machine setup | as proposed |
| 14 | Maintenance and diagnostics scripts (all other `Get-`, `Repair-`, `Set-`, `Test-`, `Enter-`, `Invoke-` files, `GoAdm.ps1`, `ToggleSecure.ps1`, `Kill-LogitechUpdate.ps1`, `Reset-RecycleBin.ps1`, `Restore-EnvironmentRegistryKeys.ps1`, `DismItFromE.cmd`, `Unlock-ForcedUSO.cmd`, `Search-Everywhere.cmd`, certificate search) | T | | as proposed |
| 15 | `Install-OCRTools.ps1`, `Install-Tesseract.ps1`, `Install-PowerShell7Runtime.ps1`, `Invoke-BatchOcr.ps1`, `Build-MacriumScheduleTemplate.ps1`, `Save-Clipboard.ps1` | T | installers and user utilities | as proposed |
| 16 | New since 2026-12-01: `Install-MermaidCli.ps1`, `Repair-ExternalToolPaths.ps1`, `Repair-NodeNpm.ps1` | T | maintenance procedures | as proposed |

## Other repositories

| No | Files | Proposed | Decision |
|---:|:---|:---|:---|
| 17 | every `tools\Test-RepoReadiness.ps1`, `tools\Invoke-ElevatedTest.ps1` | I | as proposed |
| 18 | `AuthorizeMasterUser.ps1`, `BackgroundModifier.ps1`, `BootEntryManager.ps1`, `VolumeInventory.ps1` | A | as proposed |
| 19 | AuthorizeMasterUser `ACL-Check.ps1`, `ACL-Check-NoElev.ps1`, `ACL-Fix.ps1` | I (no headers, purpose unproven) | as proposed |
| 20 | BackgroundModifier harness, renderer, setter and `Install\*.ps1`; `BootEntryManager_Install.ps1`; `Get-RecoveryVolume.ps1`, `Install-VolumeInventory.ps1` | I | as proposed |
| 21 | `DiskAssignmentStatus.ps1` | T | as proposed |

## Duplicates in General_Tools (all four copies still exist)

| No | Files | Proposed | Decision |
|---:|:---|:---|:---|
| 22 | `General_Tools\tools`: `asus-debloater.ps1`, `GoAdm.ps1`, `Set-MachineWideExecutionPolicy.ps1`, `Test-PowerShellHklmState.ps1` | R (SystemConfiguration keeps the maintained versions) | as proposed |

## Open question

| No | Question | Proposed | Decision |
|---:|:---|:---|:---|
| 23 | An App installed into the runtime `cmd` folder: does its trampoline start the repository script or the installed copy? | repository script | as proposed |
