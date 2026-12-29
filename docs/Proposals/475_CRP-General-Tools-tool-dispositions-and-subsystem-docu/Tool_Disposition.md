# Tool Disposition List (draft)

Module: docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Tool_Disposition.md  
Purpose: Operator review list for the General_Tools CRP: one row per catalogued tool in scope, with physical home, evidence and a proposed disposition; the operator fills the last column.  
Path: LCM_Inventory/docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Tool_Disposition.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.7.4
Status: Draft (pre-filled by Claude, awaiting operator dispositions)  
Date: 2026-11-16 19:05:47

---


> Refreshed 2026-12-27 00:00:00 (CRP-475): paths follow the rename to General_Tools; "State" says whether the file at that home still exists (a GONE row needs no decision). Evidence texts are those of 2026-11-16 00:00:00. A: 18 present, 23 gone; B: 15 present, 4 gone; C: 10 present, 2 gone; D: 10 present, 0 gone; E: 154 present, 5 gone.
## How to Use

- Source: `tools.db` (read-only, 2026-11-16 00:00:00), physical homes resolved through symbolic links, SHA-256 comparison of every script in LCM_*, SystemConfiguration, HaSSD06 and HaSSD06_Inventory.
- Dispositions: `keep` (good to use), `move` (to the home in column "Proposed home"), `delete` (junk or duplicate copy), `retire` (obsolete, keep history), `combine A into B`, `check` (needs a look first). A `?` marks low confidence.
- Fill column **Operator** with `ok` to accept the proposal, or write your own disposition. Rows left empty are not applied.
- Mechanical catalog fixes (subsystem = physical home, link path vs. home) need no disposition; they are listed in the last section for information.

## A. Duplicates and partial copies (41)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | State 2026-12-27 00:00:00 | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| 642 | analyzelcmcomponents | HaSSD06 | `LCM_Inventory\tools\analyze_lcm_components.py` | namesake: HaSSD06\analyze_lcm_components.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 643 | BuildHaInventoryViewer | HaSSD06 | `LCM_Inventory\tools\Build-HaInventoryViewer.ps1` | namesake: HaSSD06_Inventory\tools\Build-HaInventoryViewer.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 645 | checkspecific | HaSSD06 | `LCM_Inventory\tools\check_specific.py` | namesake: HaSSD06\check_specific.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 647 | deepdevicescan | HaSSD06 | `LCM_Inventory\tools\deep_device_scan.py` | namesake: HaSSD06\deep_device_scan.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 649 | extracthacentralregistry | HaSSD06 | `LCM_Inventory\tools\extract_ha_central_registry.py` | namesake: HaSSD06_Inventory\tools\extract_ha_central_registry.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 650 | extracthaupdatecrps | HaSSD06 | `LCM_Inventory\tools\extract_ha_update_crps.py` | namesake: HaSSD06\extract_ha_update_crps.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 653 | habackup | HaSSD06 | `LCM_Inventory\tools\invoke_ha_backup.py` | namesake: HaSSD06\tools\invoke_ha_backup.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 654 | hacoreupdate | HaSSD06 | `LCM_Inventory\tools\invoke_ha_core_update.py` | namesake: HaSSD06\tools\invoke_ha_core_update.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 656 | HaListUpdates | HaSSD06 | `LCM_Inventory\tools\list_all_updates.py` | namesake: HaSSD06\list_all_updates.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 657 | HaLogs | HaSSD06 | `LCM_Inventory\tools\inspect_ha_logs.py` | namesake: HaSSD06\inspect_ha_logs.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 658 | HaRenameCascade | HaSSD06 | `LCM_Inventory\tools\Invoke-HaRenameCascade.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaRenameCascade.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 659 | HaService | HaSSD06 | `LCM_Inventory\tools\Invoke-HaService.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaService.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 640 | HaUpdateGate | HaSSD06 | `LCM_Inventory\tools\Invoke-HaUpdateGate.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaUpdateGate.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 660 | LCMSupervisionTestRepoReadiness | HaSSD06 | `LCM_Supervision\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Supervision readiness gate catalogued as HaSSD06; 6 diverged Test-RepoReadiness.ps1 copies | LCM_Supervision | combine ? | present |  |
| 661 | LCMToolsTestRepoReadiness | HaSSD06 | `General_Tools\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Tools readiness gate catalogued as HaSSD06; 6 diverged copies | General_Tools | combine ? | present |  |
| 663 | RegisterBleSupervisionTask | HaSSD06 | `LCM_Inventory\tools\Register-BleSupervisionTask.ps1` | namesake: HaSSD06\tools\Register-BleSupervisionTask.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 664 | scancommunityissues | HaSSD06 | `LCM_Inventory\tools\scan_community_issues.py` | namesake: HaSSD06\scan_community_issues.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 665 | searchsyssensors | HaSSD06 | `LCM_Inventory\tools\search_sys_sensors.py` | namesake: HaSSD06\search_sys_sensors.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 639 | ShowHaAuthDialog | HaSSD06 | `LCM_Inventory\tools\Show-HaAuthDialog.ps1` | namesake: HaSSD06\tools\subsystem\Show-HaAuthDialog.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 666 | ShowHaInventoryApp | HaSSD06 | `LCM_Inventory\tools\Show-HaInventoryApp.ps1` | namesake: HaSSD06_Inventory\tools\Show-HaInventoryApp.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 667 | TestHaRepoReady | HaSSD06 | `HaSSD06_Inventory\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1; HaSSD06_Inventory readiness gate; 6 diverged copies | HaSSD06 | combine ? | present |  |
| 668 | TestRepoReadiness | HaSSD06 | `LCM_Inventory\tools\Test-RepoReadiness.ps1` | namesake: LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Inventory readiness gate catalogued as HaSSD06; 6 diverged copies | LCM_Inventory | combine ? | present |  |
| 641 | UpdateHaInventory | HaSSD06 | `LCM_Inventory\tools\Update-HaInventory.ps1` | namesake: HaSSD06_Inventory\tools\Update-HaInventory.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | none: file gone | GONE |  |
| 710 | ElevatedTest | LCM_Inventory | `LCM_Inventory\tools\Invoke-ElevatedTest.ps1` | namesake: LCM_Shared\tools\Invoke-ElevatedTest.ps1; namesake LCM_Shared/tools/Invoke-ElevatedTest.ps1 (diverged) | LCM_Inventory | combine ? | present |  |
| 760 | SafeCopy | LCM_Inventory | `LCM_Inventory\tools\Safe-Copy.ps1` | two SafeCopy implementations (Safe-Copy.ps1 4.3 KB, SafeCopy.ps1 2.4 KB) | General_Tools | combine 850 into 760 | present |  |
| 810 | @RepairDiagnoseOneDriveSync | LCM_Tools | `LCM_Inventory\tools\@Repair_Diagnose-OneDriveSync.ps1` | identical: LCM_Inventory\tools\@Repair_Test-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Test-OneDriveSync.ps1; four byte-identical copies (Diagnose = Test) in LCM_Inventory and LCM_Tools; OneDriveMaintenance repository may be the real home | General_Tools | none: file gone | GONE |  |
| 811 | @RepairTestOneDriveSync | LCM_Tools | `LCM_Inventory\tools\@Repair_Test-OneDriveSync.ps1` | identical: LCM_Inventory\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Test-OneDriveSync.ps1; byte-identical to 810 | General_Tools | none: file gone | GONE |  |
| 812 | Activate | LCM_Tools | `General_Tools\tools\Activate.ps1` | link; identical: LCM_Tools\tools\Activate_py.ps1; byte-identical to Activate_py.ps1; looks like a Python venv activation script, not a tool | General_Tools | delete ? | present |  |
| 813 | Activatepy | LCM_Tools | `General_Tools\tools\Activate_py.ps1` | link; identical: LCM_Tools\tools\Activate.ps1; byte-identical to Activate.ps1; venv activation script | General_Tools | delete ? | present |  |
| 818 | Bad CopyJunctionsOnly | LCM_Tools | `General_Tools\tools\Bad Copy-JunctionsOnly.ps1` | link; name says "Bad"; junction-only copy experiment | General_Tools | delete ? | present |  |
| 826 | deactivate | LCM_Tools | `General_Tools\tools\deactivate.ps1` | link; venv deactivate script | General_Tools | delete ? | present |  |
| 827 | DesktopSubFoldersLauncher | LCM_Tools | `General_Tools\tools\DesktopSubFoldersLauncher.ps1` | link; SystemConfiguration has @21-DesktopSubFoldersLauncher.cmd | SystemConfiguration | delete ? | present |  |
| 837 | GetDevicePathfromDeviceName | LCM_Tools | `General_Tools\tools\Get-DevicePath-from-DeviceName.ps1` | link; SystemConfiguration has Get-DevicePathFromDeviceName.ps1 | SystemConfiguration | combine ? | present |  |
| 845 | KillLogitechUpdateFull | LCM_Tools | `LCM_Inventory\tools\KillLogitechUpdateFull.ps1` | identical: LCM_Tools\tools\KillLogitechUpdateFull.ps1; identical copies in LCM_Inventory and LCM_Tools; SystemConfiguration has @20-KillLogitechUpdateFull.ps1 | SystemConfiguration | none: file gone | GONE |  |
| 850 | LCMToolsSafeCopy | LCM_Tools | `General_Tools\tools\SafeCopy.ps1` | link; second SafeCopy implementation | General_Tools | combine 850 into 760 | present |  |
| 864 | RunShell | LCM_Tools | `General_Tools\tools\RunShell.ps1` | link; RunShell: queue item (delete script and catalog row) | General_Tools | delete | present |  |
| 873 | SystemConfigurationasusdebloater | LCM_Tools | `LCM_Inventory\tools\asus-debloater.ps1` | identical: LCM_Tools\tools\asus-debloater.ps1; namesake: SystemConfiguration\Source\asus-debloater.ps1; copy (8.6 KB, also in LCM_Tools) of SystemConfiguration/Source/asus-debloater.ps1 (8.8 KB) | SystemConfiguration | none: file gone | GONE |  |
| 875 | SystemConfigurationGoAdm | LCM_Tools | `General_Tools\tools\GoAdm.ps1` | link; namesake: SystemConfiguration\Source\GoAdm.ps1; partial copy (1.6 KB) of SystemConfiguration/Source/GoAdm.ps1 (7.4 KB) | SystemConfiguration | delete | present |  |
| 877 | SystemConfigurationsearch certificate stores for private key container Guids | LCM_Tools | `General_Tools\tools\search certificate stores for private key container Guids.ps1` | link; namesake: SystemConfiguration\Source\search certificate stores for private key container Guids.ps1; partial copy (0.7 KB) of the SystemConfiguration certificate-store search (2.4 KB) | SystemConfiguration | delete | present |  |
| 879 | SystemConfigurationSetMachineWideExecutionPolicy | LCM_Tools | `General_Tools\tools\Set-MachineWideExecutionPolicy.ps1` | link; namesake: SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1; partial copy (1.6 KB) of SystemConfiguration/Source/Set-MachineWideExecutionPolicy.ps1 (7.1 KB) | SystemConfiguration | delete | present |  |
| 882 | TestPowerShellHklmState | LCM_Tools | `General_Tools\tools\Test-PowerShellHklmState.ps1` | link; namesake: SystemConfiguration\Source\Test-PowerShellHklmState.ps1; partial copy (1.0 KB) of SystemConfiguration/Source/Test-PowerShellHklmState.ps1 (6.1 KB) | SystemConfiguration | delete | present |  |

## B. Retire candidates (19)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | State 2026-12-27 00:00:00 | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| 695 | APPLY | LCM_Inventory | `LCM_Inventory\tools\APPLY.ps1` | APPLY fix-module runner of the legacy .copilot profile; .copilot/Fixes does not exist | LCM_Inventory | retire ? | present |  |
| 699 | AuthorizeMasterUser | LCM_Inventory | `LCM_Inventory\tools\AuthorizeMasterUser.ps1` | a standalone repository AuthorizeMasterUser exists; this 1.4 KB script may be a stale launcher | ? | retire ? | present |  |
| 676 | do | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDo.ps1` | Invoke-LcmDo.ps1: queue item, do.cmd becomes sole client | LCM_Inventory | retire | present |  |
| 728 | InteractiveDesktop | LCM_Inventory | `LCM_Inventory\tools\Invoke-InteractiveDesktop.ps1` | Invoke-InteractiveDesktop.ps1 retired by RULE-ELEV-006 | LCM_Inventory | none: file gone | GONE |  |
| 729 | LcmAction | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmAction.ps1` | Invoke-LcmAction: queue item, do.cmd becomes sole client | LCM_Inventory | retire | present |  |
| 745 | LoadAtoms | LCM_Inventory | `LCM_Inventory\tools\LoadAtoms.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | present |  |
| 746 | LoadFixes | LCM_Inventory | `LCM_Inventory\tools\LoadFixes.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | present |  |
| 747 | LoadMethods | LCM_Inventory | `LCM_Inventory\tools\LoadMethods.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | present |  |
| 748 | LoadRules | LCM_Inventory | `LCM_Inventory\tools\LoadRules.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | present |  |
| 751 | PrivilegedTool | LCM_Inventory | `LCM_Inventory\tools\Invoke-PrivilegedTool.ps1` | Invoke-PrivilegedTool.ps1 retired by RULE-ELEV-006 | LCM_Inventory | none: file gone | GONE |  |
| 804 | ValidateCopilotProfile | LCM_Inventory | `LCM_Inventory\tools\Validate-CopilotProfile.ps1` | validates the legacy .copilot profile | LCM_Inventory | retire ? | present |  |
| 822 | CopilotReasoningAnalysis | LCM_Tools | `General_Tools\tools\Invoke-CopilotReasoningAnalysis.ps1` | link; Copilot reasoning analysis (Copilot profile legacy) | LCM_Inventory | retire ? | present |  |
| 825 | CreateLCMCRP | LCM_Tools | `LCM_Inventory\tools\Create-LCM-CRP.ps1` | identical: LCM_Tools\tools\Create-LCM-CRP.ps1; identical copies in LCM_Inventory and LCM_Tools; CRP creation is New-LCM_Proposal now | LCM_Inventory | none: file gone | GONE |  |
| 834 | ExportCopilotReasoningTranscript | LCM_Tools | `General_Tools\tools\Export-CopilotReasoningTranscript.ps1` | link; Copilot transcript export (Copilot profile legacy) | LCM_Inventory | retire ? | present |  |
| 835 | ExportCopilotSessionHandoff | LCM_Tools | `General_Tools\tools\Export-CopilotSessionHandoff.ps1` | link; Copilot session handoff (replaced by .agents/ACTIVE_SESSION.md) | LCM_Inventory | retire ? | present |  |
| 847 | LcmRepositoryNamingMigrationStaged | LCM_Tools | `General_Tools\tools\Invoke-LcmRepositoryNamingMigrationStaged.ps1` | link; one-off repository naming migration | LCM_Inventory | retire | present |  |
| 849 | LCMStructureFixPostcleanup | LCM_Tools | `General_Tools\tools\LCM_StructureFix-Post-cleanup.ps1` | link; one-off structure fix after cleanup | LCM_Inventory | retire | present |  |
| 852 | MigrateWorkspaceCO | LCM_Tools | `LCM_Inventory\tools\Migrate-Workspace_CO .ps1` | identical: LCM_Tools\tools\Migrate-Workspace_CO .ps1; one-off workspace migration; name has a trailing blank | General_Tools | none: file gone | GONE |  |
| 862 | RenameTestFolders | LCM_Tools | `General_Tools\tools\RenameTestFolders.ps1` | link; one-off test-folder rename | General_Tools | retire ? | present |  |

## C. Moves across the LCM / General_Tools / subsystem boundary (12)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | State 2026-12-27 00:00:00 | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| 709 | DisableWakeDevices | LCM_Inventory | `LCM_Inventory\tools\Disable-WakeDevices.ps1` | wake devices; usable without LCM | General_Tools | move | present |  |
| 671 | GetSystemPortInventory | LCM_Inventory | `LCM_Inventory\tools\Get-SystemPortInventory.ps1` | port inventory; usable without LCM | General_Tools | move | present |  |
| 759 | RepairVolumeAcl | LCM_Inventory | `LCM_Inventory\tools\Repair-VolumeAcl.ps1` | volume ACL repair; usable without LCM | General_Tools | move | present |  |
| 681 | RestoreSystemSettings | LCM_Inventory | `LCM_Inventory\tools\Restore-SystemSettings.ps1` | restores desktop/system settings; General_Tools or SystemConfiguration? | General_Tools | move ? | present |  |
| 687 | SearchEverything | LCM_Inventory | `LCM_Inventory\tools\Search-Everything.ps1` | file search; usable without LCM | General_Tools | move | present |  |
| 679 | ShowHaInventory | LCM_Inventory | `LCM_Inventory\tools\Show-HaInventory.ps1` | HaSSD06 viewer launcher held by LCM_Inventory (home rule) | HaSSD06 | move | present |  |
| 823 | CreateContextSnapshot | LCM_Tools | `General_Tools\tools\Create-ContextSnapshot.ps1` | link; context snapshot for AI sessions; LCM or obsolete? | LCM_Inventory | move ? | present |  |
| 833 | ExportAntigravityReasoningTranscript | LCM_Tools | `LCM_Inventory\tools\Export-AntigravityReasoningTranscript.ps1` | identical: LCM_Tools\tools\Export-AntigravityReasoningTranscript.ps1; failure analysis input; identical copy in LCM_Inventory -> delete the LCM_Tools copy | LCM_Inventory | none: file gone | GONE |  |
| 846 | LcmJunctionFixer | LCM_Tools | `General_Tools\tools\LcmJunctionFixer.ps1` | link; LCM junction repair | LCM_Inventory | move | present |  |
| 848 | LCMReviewIntake | LCM_Tools | `General_Tools\tools\Invoke-LCMReviewIntake.ps1` | link; review intake; LCM function, or superseded by BCR dispatcher? | LCM_Inventory | move ? | present |  |
| 860 | ReasoningAnalysisAuto | LCM_Tools | `LCM_Inventory\tools\Invoke-ReasoningAnalysisAuto.ps1` | identical: LCM_Tools\tools\Invoke-ReasoningAnalysisAuto.ps1; reasoning analysis; identical copy in LCM_Inventory -> delete the LCM_Tools copy | LCM_Inventory | none: file gone | GONE |  |
| 871 | SyncLCMResearchSnapshot | LCM_Tools | `General_Tools\tools\Sync-LCMResearchSnapshot.ps1` | link; used by GoodNight / Update-Gemini (research snapshot) | LCM_Inventory | move | present |  |

## D. Check first (10)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | State 2026-12-27 00:00:00 | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| 732 | LcmGiantReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmGiantReview.ps1` | 596 bytes; Giant Review wrapper still needed? | LCM_Inventory | check | present |  |
| 816 | AllowSecureWinaeroTweaker | LCM_Tools | `General_Tools\tools\AllowSecureWinaeroTweaker.ps1` | link; 140 bytes: one-liner | General_Tools | check | present |  |
| 830 | DiskState | LCM_Tools | `General_Tools\tools\DiskState.ps1` | link; 148 bytes: one-liner | General_Tools | check | present |  |
| 855 | PostCompute | LCM_Tools | `General_Tools\tools\PostCompute.ps1` | link; 264 bytes: fragment or hook? | General_Tools | check | present |  |
| 856 | PostWrite | LCM_Tools | `General_Tools\tools\PostWrite.ps1` | link; 622 bytes: fragment or hook? | General_Tools | check | present |  |
| 857 | PreCompute | LCM_Tools | `General_Tools\tools\PreCompute.ps1` | link; 170 bytes: fragment or hook? | General_Tools | check | present |  |
| 866 | SetPSEnvMachine | LCM_Tools | `General_Tools\tools\Set_PS_Env_Machine.ps1` | link; 114 bytes: one-liner | General_Tools | check | present |  |
| 867 | SetUserEnv | LCM_Tools | `General_Tools\tools\SetUser_Env.ps1` | link; 111 bytes: one-liner | General_Tools | check | present |  |
| 868 | ShortPromptPS | LCM_Tools | `General_Tools\tools\ShortPromptPS.ps1` | link; 116 bytes: one-liner | General_Tools | check | present |  |
| 869 | ShowPathPS | LCM_Tools | `General_Tools\tools\ShowPathPS.ps1` | link; 71 bytes: one-liner | General_Tools | check | present |  |

## E. Keep (no change except mechanical catalog fixes) (159)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | State 2026-12-27 00:00:00 | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|:---|
| 669 | SuperController | LCM | `LCM_Inventory\tools\Show-SuperController.ps1` | catalog subsystem "LCM" -> LCM_Inventory (mechanical) | LCM_Inventory | keep | present |  |
| 693 | AbsorbLcmContextRemark | LCM_Inventory | `LCM_Inventory\tools\Absorb-LcmContextRemark.ps1` |  | LCM_Inventory | keep | present |  |
| 694 | AdvanceGovernance | LCM_Inventory | `LCM_Inventory\tools\Advance-Governance.ps1` |  | LCM_Inventory | keep | present |  |
| 670 | AnalyzeFailures | LCM_Inventory | `LCM_Inventory\tools\Invoke-FailureModeAnalysis.ps1` |  | LCM_Inventory | keep | present |  |
| 696 | ArchiveClean | LCM_Inventory | `LCM_Inventory\tools\Archive-Clean.ps1` |  | LCM_Inventory | keep | present |  |
| 697 | ArchiveConversations | LCM_Inventory | `LCM_Inventory\tools\Archive-Conversations.ps1` |  | LCM_Inventory | keep | present |  |
| 698 | ArchiveLcmDaemonLogs | LCM_Inventory | `LCM_Inventory\tools\Archive-LcmDaemonLogs.ps1` |  | LCM_Inventory | keep | present |  |
| 685 | BCR | LCM_Inventory | `LCM_Inventory\tools\Invoke-MacriumBcrReview.ps1` |  | LCM_Inventory | keep | present |  |
| 700 | BcrDispatcher | LCM_Inventory | `LCM_Inventory\tools\Invoke-BcrDispatcher.ps1` |  | LCM_Inventory | keep | present |  |
| 701 | buildofflinedocs | LCM_Inventory | `LCM_Inventory\tools\build_offline_docs.py` |  | LCM_Inventory | keep | present |  |
| 702 | CallerIntentReconciliation | LCM_Inventory | `LCM_Inventory\tools\Invoke-CallerIntentReconciliation.ps1` |  | LCM_Inventory | keep | present |  |
| 703 | ClearBCReviewTemp | LCM_Inventory | `LCM_Inventory\tools\Clear-BCReviewTemp.ps1` |  | LCM_Inventory | keep | present |  |
| 704 | CompactBCompareReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-CompactBCompareReview.ps1` |  | LCM_Inventory | keep | present |  |
| 705 | CompleteReviewCohort | LCM_Inventory | `LCM_Inventory\tools\Complete-ReviewCohort.ps1` |  | LCM_Inventory | keep | present |  |
| 706 | CompleteToolDocumentation | LCM_Inventory | `LCM_Inventory\tools\Complete-ToolDocumentation.ps1` |  | LCM_Inventory | keep | present |  |
| 707 | CreateLCMBaseline | LCM_Inventory | `LCM_Inventory\tools\Create-LCM_Baseline.ps1` |  | LCM_Inventory | keep | present |  |
| 708 | CreateTool | LCM_Inventory | `LCM_Inventory\tools\Create-LcmTool.ps1` |  | LCM_Inventory | keep | present |  |
| 683 | DismountMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Dismount-MacriumCurrentBaseline.ps1` |  | LCM_Inventory | keep | present |  |
| 711 | ExportLcmKnowledgeBase | LCM_Inventory | `LCM_Inventory\tools\Export-LcmKnowledgeBase.ps1` |  | LCM_Inventory | keep | present |  |
| 712 | ExportLCMRules | LCM_Inventory | `LCM_Inventory\tools\Export-LCMRules.ps1` |  | LCM_Inventory | keep | present |  |
| 713 | FindChangeRequest | LCM_Inventory | `LCM_Inventory\tools\Find-ChangeRequest.ps1` |  | LCM_Inventory | keep | present |  |
| 714 | FixDocumentation | LCM_Inventory | `LCM_Inventory\tools\Fix-Documentation.ps1` |  | LCM_Inventory | keep | present |  |
| 715 | FormatLcmMarkdownDiagrams | LCM_Inventory | `LCM_Inventory\tools\Format-LcmMarkdownDiagrams.ps1` |  | LCM_Inventory | keep | present |  |
| 716 | GenerateLog | LCM_Inventory | `LCM_Inventory\tools\Generate-Log.ps1` |  | LCM_Inventory | keep | present |  |
| 717 | GetGeminiInboxStatus | LCM_Inventory | `LCM_Inventory\tools\Get-GeminiInboxStatus.ps1` |  | LCM_Inventory | keep | present |  |
| 718 | GetLCMRepositories | LCM_Inventory | `LCM_Inventory\tools\Get-LCM_Repositories.ps1` |  | LCM_Inventory | keep | present |  |
| 719 | GetLcmTablePrintAtom | LCM_Inventory | `LCM_Inventory\tools\Get-LcmTablePrintAtom.ps1` |  | LCM_Inventory | keep | present |  |
| 720 | GetOpenProposals | LCM_Inventory | `LCM_Inventory\tools\Get-OpenProposals.ps1` |  | LCM_Inventory | keep | present |  |
| 721 | GetRealRepoActionPlan | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoActionPlan.ps1` |  | LCM_Inventory | keep | present |  |
| 722 | GetRealRepoTargetProfile | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoTargetProfile.ps1` |  | LCM_Inventory | keep | present |  |
| 723 | GetRealRepoTestPlan | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoTestPlan.ps1` |  | LCM_Inventory | keep | present |  |
| 724 | GetReposUnderReview | LCM_Inventory | `LCM_Inventory\tools\Get-ReposUnderReview.ps1` |  | LCM_Inventory | keep | present |  |
| 725 | InitializeAdminMode | LCM_Inventory | `LCM_Inventory\tools\Initialize-AdminMode.ps1` |  | LCM_Inventory | keep | present |  |
| 726 | InitializeGitWorld | LCM_Inventory | `LCM_Inventory\tools\Initialize-GitWorld.ps1` |  | LCM_Inventory | keep | present |  |
| 727 | InitializeRealRepoMethodInstance | LCM_Inventory | `LCM_Inventory\tools\Initialize-RealRepoMethodInstance.ps1` |  | LCM_Inventory | keep | present |  |
| 730 | LCMAudit | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Audit.ps1` |  | LCM_Inventory | keep | present |  |
| 688 | LcmDaemon | LCM_Inventory | `LCM_Inventory\tools\LcmDesktopDaemon.ps1` |  | LCM_Inventory | none: file gone | GONE |  |
| 731 | LcmDecisionGate | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDecisionGate.ps1` |  | LCM_Inventory | keep | present |  |
| 733 | LCMGoodMorning | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_GoodMorning.ps1` |  | LCM_Inventory | keep | present |  |
| 734 | LCMGoodNight | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_GoodNight.ps1` |  | LCM_Inventory | keep | present |  |
| 735 | LCMMaintenance | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Maintenance.ps1` |  | LCM_Inventory | keep | present |  |
| 736 | LcmPathMigration | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmPathMigration.ps1` |  | LCM_Inventory | keep | present |  |
| 737 | LcmProtocol | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmProtocol.ps1` |  | LCM_Inventory | keep | present |  |
| 738 | LCMPush | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Push.ps1` |  | LCM_Inventory | keep | present |  |
| 739 | LcmPushRequalification | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmPushRequalification.ps1` |  | LCM_Inventory | keep | present |  |
| 740 | LcmStageTwoFallback | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmStageTwoFallback.ps1` |  | LCM_Inventory | keep | present |  |
| 741 | LcmSystemOneClient | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmSystemOneClient.ps1` |  | LCM_Inventory | keep | present |  |
| 742 | LearnedAdviceReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-LearnedAdviceReview.ps1` |  | LCM_Inventory | keep | present |  |
| 743 | Level1AnalysisRefinement | LCM_Inventory | `LCM_Inventory\tools\Invoke-Level1AnalysisRefinement.ps1` |  | LCM_Inventory | keep | present |  |
| 744 | LinkLcmLearnedAdvice | LCM_Inventory | `LCM_Inventory\tools\Link-LcmLearnedAdvice.ps1` |  | LCM_Inventory | keep | present |  |
| 692 | MacriumDailyBcrBaseline | LCM_Inventory | `LCM_Inventory\tools\Invoke-MacriumDailyBcrBaseline.ps1` |  | LCM_Inventory | keep | present |  |
| 749 | MakeAdmin | LCM_Inventory | `LCM_Inventory\tools\Make-Admin.ps1` |  | LCM_Inventory | keep | present |  |
| 684 | MountMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Mount-MacriumLatestBaseline.ps1` |  | LCM_Inventory | keep | present |  |
| 750 | NewRepositoryDocumentation | LCM_Inventory | `LCM_Inventory\tools\New-RepositoryDocumentation.ps1` |  | LCM_Inventory | keep | present |  |
| 752 | ProcessLcmInbox | LCM_Inventory | `LCM_Inventory\tools\Process-LcmInbox.ps1` |  | LCM_Inventory | keep | present |  |
| 753 | ProposalAction | LCM_Inventory | `LCM_Inventory\tools\Invoke-ProposalAction.ps1` |  | LCM_Inventory | keep | present |  |
| 754 | PublishLCMProposalBundles | LCM_Inventory | `LCM_Inventory\tools\Publish-LCM_ProposalBundles.ps1` |  | LCM_Inventory | keep | present |  |
| 755 | RealRepoDryRun | LCM_Inventory | `LCM_Inventory\tools\Invoke-RealRepoDryRun.ps1` |  | LCM_Inventory | keep | present |  |
| 756 | ReasoningAnalysis | LCM_Inventory | `LCM_Inventory\tools\Invoke-ReasoningAnalysis.ps1` |  | LCM_Inventory | keep | present |  |
| 689 | RegisterDaemon | LCM_Inventory | `LCM_Inventory\tools\Register-LcmDesktopDaemon.ps1` |  | LCM_Inventory | keep | present |  |
| 757 | RemoveLcmShortName | LCM_Inventory | `LCM_Inventory\tools\Remove-LcmShortName.ps1` |  | LCM_Inventory | keep | present |  |
| 691 | RenderLcmDisplay | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDisplayRender.ps1` |  | LCM_Inventory | keep | present |  |
| 758 | RepairLCMRules | LCM_Inventory | `LCM_Inventory\tools\Repair-LCMRules.ps1` |  | LCM_Inventory | keep | present |  |
| 761 | SaveAllSessionMemory | LCM_Inventory | `LCM_Inventory\tools\Save-AllSessionMemory.ps1` |  | LCM_Inventory | keep | present |  |
| 762 | SaveLCMRules | LCM_Inventory | `LCM_Inventory\tools\Save-LCMRules.ps1` |  | LCM_Inventory | keep | present |  |
| 763 | SetGitRoot | LCM_Inventory | `LCM_Inventory\tools\Set-GitRoot.ps1` |  | LCM_Inventory | keep | present |  |
| 764 | SetLcmActionProgress | LCM_Inventory | `LCM_Inventory\tools\Set-LcmActionProgress.ps1` |  | LCM_Inventory | keep | present |  |
| 765 | SetLcmMachineRegistry | LCM_Inventory | `LCM_Inventory\tools\Set-LcmMachineRegistry.ps1` |  | LCM_Inventory | keep | present |  |
| 766 | SetLcmReliefMode | LCM_Inventory | `LCM_Inventory\tools\Set-LcmReliefMode.ps1` |  | LCM_Inventory | keep | present |  |
| 767 | SetRealRepoTestPlan | LCM_Inventory | `LCM_Inventory\tools\Set-RealRepoTestPlan.ps1` |  | LCM_Inventory | keep | present |  |
| 686 | ShowActions | LCM_Inventory | `LCM_Inventory\tools\Show-Actions.ps1` |  | LCM_Inventory | keep | present |  |
| 677 | ShowCM | LCM_Inventory | `LCM_Inventory\tools\Show-LcmControl.ps1` |  | LCM_Inventory | keep | present |  |
| 678 | ShowCmdAnalysis | LCM_Inventory | `LCM_Inventory\tools\Show-CmdFolderAnalysis.ps1` |  | LCM_Inventory | keep | present |  |
| 672 | ShowDaemon | LCM_Inventory | `LCM_Inventory\tools\Show-LcmDaemon.ps1` |  | LCM_Inventory | keep | present |  |
| 673 | ShowFailureAnalysis | LCM_Inventory | `LCM_Inventory\tools\Show-FailureAnalysis.ps1` |  | LCM_Inventory | keep | present |  |
| 768 | ShowFailureDiagnostic | LCM_Inventory | `LCM_Inventory\tools\Show-LcmFailureDiagnostic.ps1` |  | LCM_Inventory | keep | present |  |
| 674 | ShowLastLog | LCM_Inventory | `LCM_Inventory\tools\Show-LastLog.ps1` |  | LCM_Inventory | keep | present |  |
| 769 | ShowLcmActiveLauncher | LCM_Inventory | `LCM_Inventory\tools\Show-LcmActiveLauncher.ps1` |  | LCM_Inventory | keep | present |  |
| 770 | ShowLcmAnalysisViewer | LCM_Inventory | `LCM_Inventory\tools\Show-LcmAnalysisViewer.ps1` |  | LCM_Inventory | keep | present |  |
| 771 | ShowLCMInventoryApp | LCM_Inventory | `LCM_Inventory\tools\Show-LCM_InventoryApp.ps1` |  | LCM_Inventory | keep | present |  |
| 772 | ShowLCMReadiness | LCM_Inventory | `LCM_Inventory\tools\Show-LCM_Readiness.ps1` |  | LCM_Inventory | keep | present |  |
| 773 | ShowRepos | LCM_Inventory | `LCM_Inventory\tools\Show-Repos.ps1` |  | LCM_Inventory | keep | present |  |
| 774 | ShowRules | LCM_Inventory | `LCM_Inventory\tools\Show-Rules.ps1` |  | LCM_Inventory | keep | present |  |
| 775 | ShowStrategies | LCM_Inventory | `LCM_Inventory\tools\Show-Strategies.ps1` |  | LCM_Inventory | keep | present |  |
| 690 | ShowToolIndex | LCM_Inventory | `LCM_Inventory\tools\Show-ToolIndex.ps1` |  | LCM_Inventory | keep | present |  |
| 776 | ShowToolIntents | LCM_Inventory | `LCM_Inventory\tools\Show-ToolIntents.ps1` |  | LCM_Inventory | keep | present |  |
| 777 | SplitTextFile | LCM_Inventory | `General_Tools\tools\Split-TextFile.ps1` | link; catalog says LCM_Inventory, file lives in LCM_Tools | General_Tools | keep | present |  |
| 778 | StartMacriumDailyBackup | LCM_Inventory | `LCM_Inventory\tools\Start-MacriumDailyBackup.ps1` |  | LCM_Inventory | keep | present |  |
| 779 | StartRemoteBridge | LCM_Inventory | `LCM_Inventory\tools\Start-RemoteBridge.ps1` |  | LCM_Inventory | keep | present |  |
| 780 | SubmitReviewResult | LCM_Inventory | `LCM_Inventory\tools\Submit-ReviewResult.ps1` |  | LCM_Inventory | keep | present |  |
| 781 | SyncGeminiInbox | LCM_Inventory | `LCM_Inventory\tools\Sync-GeminiInbox.ps1` |  | LCM_Inventory | keep | present |  |
| 782 | SyncLcmAppCatalog | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmAppCatalog.ps1` |  | LCM_Inventory | keep | present |  |
| 783 | SyncLcmCatalogMacros | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmCatalogMacros.ps1` |  | LCM_Inventory | keep | present |  |
| 784 | SyncLcmModuleVersions | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmModuleVersions.ps1` |  | LCM_Inventory | keep | present |  |
| 785 | SyncLcmProposalsDb | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmProposalsDb.ps1` |  | LCM_Inventory | keep | present |  |
| 786 | SyncLcmToolCatalogDb | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmToolCatalogDb.ps1` |  | LCM_Inventory | keep | present |  |
| 787 | syncproposalsdb | LCM_Inventory | `LCM_Inventory\tools\sync_proposals_db.py` |  | LCM_Inventory | keep | present |  |
| 788 | synctoolcatalogdb | LCM_Inventory | `LCM_Inventory\tools\sync_tool_catalog_db.py` |  | LCM_Inventory | keep | present |  |
| 789 | SyncToolSymlinks | LCM_Inventory | `LCM_Inventory\tools\Sync-ToolSymlinks.ps1` |  | LCM_Inventory | keep | present |  |
| 790 | TestDocumentationCompleteness | LCM_Inventory | `LCM_Inventory\tools\Test-DocumentationCompleteness.ps1` |  | LCM_Inventory | keep | present |  |
| 791 | TestExternalTools | LCM_Inventory | `LCM_Inventory\tools\Test-ExternalTools.ps1` |  | LCM_Inventory | keep | present |  |
| 792 | TestGeneralReadiness | LCM_Inventory | `LCM_Inventory\tools\Test-GeneralReadiness.ps1` |  | LCM_Inventory | keep | present |  |
| 793 | TestGuardrail | LCM_Inventory | `LCM_Inventory\tools\Test-Guardrail.ps1` |  | LCM_Inventory | keep | present |  |
| 682 | TestLCM_Readiness | LCM_Inventory | `LCM_Inventory\tools\Test-LCM_Readiness.ps1` |  | LCM_Inventory | keep | present |  |
| 794 | TestLcmDeterministicGate | LCM_Inventory | `LCM_Inventory\tools\Test-LcmDeterministicGate.ps1` |  | LCM_Inventory | keep | present |  |
| 795 | TestLCMDrift | LCM_Inventory | `LCM_Inventory\tools\Test-LCM_Drift.ps1` |  | LCM_Inventory | keep | present |  |
| 796 | TestLCMIncrementalGovernance | LCM_Inventory | `LCM_Inventory\tools\Test-LCMIncrementalGovernance.ps1` |  | LCM_Inventory | keep | present |  |
| 797 | TestLCMRuleHealth | LCM_Inventory | `LCM_Inventory\tools\Test-LCMRuleHealth.ps1` |  | LCM_Inventory | keep | present |  |
| 798 | TestLcmStrategyConsistency | LCM_Inventory | `LCM_Inventory\tools\Test-LcmStrategyConsistency.ps1` |  | LCM_Inventory | keep | present |  |
| 675 | TestMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Test-MacriumCurrentBaseline.ps1` |  | LCM_Inventory | keep | present |  |
| 799 | TestRealRepoProposalCleanup | LCM_Inventory | `LCM_Inventory\tools\Test-RealRepoProposalCleanup.ps1` |  | LCM_Inventory | keep | present |  |
| 800 | TestReviewCommitGate | LCM_Inventory | `LCM_Inventory\tools\Test-ReviewCommitGate.ps1` |  | LCM_Inventory | keep | present |  |
| 680 | ToolsExplorer | LCM_Inventory | `LCM_Inventory\tools\Show-ToolsExplorer.ps1` |  | LCM_Inventory | keep | present |  |
| 801 | UpdateGemini | LCM_Inventory | `LCM_Inventory\tools\Update-Gemini.ps1` |  | LCM_Inventory | keep | present |  |
| 802 | UpdateProposal | LCM_Inventory | `LCM_Inventory\tools\Update-Proposal.ps1` |  | LCM_Inventory | keep | present |  |
| 803 | UpdateToolCatalog | LCM_Inventory | `LCM_Inventory\tools\Update-ToolCatalog.ps1` |  | LCM_Inventory | keep | present |  |
| 805 | ValidateRules | LCM_Inventory | `LCM_Inventory\tools\ValidateRules.ps1` |  | LCM_Inventory | keep | present |  |
| 807 | InvokeSupervisionRunner | LCM_Supervision | `LCM_Supervision\tools\Invoke-SupervisionRunner.ps1` | link | LCM_Supervision | keep | present |  |
| 806 | ManageSupervisionTask | LCM_Supervision | `LCM_Supervision\tools\Manage-SupervisionTask.ps1` | link | LCM_Supervision | keep | present |  |
| 808 | ShowSupervision | LCM_Supervision | `LCM_Supervision\tools\Show-Supervision.ps1` | link | LCM_Supervision | keep | present |  |
| 814 | Add2Path | LCM_Tools | `General_Tools\tools\Add2Path.ps1` | link | General_Tools | keep | present |  |
| 815 | AdminShell | LCM_Tools | `General_Tools\tools\AdminShell.ps1` | link | General_Tools | keep | present |  |
| 817 | BackgroundApply | LCM_Tools | `General_Tools\tools\BackgroundApply.ps1` | link | General_Tools | keep | present |  |
| 819 | BootIdentity | LCM_Tools | `General_Tools\tools\BootIdentity.ps1` | link | General_Tools | none: file gone | GONE |  |
| 820 | Cleanup | LCM_Tools | `General_Tools\tools\Cleanup.ps1` | link | General_Tools | keep | present |  |
| 821 | CleanWindowsUpdates | LCM_Tools | `General_Tools\tools\CleanWindowsUpdates.ps1` | link | General_Tools | keep | present |  |
| 824 | CreateDesktopBGInfo | LCM_Tools | `General_Tools\tools\Create_DesktopBGInfo.ps1` | link | General_Tools | keep | present |  |
| 828 | Disable | LCM_Tools | `General_Tools\tools\Disable.ps1` | link | General_Tools | keep | present |  |
| 829 | DiskAssignmentStatus | LCM_Tools | `General_Tools\tools\DiskAssignmentStatus.ps1` | link | General_Tools | keep | present |  |
| 831 | EFIChecker | LCM_Tools | `General_Tools\tools\EFIChecker.ps1` | link | General_Tools | keep | present |  |
| 832 | Enable | LCM_Tools | `General_Tools\tools\Enable.ps1` | link | General_Tools | keep | present |  |
| 836 | ExportOneNoteSectionToMarkdown | LCM_Tools | `General_Tools\tools\Export-OneNoteSectionToMarkdown.ps1` | link | General_Tools | keep | present |  |
| 809 | FolderTimeUpdate | LCM_Tools | `LCM_Inventory\tools\FolderTimeUpdate.ps1` | identical: LCM_Tools\tools\FolderTimeUpdate.ps1; operator folder-timestamp tool; delete the identical LCM_Inventory copy | General_Tools | none: file gone | GONE |  |
| 838 | GetPartialFileContent | LCM_Tools | `General_Tools\tools\GetPartialFileContent.ps1` | link | General_Tools | keep | present |  |
| 839 | GetRecoveryVolume | LCM_Tools | `General_Tools\tools\Get-RecoveryVolume.ps1` | link | General_Tools | keep | present |  |
| 840 | GetSamurizeInfo | LCM_Tools | `General_Tools\tools\Get_SamurizeInfo.ps1` | link | General_Tools | keep | present |  |
| 841 | GetTailFileContent | LCM_Tools | `General_Tools\tools\GetTailFileContent.ps1` | link | General_Tools | keep | present |  |
| 842 | GitRestoreHubToLocalAll | LCM_Tools | `General_Tools\tools\Git_Restore_HubToLocal_All.ps1` | link | General_Tools | keep | present |  |
| 843 | InstallAutoDTBGInfo | LCM_Tools | `General_Tools\tools\InstallAutoDT_BG_Info.ps1` | link | General_Tools | keep | present |  |
| 844 | InstallGoEnvironment | LCM_Tools | `General_Tools\tools\Install-GoEnvironment.ps1` | link | General_Tools | keep | present |  |
| 851 | ListDeviceNameandPath | LCM_Tools | `General_Tools\tools\List-Device-Name-and-Path.ps1` | link | General_Tools | keep | present |  |
| 853 | OneNoteCOMDiagnosticHierarchyProbe | LCM_Tools | `General_Tools\tools\OneNoteCOM_DiagnosticHierarchyProbe.ps1` | link | General_Tools | keep | present |  |
| 854 | OneNoteHierarchyDiscovery | LCM_Tools | `General_Tools\tools\OneNoteHierarchyDiscovery.ps1` | link | General_Tools | keep | present |  |
| 858 | ProfileModify | LCM_Tools | `General_Tools\tools\ProfileModify.ps1` | link | General_Tools | keep | present |  |
| 859 | ProfileRecoveryToolkit | LCM_Tools | `General_Tools\tools\ProfileRecoveryToolkit.ps1` | link | General_Tools | keep | present |  |
| 861 | RelocateJunctions | LCM_Tools | `General_Tools\tools\RelocateJunctions.ps1` | link | General_Tools | keep | present |  |
| 863 | ReplaceByJunction | LCM_Tools | `LCM_Inventory\tools\ReplaceByJunction.ps1` | identical: LCM_Tools\tools\ReplaceByJunction.ps1; delete the identical LCM_Inventory copy (26.8 KB) | General_Tools | none: file gone | GONE |  |
| 865 | SafelyRepairUserProfile | LCM_Tools | `General_Tools\tools\SafelyRepairUserProfile.ps1` | link | General_Tools | keep | present |  |
| 870 | SplitOneNoteExportDocxForGemini | LCM_Tools | `General_Tools\tools\Split-OneNoteExportDocxForGemini.ps1` | link | General_Tools | keep | present |  |
| 872 | SystemConfigurationasusdebloater | LCM_Tools | `SystemConfiguration\Source\asus-debloater.ps1` | namesake: LCM_Inventory\tools\asus-debloater.ps1, LCM_Tools\tools\asus-debloater.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | present |  |
| 874 | SystemConfigurationGoAdm | LCM_Tools | `SystemConfiguration\Source\GoAdm.ps1` | namesake: LCM_Tools\tools\GoAdm.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | present |  |
| 876 | SystemConfigurationsearch certificate stores for private key container Guids | LCM_Tools | `SystemConfiguration\Source\search certificate stores for private key container Guids.ps1` | namesake: LCM_Tools\tools\search certificate stores for private key container Guids.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | present |  |
| 878 | SystemConfigurationSetMachineWideExecutionPolicy | LCM_Tools | `SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1` | namesake: LCM_Tools\tools\Set-MachineWideExecutionPolicy.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | present |  |
| 880 | SystemConfigurationTestPowerShellHklmState | LCM_Tools | `SystemConfiguration\Source\Test-PowerShellHklmState.ps1` | namesake: LCM_Tools\tools\Test-PowerShellHklmState.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | present |  |
| 881 | TestFileReadIntegrity | LCM_Tools | `LCM_Inventory\tools\Test-FileReadIntegrity.ps1` | identical: LCM_Tools\tools\Test-FileReadIntegrity.ps1; delete the identical LCM_Inventory copy | General_Tools | none: file gone | GONE |  |
| 883 | Toggle Windows Search on off | LCM_Tools | `General_Tools\tools\Toggle Windows Search on off.ps1` | link | General_Tools | keep | present |  |
| 884 | Uninstall | LCM_Tools | `General_Tools\tools\Uninstall.ps1` | link | General_Tools | keep | present |  |
| 885 | UninstallAutoDTBGInfo | LCM_Tools | `General_Tools\tools\UninstallAutoDT_BG_Info.ps1` | link | General_Tools | keep | present |  |
| 886 | Verifyer | LCM_Tools | `General_Tools\tools\Verifyer.ps1` | link | General_Tools | keep | present |  |

## Mechanical catalog fixes (obsolete)

The 77 rows of 2026-11-16 00:00:00 are dropped: the links in `LCM_Inventory/tools` they described no longer exist and the catalog was rebuilt.
