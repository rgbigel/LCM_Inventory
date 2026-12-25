# Level-3 Tool Review CRP-427

Module: docs/Proposals/427_CRP-Elevation-model-correction-tools-admin-as-primary/Level3_Tool_Review.md
Purpose: Operator review (CRP-427 G4) of the conversion of the level-3 tools to yes/no plus permitted elevated calls.
Path: LCM_Inventory/docs/Proposals/427_CRP-Elevation-model-correction-tools-admin-as-primary/Level3_Tool_Review.md
Authors: Rolf, Claude (Anthropic)
Version: 10.8.0
Status: Accepted by the operator 2026-12-25 16:47:11 as it stands (73 yes, 13 no)
Date: 2026-12-25 16:33:56

---

## The Override Column

Leave it empty to accept **Proposed**. Write `yes` or `no` only where you want the other answer.

| | yes | no |
|:--|:--|:--|
| You (an admin) start the tool through LCM | may run elevated | runs with normal rights |
| The tool calls a permitted elevated action | allowed | refused |
| A non-admin user starts it | never elevated | never elevated |

**Reason** without `text search:` = I read the relevant lines of the script; with it = found by text search only, not read.

- Total 86: proposed yes 73, proposed no 13.

| # | Tool | Subsystem | Proposed | Permitted elevated actions | Reason | Override |
|---:|:---|:---|:---:|:---|:---|:---|
| 1 | AuthorizeMasterUser.ps1 | LCM_Inventory | yes | own | text search: calls AuthorizeMasterUser.ps1: ownership / ACL | |
| 2 | Create-LcmTool.ps1 | LCM_Inventory | yes | own | text search: calls Update-ToolCatalog.ps1: filter drivers, services, ownership / ACL, power / devices, SYSTEM privilege / psexec, Macrium image | |
| 3 | Disable-WakeDevices.ps1 | LCM_Inventory | yes | own | text search: power / devices | |
| 4 | Dismount-MacriumCurrentBaseline.ps1 | LCM_Inventory | yes | own | text search: Macrium image | |
| 5 | Initialize-AdminMode.ps1 | LCM_Inventory | no | own | only writes the ADMINMODE state file from group membership | |
| 6 | Invoke-ElevatedTest.ps1 | LCM_Inventory | yes | own | elevates itself when the tested repository requires elevation | |
| 7 | Invoke-InteractiveDesktop.ps1 | LCM_Inventory | yes | own, lcmdesktopdaemon.ps1 | text search: calls LcmDesktopDaemon.ps1: scheduled tasks | |
| 8 | Invoke-MacriumMountWorker.ps1 | LCM_Inventory | yes | own | text search: Macrium image | |
| 9 | LcmDesktopDaemon.ps1 | LCM_Inventory | yes | own | text search: scheduled tasks | |
| 10 | Make-Admin.ps1 | LCM_Inventory | no | own | only switches the ADMINMODE state | |
| 11 | Mount-MacriumBrowseDialog.ahk | LCM_Inventory | yes | own | types into the elevated Macrium dialog; needs the same level | |
| 12 | Register-LcmDesktopDaemon.ps1 | LCM_Inventory | yes | own, lcmdesktopdaemon.ps1 | text search: scheduled tasks, elevated scheduled task | |
| 13 | Repair-VolumeAcl.ps1 | LCM_Inventory | yes | own | text search: ownership / ACL | |
| 14 | Restore-SystemSettings.ps1 | LCM_Inventory | yes | own | text search: machine registry write, services, power / devices, machine environment | |
| 15 | Set-GitRoot.ps1 | LCM_Inventory | yes | own | text search: machine environment | |
| 16 | Set-LcmMachineRegistry.ps1 | LCM_Inventory | yes | own | writes LCM keys under HKLM | |
| 17 | Show-CmdFolderAnalysis.ps1 | LCM_Inventory | yes | own, invoke-interactivedesktop.ps1 | text search: disks / volumes, machine registry write | |
| 18 | Start-MacriumDailyBackup.ps1 | LCM_Inventory | yes | own, set-lcmmachineregistry.ps1 | text search: Macrium image | |
| 19 | Test-ExternalTools.ps1 | LCM_Inventory | no | none | no admin command in it or in what it calls | |
| 20 | Test-LcmDeterministicGate.ps1 | LCM_Inventory | no | own | only asks whether it is elevated | |
| 21 | @Repair_Diagnose-OneDriveSync.ps1 | LCM_Tools | yes | own | text search: scheduled tasks, ownership / ACL | |
| 22 | @Repair_Test-OneDriveSync.ps1 | LCM_Tools | yes | own | text search: scheduled tasks, ownership / ACL | |
| 23 | CleanWindowsUpdates.ps1 | LCM_Tools | yes | own | text search: services | |
| 24 | Disable.ps1 | LCM_Tools | yes | own | text search: scheduled tasks | |
| 25 | DiskAssignmentStatus.ps1 | LCM_Tools | yes | own | text search: boot configuration, disks / volumes | |
| 26 | Enable.ps1 | LCM_Tools | yes | own | text search: scheduled tasks | |
| 27 | GoAdm.ps1 | LCM_Tools | yes | own | opens an elevated console | |
| 28 | Install-GoEnvironment.ps1 | LCM_Tools | yes | own | runs the Go installer and sets the machine path | |
| 29 | InstallAutoDT_BG_Info.ps1 | LCM_Tools | yes | own | text search: scheduled tasks, elevated scheduled task | |
| 30 | KillLogitechUpdateFull.ps1 | LCM_Tools | yes | own | text search: services, scheduled tasks | |
| 31 | ProfileRecoveryToolkit.ps1 | LCM_Tools | no | own | diagnostics: reads HKLM, registers the app for the current user | |
| 32 | RenameTestFolders.ps1 | LCM_Tools | yes | own | text search: ownership / ACL | |
| 33 | Set-MachineWideExecutionPolicy.ps1 | LCM_Tools | yes | own | writes the machine-wide execution policy | |
| 34 | Test-PowerShellHklmState.ps1 | LCM_Tools | no | own | only reads HKLM | |
| 35 | Toggle Windows Search on off.ps1 | LCM_Tools | yes | own | text search: services | |
| 36 | Uninstall.ps1 | LCM_Tools | yes | own | text search: scheduled tasks | |
| 37 | UninstallAutoDT_BG_Info.ps1 | LCM_Tools | yes | own | text search: scheduled tasks | |
| 38 | asus-debloater.ps1 | LCM_Tools | yes | own | text search: services, scheduled tasks, power / devices | |
| 39 | @00-RegKeyDefaultTypeSet.cmd | SystemConfiguration | yes | own | writes HKEY_CLASSES_ROOT | |
| 40 | @00-Set_System_Font_Verdana-MedionPC.reg | SystemConfiguration | yes | own | text search: machine registry write | |
| 41 | @00-Set_System_Font_Verdana.reg | SystemConfiguration | yes | own | text search: machine registry write | |
| 42 | @00-Skip_TPM_Check_on_Dynamic_Update.cmd | SystemConfiguration | yes | own | text search: filter drivers, machine registry write, ownership / ACL | |
| 43 | @02-Set_the_date_and_time_format_(ADM_systemwide).ps1 | SystemConfiguration | yes | own | writes the settings of all users | |
| 44 | @04-Remove_Removable_Drive_Icon.reg | SystemConfiguration | yes | own | text search: machine registry write | |
| 45 | @05-Kill_Explorer_showing_friendly_names.reg | SystemConfiguration | yes | own | text search: machine registry write | |
| 46 | @07-Autorun_Entry_for_RenderLockScreen.cmd | SystemConfiguration | no | own | the script it starts does not exist on disk | |
| 47 | @10-More_Options_OFF.reg | SystemConfiguration | no | own | current user registry only | |
| 48 | @14-SecureDesktopOff.ps1 | SystemConfiguration | yes | own | writes the UAC policy under HKLM | |
| 49 | @15-PS7AppKiller.ps1 | SystemConfiguration | no | own | removes packages and settings of the current user | |
| 50 | @16-GoAdm_changer.ps1 | SystemConfiguration | yes | own | writes the profile for all users | |
| 51 | @17-FiraFonts.ps1 | SystemConfiguration | yes | own | installs fonts into C:\Windows\Fonts and HKLM | |
| 52 | @18-ShellNewPS1.ps1 | SystemConfiguration | no | own | current user registry only | |
| 53 | @19-DefineSecureD.ps1 | SystemConfiguration | yes | own | text search: ownership / ACL | |
| 54 | @20-KillLogitechUpdateFull.ps1 | SystemConfiguration | yes | own, kill-logitechupdate.ps1 | text search: calls Kill-LogitechUpdate.ps1: services, scheduled tasks | |
| 55 | @21-DesktopSubFoldersLauncher.cmd | SystemConfiguration | yes | own | starts the script that applies all customizations | |
| 56 | @22-FixMouseFlickerInvariants.ps1 | SystemConfiguration | yes | own, set-mouseflickerinvariants.ps1 | starts Set-MouseFlickerInvariants, which writes HKLM | |
| 57 | AcronisMiniFilterCleanup.cmd | SystemConfiguration | yes | own | text search: filter drivers, machine registry write, services, scheduled tasks | |
| 58 | Apply-AllCustomizations.ps1 | SystemConfiguration | yes | own | runs all customization scripts | |
| 59 | Diagnose-OneDriveSync.ps1 | SystemConfiguration | yes | own | text search: scheduled tasks, ownership / ACL | |
| 60 | Enter-PSSystemPrivilege.cmd | SystemConfiguration | yes | own | text search: SYSTEM privilege / psexec | |
| 61 | Enter-XYSystemPrivilege.cmd | SystemConfiguration | yes | own | text search: SYSTEM privilege / psexec | |
| 62 | Forced USO Unlock.cmd | SystemConfiguration | yes | own | text search: machine registry write, services, ownership / ACL | |
| 63 | Get-SystemAclAudit.ps1 | SystemConfiguration | yes | own | reads permissions of other user profiles | |
| 64 | GoAdm.ps1 | SystemConfiguration | yes | own | opens an elevated console | |
| 65 | Invoke-AcronisMiniFilterCleanup.cmd | SystemConfiguration | yes | own | text search: filter drivers, machine registry write, services, scheduled tasks | |
| 66 | Invoke-AsusDebloater.ps1 | SystemConfiguration | yes | own | text search: services, scheduled tasks, power / devices | |
| 67 | Kill-LogitechUpdate.ps1 | SystemConfiguration | yes | own | text search: services, scheduled tasks | |
| 68 | PS_SystemPrivilege.cmd | SystemConfiguration | yes | own | text search: SYSTEM privilege / psexec | |
| 69 | Repair-EdgeWebViewRuntime.ps1 | SystemConfiguration | yes | own | removes HKLM keys | |
| 70 | Repair-SystemAcl.ps1 | SystemConfiguration | yes | own | text search: ownership / ACL | |
| 71 | Repair-UserProfile.ps1 | SystemConfiguration | no | own | only reads the profile list, despite its name | |
| 72 | Reset-RecycleBin.ps1 | SystemConfiguration | yes | own | recreates the recycle bins of all users | |
| 73 | Restore-EnvironmentRegistryKeys.ps1 | SystemConfiguration | yes | own | text search: machine registry write | |
| 74 | Set-BluetoothAlwaysOn.ps1 | SystemConfiguration | yes | own | writes device settings under HKLM | |
| 75 | Set-MachineWideExecutionPolicy.ps1 | SystemConfiguration | yes | own | writes the machine-wide execution policy | |
| 76 | Set-MouseFlickerInvariants.ps1 | SystemConfiguration | yes | own | writes HKLM | |
| 77 | Set-SecureDVolume.ps1 | SystemConfiguration | yes | own | text search: ownership / ACL | |
| 78 | Set-WindowsSearchService.ps1 | SystemConfiguration | yes | own | text search: services | |
| 79 | SetBluetoothAlwaysOn.ps1 | SystemConfiguration | yes | own | writes device settings under HKLM | |
| 80 | Test-OneDriveSync.ps1 | SystemConfiguration | yes | own | text search: scheduled tasks, ownership / ACL | |
| 81 | Test-PowerShellHklmState.ps1 | SystemConfiguration | no | own | only reads HKLM | |
| 82 | Test-UserProfileHealth.ps1 | SystemConfiguration | no | own | only reads HKLM | |
| 83 | ToggleSecure.ps1 | SystemConfiguration | yes | own, invoke-interactivedesktop.ps1 | text search: calls LcmDesktopDaemon.ps1: scheduled tasks | |
| 84 | Unlock-ForcedUSO.cmd | SystemConfiguration | yes | own | text search: machine registry write, services, ownership / ACL | |
| 85 | XY_SystemPrivilege.cmd | SystemConfiguration | yes | own | text search: SYSTEM privilege / psexec | |
| 86 | asus-debloater.ps1 | SystemConfiguration | yes | own | text search: services, scheduled tasks, power / devices | |
