# Tool Disposition List (draft)

Module: docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Tool_Disposition.md  
Purpose: Operator review list for the General_Tools CRP: one row per catalogued tool in scope, with physical home, evidence and a proposed disposition; the operator fills the last column.  
Path: LCM_Inventory/docs/Proposals/449_CRP-Rename-LCM-Tools-to-General-Tools-Subsystem/Tool_Disposition.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.7.4
Status: Draft (pre-filled by Claude, awaiting operator dispositions)  
Date: 2026-11-16 19:05:47

---

## How to Use

- Source: `tools.db` (read-only, 2026-11-16), physical homes resolved through symbolic links, SHA-256 comparison of every script in LCM_*, SystemConfiguration, HaSSD06 and HaSSD06_Inventory.
- Dispositions: `keep` (good to use), `move` (to the home in column "Proposed home"), `delete` (junk or duplicate copy), `retire` (obsolete, keep history), `combine A into B`, `check` (needs a look first). A `?` marks low confidence.
- Fill column **Operator** with `ok` to accept the proposal, or write your own disposition. Rows left empty are not applied.
- Mechanical catalog fixes (subsystem = physical home, link path vs. home) need no disposition; they are listed in the last section for information.

## A. Duplicates and partial copies (41)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|
| 642 | analyzelcmcomponents | HaSSD06 | `LCM_Inventory\tools\analyze_lcm_components.py` | namesake: HaSSD06\analyze_lcm_components.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 643 | BuildHaInventoryViewer | HaSSD06 | `LCM_Inventory\tools\Build-HaInventoryViewer.ps1` | namesake: HaSSD06_Inventory\tools\Build-HaInventoryViewer.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 645 | checkspecific | HaSSD06 | `LCM_Inventory\tools\check_specific.py` | namesake: HaSSD06\check_specific.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 647 | deepdevicescan | HaSSD06 | `LCM_Inventory\tools\deep_device_scan.py` | namesake: HaSSD06\deep_device_scan.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 649 | extracthacentralregistry | HaSSD06 | `LCM_Inventory\tools\extract_ha_central_registry.py` | namesake: HaSSD06_Inventory\tools\extract_ha_central_registry.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 650 | extracthaupdatecrps | HaSSD06 | `LCM_Inventory\tools\extract_ha_update_crps.py` | namesake: HaSSD06\extract_ha_update_crps.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 653 | habackup | HaSSD06 | `LCM_Inventory\tools\invoke_ha_backup.py` | namesake: HaSSD06\tools\invoke_ha_backup.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 654 | hacoreupdate | HaSSD06 | `LCM_Inventory\tools\invoke_ha_core_update.py` | namesake: HaSSD06\tools\invoke_ha_core_update.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 656 | HaListUpdates | HaSSD06 | `LCM_Inventory\tools\list_all_updates.py` | namesake: HaSSD06\list_all_updates.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 657 | HaLogs | HaSSD06 | `LCM_Inventory\tools\inspect_ha_logs.py` | namesake: HaSSD06\inspect_ha_logs.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 658 | HaRenameCascade | HaSSD06 | `LCM_Inventory\tools\Invoke-HaRenameCascade.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaRenameCascade.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 659 | HaService | HaSSD06 | `LCM_Inventory\tools\Invoke-HaService.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaService.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 640 | HaUpdateGate | HaSSD06 | `LCM_Inventory\tools\Invoke-HaUpdateGate.ps1` | namesake: HaSSD06_Inventory\tools\Invoke-HaUpdateGate.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 660 | LCMSupervisionTestRepoReadiness | HaSSD06 | `LCM_Supervision\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Supervision readiness gate catalogued as HaSSD06; 6 diverged Test-RepoReadiness.ps1 copies | LCM_Supervision | combine ? | |
| 661 | LCMToolsTestRepoReadiness | HaSSD06 | `LCM_Tools\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Tools readiness gate catalogued as HaSSD06; 6 diverged copies | General_Tools | combine ? | |
| 663 | RegisterBleSupervisionTask | HaSSD06 | `LCM_Inventory\tools\Register-BleSupervisionTask.ps1` | namesake: HaSSD06\tools\Register-BleSupervisionTask.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 664 | scancommunityissues | HaSSD06 | `LCM_Inventory\tools\scan_community_issues.py` | namesake: HaSSD06\scan_community_issues.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 665 | searchsyssensors | HaSSD06 | `LCM_Inventory\tools\search_sys_sensors.py` | namesake: HaSSD06\search_sys_sensors.py; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 639 | ShowHaAuthDialog | HaSSD06 | `LCM_Inventory\tools\Show-HaAuthDialog.ps1` | namesake: HaSSD06\tools\subsystem\Show-HaAuthDialog.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 666 | ShowHaInventoryApp | HaSSD06 | `LCM_Inventory\tools\Show-HaInventoryApp.ps1` | namesake: HaSSD06_Inventory\tools\Show-HaInventoryApp.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 667 | TestHaRepoReady | HaSSD06 | `HaSSD06_Inventory\tools\Test-RepoReadiness.ps1` | namesake: LCM_Inventory\tools\Test-RepoReadiness.ps1, LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1; HaSSD06_Inventory readiness gate; 6 diverged copies | HaSSD06 | combine ? | |
| 668 | TestRepoReadiness | HaSSD06 | `LCM_Inventory\tools\Test-RepoReadiness.ps1` | namesake: LCM_Shared\tools\Test-RepoReadiness.ps1, LCM_Supervision\tools\Test-RepoReadiness.ps1, LCM_Tools\tools\Test-RepoReadiness.ps1, HaSSD06\tools\Test-RepoReadiness.ps1, HaSSD06_Inventory\tools\Test-RepoReadiness.ps1; LCM_Inventory readiness gate catalogued as HaSSD06; 6 diverged copies | LCM_Inventory | combine ? | |
| 641 | UpdateHaInventory | HaSSD06 | `LCM_Inventory\tools\Update-HaInventory.ps1` | namesake: HaSSD06_Inventory\tools\Update-HaInventory.ps1; diverged copy of a HaSSD06 file held by LCM_Inventory; keep the HaSSD06 version | HaSSD06 | delete copy | |
| 710 | ElevatedTest | LCM_Inventory | `LCM_Inventory\tools\Invoke-ElevatedTest.ps1` | namesake: LCM_Shared\tools\Invoke-ElevatedTest.ps1; namesake LCM_Shared/tools/Invoke-ElevatedTest.ps1 (diverged) | LCM_Inventory | combine ? | |
| 760 | SafeCopy | LCM_Inventory | `LCM_Inventory\tools\Safe-Copy.ps1` | two SafeCopy implementations (Safe-Copy.ps1 4.3 KB, SafeCopy.ps1 2.4 KB) | General_Tools | combine 850 into 760 | |
| 810 | @RepairDiagnoseOneDriveSync | LCM_Tools | `LCM_Inventory\tools\@Repair_Diagnose-OneDriveSync.ps1` | identical: LCM_Inventory\tools\@Repair_Test-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Test-OneDriveSync.ps1; four byte-identical copies (Diagnose = Test) in LCM_Inventory and LCM_Tools; OneDriveMaintenance repository may be the real home | General_Tools | combine 811 into 810 | |
| 811 | @RepairTestOneDriveSync | LCM_Tools | `LCM_Inventory\tools\@Repair_Test-OneDriveSync.ps1` | identical: LCM_Inventory\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Diagnose-OneDriveSync.ps1, LCM_Tools\tools\@Repair_Test-OneDriveSync.ps1; byte-identical to 810 | General_Tools | delete | |
| 812 | Activate | LCM_Tools | `LCM_Tools\tools\Activate.ps1` | link; identical: LCM_Tools\tools\Activate_py.ps1; byte-identical to Activate_py.ps1; looks like a Python venv activation script, not a tool | General_Tools | delete ? | |
| 813 | Activatepy | LCM_Tools | `LCM_Tools\tools\Activate_py.ps1` | link; identical: LCM_Tools\tools\Activate.ps1; byte-identical to Activate.ps1; venv activation script | General_Tools | delete ? | |
| 818 | Bad CopyJunctionsOnly | LCM_Tools | `LCM_Tools\tools\Bad Copy-JunctionsOnly.ps1` | link; name says "Bad"; junction-only copy experiment | General_Tools | delete ? | |
| 826 | deactivate | LCM_Tools | `LCM_Tools\tools\deactivate.ps1` | link; venv deactivate script | General_Tools | delete ? | |
| 827 | DesktopSubFoldersLauncher | LCM_Tools | `LCM_Tools\tools\DesktopSubFoldersLauncher.ps1` | link; SystemConfiguration has @21-DesktopSubFoldersLauncher.cmd | SystemConfiguration | delete ? | |
| 837 | GetDevicePathfromDeviceName | LCM_Tools | `LCM_Tools\tools\Get-DevicePath-from-DeviceName.ps1` | link; SystemConfiguration has Get-DevicePathFromDeviceName.ps1 | SystemConfiguration | combine ? | |
| 845 | KillLogitechUpdateFull | LCM_Tools | `LCM_Inventory\tools\KillLogitechUpdateFull.ps1` | identical: LCM_Tools\tools\KillLogitechUpdateFull.ps1; identical copies in LCM_Inventory and LCM_Tools; SystemConfiguration has @20-KillLogitechUpdateFull.ps1 | SystemConfiguration | delete ? | |
| 850 | LCMToolsSafeCopy | LCM_Tools | `LCM_Tools\tools\SafeCopy.ps1` | link; second SafeCopy implementation | General_Tools | combine 850 into 760 | |
| 864 | RunShell | LCM_Tools | `LCM_Tools\tools\RunShell.ps1` | link; RunShell: queue item (delete script and catalog row) | General_Tools | delete | |
| 873 | SystemConfigurationasusdebloater | LCM_Tools | `LCM_Inventory\tools\asus-debloater.ps1` | identical: LCM_Tools\tools\asus-debloater.ps1; namesake: SystemConfiguration\Source\asus-debloater.ps1; copy (8.6 KB, also in LCM_Tools) of SystemConfiguration/Source/asus-debloater.ps1 (8.8 KB) | SystemConfiguration | delete | |
| 875 | SystemConfigurationGoAdm | LCM_Tools | `LCM_Tools\tools\GoAdm.ps1` | link; namesake: SystemConfiguration\Source\GoAdm.ps1; partial copy (1.6 KB) of SystemConfiguration/Source/GoAdm.ps1 (7.4 KB) | SystemConfiguration | delete | |
| 877 | SystemConfigurationsearch certificate stores for private key container Guids | LCM_Tools | `LCM_Tools\tools\search certificate stores for private key container Guids.ps1` | link; namesake: SystemConfiguration\Source\search certificate stores for private key container Guids.ps1; partial copy (0.7 KB) of the SystemConfiguration certificate-store search (2.4 KB) | SystemConfiguration | delete | |
| 879 | SystemConfigurationSetMachineWideExecutionPolicy | LCM_Tools | `LCM_Tools\tools\Set-MachineWideExecutionPolicy.ps1` | link; namesake: SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1; partial copy (1.6 KB) of SystemConfiguration/Source/Set-MachineWideExecutionPolicy.ps1 (7.1 KB) | SystemConfiguration | delete | |
| 882 | TestPowerShellHklmState | LCM_Tools | `LCM_Tools\tools\Test-PowerShellHklmState.ps1` | link; namesake: SystemConfiguration\Source\Test-PowerShellHklmState.ps1; partial copy (1.0 KB) of SystemConfiguration/Source/Test-PowerShellHklmState.ps1 (6.1 KB) | SystemConfiguration | delete | |

## B. Retire candidates (19)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|
| 695 | APPLY | LCM_Inventory | `LCM_Inventory\tools\APPLY.ps1` | APPLY fix-module runner of the legacy .copilot profile; .copilot/Fixes does not exist | LCM_Inventory | retire ? | |
| 699 | AuthorizeMasterUser | LCM_Inventory | `LCM_Inventory\tools\AuthorizeMasterUser.ps1` | a standalone repository AuthorizeMasterUser exists; this 1.4 KB script may be a stale launcher | ? | retire ? | |
| 676 | do | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDo.ps1` | Invoke-LcmDo.ps1: queue item, do.cmd becomes sole client | LCM_Inventory | retire | |
| 728 | InteractiveDesktop | LCM_Inventory | `LCM_Inventory\tools\Invoke-InteractiveDesktop.ps1` | Invoke-InteractiveDesktop.ps1 retired by RULE-ELEV-006 | LCM_Inventory | retire | |
| 729 | LcmAction | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmAction.ps1` | Invoke-LcmAction: queue item, do.cmd becomes sole client | LCM_Inventory | retire | |
| 745 | LoadAtoms | LCM_Inventory | `LCM_Inventory\tools\LoadAtoms.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | |
| 746 | LoadFixes | LCM_Inventory | `LCM_Inventory\tools\LoadFixes.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | |
| 747 | LoadMethods | LCM_Inventory | `LCM_Inventory\tools\LoadMethods.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | |
| 748 | LoadRules | LCM_Inventory | `LCM_Inventory\tools\LoadRules.ps1` | loader for the legacy APPLY pipeline | LCM_Inventory | retire ? | |
| 751 | PrivilegedTool | LCM_Inventory | `LCM_Inventory\tools\Invoke-PrivilegedTool.ps1` | Invoke-PrivilegedTool.ps1 retired by RULE-ELEV-006 | LCM_Inventory | retire | |
| 804 | ValidateCopilotProfile | LCM_Inventory | `LCM_Inventory\tools\Validate-CopilotProfile.ps1` | validates the legacy .copilot profile | LCM_Inventory | retire ? | |
| 822 | CopilotReasoningAnalysis | LCM_Tools | `LCM_Tools\tools\Invoke-CopilotReasoningAnalysis.ps1` | link; Copilot reasoning analysis (Copilot profile legacy) | LCM_Inventory | retire ? | |
| 825 | CreateLCMCRP | LCM_Tools | `LCM_Inventory\tools\Create-LCM-CRP.ps1` | identical: LCM_Tools\tools\Create-LCM-CRP.ps1; identical copies in LCM_Inventory and LCM_Tools; CRP creation is New-LCM_Proposal now | LCM_Inventory | retire ? | |
| 834 | ExportCopilotReasoningTranscript | LCM_Tools | `LCM_Tools\tools\Export-CopilotReasoningTranscript.ps1` | link; Copilot transcript export (Copilot profile legacy) | LCM_Inventory | retire ? | |
| 835 | ExportCopilotSessionHandoff | LCM_Tools | `LCM_Tools\tools\Export-CopilotSessionHandoff.ps1` | link; Copilot session handoff (replaced by .agents/ACTIVE_SESSION.md) | LCM_Inventory | retire ? | |
| 847 | LcmRepositoryNamingMigrationStaged | LCM_Tools | `LCM_Tools\tools\Invoke-LcmRepositoryNamingMigrationStaged.ps1` | link; one-off repository naming migration | LCM_Inventory | retire | |
| 849 | LCMStructureFixPostcleanup | LCM_Tools | `LCM_Tools\tools\LCM_StructureFix-Post-cleanup.ps1` | link; one-off structure fix after cleanup | LCM_Inventory | retire | |
| 852 | MigrateWorkspaceCO | LCM_Tools | `LCM_Inventory\tools\Migrate-Workspace_CO .ps1` | identical: LCM_Tools\tools\Migrate-Workspace_CO .ps1; one-off workspace migration; name has a trailing blank | General_Tools | retire | |
| 862 | RenameTestFolders | LCM_Tools | `LCM_Tools\tools\RenameTestFolders.ps1` | link; one-off test-folder rename | General_Tools | retire ? | |

## C. Moves across the LCM / General_Tools / subsystem boundary (12)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|
| 709 | DisableWakeDevices | LCM_Inventory | `LCM_Inventory\tools\Disable-WakeDevices.ps1` | wake devices; usable without LCM | General_Tools | move | |
| 671 | GetSystemPortInventory | LCM_Inventory | `LCM_Inventory\tools\Get-SystemPortInventory.ps1` | port inventory; usable without LCM | General_Tools | move | |
| 759 | RepairVolumeAcl | LCM_Inventory | `LCM_Inventory\tools\Repair-VolumeAcl.ps1` | volume ACL repair; usable without LCM | General_Tools | move | |
| 681 | RestoreSystemSettings | LCM_Inventory | `LCM_Inventory\tools\Restore-SystemSettings.ps1` | restores desktop/system settings; General_Tools or SystemConfiguration? | General_Tools | move ? | |
| 687 | SearchEverything | LCM_Inventory | `LCM_Inventory\tools\Search-Everything.ps1` | file search; usable without LCM | General_Tools | move | |
| 679 | ShowHaInventory | LCM_Inventory | `LCM_Inventory\tools\Show-HaInventory.ps1` | HaSSD06 viewer launcher held by LCM_Inventory (home rule) | HaSSD06 | move | |
| 823 | CreateContextSnapshot | LCM_Tools | `LCM_Tools\tools\Create-ContextSnapshot.ps1` | link; context snapshot for AI sessions; LCM or obsolete? | LCM_Inventory | move ? | |
| 833 | ExportAntigravityReasoningTranscript | LCM_Tools | `LCM_Inventory\tools\Export-AntigravityReasoningTranscript.ps1` | identical: LCM_Tools\tools\Export-AntigravityReasoningTranscript.ps1; failure analysis input; identical copy in LCM_Inventory -> delete the LCM_Tools copy | LCM_Inventory | move | |
| 846 | LcmJunctionFixer | LCM_Tools | `LCM_Tools\tools\LcmJunctionFixer.ps1` | link; LCM junction repair | LCM_Inventory | move | |
| 848 | LCMReviewIntake | LCM_Tools | `LCM_Tools\tools\Invoke-LCMReviewIntake.ps1` | link; review intake; LCM function, or superseded by BCR dispatcher? | LCM_Inventory | move ? | |
| 860 | ReasoningAnalysisAuto | LCM_Tools | `LCM_Inventory\tools\Invoke-ReasoningAnalysisAuto.ps1` | identical: LCM_Tools\tools\Invoke-ReasoningAnalysisAuto.ps1; reasoning analysis; identical copy in LCM_Inventory -> delete the LCM_Tools copy | LCM_Inventory | move | |
| 871 | SyncLCMResearchSnapshot | LCM_Tools | `LCM_Tools\tools\Sync-LCMResearchSnapshot.ps1` | link; used by GoodNight / Update-Gemini (research snapshot) | LCM_Inventory | move | |

## D. Check first (10)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|
| 732 | LcmGiantReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmGiantReview.ps1` | 596 bytes; Giant Review wrapper still needed? | LCM_Inventory | check | |
| 816 | AllowSecureWinaeroTweaker | LCM_Tools | `LCM_Tools\tools\AllowSecureWinaeroTweaker.ps1` | link; 140 bytes: one-liner | General_Tools | check | |
| 830 | DiskState | LCM_Tools | `LCM_Tools\tools\DiskState.ps1` | link; 148 bytes: one-liner | General_Tools | check | |
| 855 | PostCompute | LCM_Tools | `LCM_Tools\tools\PostCompute.ps1` | link; 264 bytes: fragment or hook? | General_Tools | check | |
| 856 | PostWrite | LCM_Tools | `LCM_Tools\tools\PostWrite.ps1` | link; 622 bytes: fragment or hook? | General_Tools | check | |
| 857 | PreCompute | LCM_Tools | `LCM_Tools\tools\PreCompute.ps1` | link; 170 bytes: fragment or hook? | General_Tools | check | |
| 866 | SetPSEnvMachine | LCM_Tools | `LCM_Tools\tools\Set_PS_Env_Machine.ps1` | link; 114 bytes: one-liner | General_Tools | check | |
| 867 | SetUserEnv | LCM_Tools | `LCM_Tools\tools\SetUser_Env.ps1` | link; 111 bytes: one-liner | General_Tools | check | |
| 868 | ShortPromptPS | LCM_Tools | `LCM_Tools\tools\ShortPromptPS.ps1` | link; 116 bytes: one-liner | General_Tools | check | |
| 869 | ShowPathPS | LCM_Tools | `LCM_Tools\tools\ShowPathPS.ps1` | link; 71 bytes: one-liner | General_Tools | check | |

## E. Keep (no change except mechanical catalog fixes) (159)

| ID | Tool | Catalog subsystem | Physical home | Evidence | Proposed home | Proposed | Operator |
|---:|:---|:---|:---|:---|:---|:---|:---|
| 669 | SuperController | LCM | `LCM_Inventory\tools\Show-SuperController.ps1` | catalog subsystem "LCM" -> LCM_Inventory (mechanical) | LCM_Inventory | keep | |
| 693 | AbsorbLcmContextRemark | LCM_Inventory | `LCM_Inventory\tools\Absorb-LcmContextRemark.ps1` |  | LCM_Inventory | keep | |
| 694 | AdvanceGovernance | LCM_Inventory | `LCM_Inventory\tools\Advance-Governance.ps1` |  | LCM_Inventory | keep | |
| 670 | AnalyzeFailures | LCM_Inventory | `LCM_Inventory\tools\Invoke-FailureModeAnalysis.ps1` |  | LCM_Inventory | keep | |
| 696 | ArchiveClean | LCM_Inventory | `LCM_Inventory\tools\Archive-Clean.ps1` |  | LCM_Inventory | keep | |
| 697 | ArchiveConversations | LCM_Inventory | `LCM_Inventory\tools\Archive-Conversations.ps1` |  | LCM_Inventory | keep | |
| 698 | ArchiveLcmDaemonLogs | LCM_Inventory | `LCM_Inventory\tools\Archive-LcmDaemonLogs.ps1` |  | LCM_Inventory | keep | |
| 685 | BCR | LCM_Inventory | `LCM_Inventory\tools\Invoke-MacriumBcrReview.ps1` |  | LCM_Inventory | keep | |
| 700 | BcrDispatcher | LCM_Inventory | `LCM_Inventory\tools\Invoke-BcrDispatcher.ps1` |  | LCM_Inventory | keep | |
| 701 | buildofflinedocs | LCM_Inventory | `LCM_Inventory\tools\build_offline_docs.py` |  | LCM_Inventory | keep | |
| 702 | CallerIntentReconciliation | LCM_Inventory | `LCM_Inventory\tools\Invoke-CallerIntentReconciliation.ps1` |  | LCM_Inventory | keep | |
| 703 | ClearBCReviewTemp | LCM_Inventory | `LCM_Inventory\tools\Clear-BCReviewTemp.ps1` |  | LCM_Inventory | keep | |
| 704 | CompactBCompareReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-CompactBCompareReview.ps1` |  | LCM_Inventory | keep | |
| 705 | CompleteReviewCohort | LCM_Inventory | `LCM_Inventory\tools\Complete-ReviewCohort.ps1` |  | LCM_Inventory | keep | |
| 706 | CompleteToolDocumentation | LCM_Inventory | `LCM_Inventory\tools\Complete-ToolDocumentation.ps1` |  | LCM_Inventory | keep | |
| 707 | CreateLCMBaseline | LCM_Inventory | `LCM_Inventory\tools\Create-LCM_Baseline.ps1` |  | LCM_Inventory | keep | |
| 708 | CreateTool | LCM_Inventory | `LCM_Inventory\tools\Create-LcmTool.ps1` |  | LCM_Inventory | keep | |
| 683 | DismountMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Dismount-MacriumCurrentBaseline.ps1` |  | LCM_Inventory | keep | |
| 711 | ExportLcmKnowledgeBase | LCM_Inventory | `LCM_Inventory\tools\Export-LcmKnowledgeBase.ps1` |  | LCM_Inventory | keep | |
| 712 | ExportLCMRules | LCM_Inventory | `LCM_Inventory\tools\Export-LCMRules.ps1` |  | LCM_Inventory | keep | |
| 713 | FindChangeRequest | LCM_Inventory | `LCM_Inventory\tools\Find-ChangeRequest.ps1` |  | LCM_Inventory | keep | |
| 714 | FixDocumentation | LCM_Inventory | `LCM_Inventory\tools\Fix-Documentation.ps1` |  | LCM_Inventory | keep | |
| 715 | FormatLcmMarkdownDiagrams | LCM_Inventory | `LCM_Inventory\tools\Format-LcmMarkdownDiagrams.ps1` |  | LCM_Inventory | keep | |
| 716 | GenerateLog | LCM_Inventory | `LCM_Inventory\tools\Generate-Log.ps1` |  | LCM_Inventory | keep | |
| 717 | GetGeminiInboxStatus | LCM_Inventory | `LCM_Inventory\tools\Get-GeminiInboxStatus.ps1` |  | LCM_Inventory | keep | |
| 718 | GetLCMRepositories | LCM_Inventory | `LCM_Inventory\tools\Get-LCM_Repositories.ps1` |  | LCM_Inventory | keep | |
| 719 | GetLcmTablePrintAtom | LCM_Inventory | `LCM_Inventory\tools\Get-LcmTablePrintAtom.ps1` |  | LCM_Inventory | keep | |
| 720 | GetOpenProposals | LCM_Inventory | `LCM_Inventory\tools\Get-OpenProposals.ps1` |  | LCM_Inventory | keep | |
| 721 | GetRealRepoActionPlan | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoActionPlan.ps1` |  | LCM_Inventory | keep | |
| 722 | GetRealRepoTargetProfile | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoTargetProfile.ps1` |  | LCM_Inventory | keep | |
| 723 | GetRealRepoTestPlan | LCM_Inventory | `LCM_Inventory\tools\Get-RealRepoTestPlan.ps1` |  | LCM_Inventory | keep | |
| 724 | GetReposUnderReview | LCM_Inventory | `LCM_Inventory\tools\Get-ReposUnderReview.ps1` |  | LCM_Inventory | keep | |
| 725 | InitializeAdminMode | LCM_Inventory | `LCM_Inventory\tools\Initialize-AdminMode.ps1` |  | LCM_Inventory | keep | |
| 726 | InitializeGitWorld | LCM_Inventory | `LCM_Inventory\tools\Initialize-GitWorld.ps1` |  | LCM_Inventory | keep | |
| 727 | InitializeRealRepoMethodInstance | LCM_Inventory | `LCM_Inventory\tools\Initialize-RealRepoMethodInstance.ps1` |  | LCM_Inventory | keep | |
| 730 | LCMAudit | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Audit.ps1` |  | LCM_Inventory | keep | |
| 688 | LcmDaemon | LCM_Inventory | `LCM_Inventory\tools\LcmDesktopDaemon.ps1` |  | LCM_Inventory | keep | |
| 731 | LcmDecisionGate | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDecisionGate.ps1` |  | LCM_Inventory | keep | |
| 733 | LCMGoodMorning | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_GoodMorning.ps1` |  | LCM_Inventory | keep | |
| 734 | LCMGoodNight | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_GoodNight.ps1` |  | LCM_Inventory | keep | |
| 735 | LCMMaintenance | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Maintenance.ps1` |  | LCM_Inventory | keep | |
| 736 | LcmPathMigration | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmPathMigration.ps1` |  | LCM_Inventory | keep | |
| 737 | LcmProtocol | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmProtocol.ps1` |  | LCM_Inventory | keep | |
| 738 | LCMPush | LCM_Inventory | `LCM_Inventory\tools\Invoke-LCM_Push.ps1` |  | LCM_Inventory | keep | |
| 739 | LcmPushRequalification | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmPushRequalification.ps1` |  | LCM_Inventory | keep | |
| 740 | LcmStageTwoFallback | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmStageTwoFallback.ps1` |  | LCM_Inventory | keep | |
| 741 | LcmSystemOneClient | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmSystemOneClient.ps1` |  | LCM_Inventory | keep | |
| 742 | LearnedAdviceReview | LCM_Inventory | `LCM_Inventory\tools\Invoke-LearnedAdviceReview.ps1` |  | LCM_Inventory | keep | |
| 743 | Level1AnalysisRefinement | LCM_Inventory | `LCM_Inventory\tools\Invoke-Level1AnalysisRefinement.ps1` |  | LCM_Inventory | keep | |
| 744 | LinkLcmLearnedAdvice | LCM_Inventory | `LCM_Inventory\tools\Link-LcmLearnedAdvice.ps1` |  | LCM_Inventory | keep | |
| 692 | MacriumDailyBcrBaseline | LCM_Inventory | `LCM_Inventory\tools\Invoke-MacriumDailyBcrBaseline.ps1` |  | LCM_Inventory | keep | |
| 749 | MakeAdmin | LCM_Inventory | `LCM_Inventory\tools\Make-Admin.ps1` |  | LCM_Inventory | keep | |
| 684 | MountMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Mount-MacriumLatestBaseline.ps1` |  | LCM_Inventory | keep | |
| 750 | NewRepositoryDocumentation | LCM_Inventory | `LCM_Inventory\tools\New-RepositoryDocumentation.ps1` |  | LCM_Inventory | keep | |
| 752 | ProcessLcmInbox | LCM_Inventory | `LCM_Inventory\tools\Process-LcmInbox.ps1` |  | LCM_Inventory | keep | |
| 753 | ProposalAction | LCM_Inventory | `LCM_Inventory\tools\Invoke-ProposalAction.ps1` |  | LCM_Inventory | keep | |
| 754 | PublishLCMProposalBundles | LCM_Inventory | `LCM_Inventory\tools\Publish-LCM_ProposalBundles.ps1` |  | LCM_Inventory | keep | |
| 755 | RealRepoDryRun | LCM_Inventory | `LCM_Inventory\tools\Invoke-RealRepoDryRun.ps1` |  | LCM_Inventory | keep | |
| 756 | ReasoningAnalysis | LCM_Inventory | `LCM_Inventory\tools\Invoke-ReasoningAnalysis.ps1` |  | LCM_Inventory | keep | |
| 689 | RegisterDaemon | LCM_Inventory | `LCM_Inventory\tools\Register-LcmDesktopDaemon.ps1` |  | LCM_Inventory | keep | |
| 757 | RemoveLcmShortName | LCM_Inventory | `LCM_Inventory\tools\Remove-LcmShortName.ps1` |  | LCM_Inventory | keep | |
| 691 | RenderLcmDisplay | LCM_Inventory | `LCM_Inventory\tools\Invoke-LcmDisplayRender.ps1` |  | LCM_Inventory | keep | |
| 758 | RepairLCMRules | LCM_Inventory | `LCM_Inventory\tools\Repair-LCMRules.ps1` |  | LCM_Inventory | keep | |
| 761 | SaveAllSessionMemory | LCM_Inventory | `LCM_Inventory\tools\Save-AllSessionMemory.ps1` |  | LCM_Inventory | keep | |
| 762 | SaveLCMRules | LCM_Inventory | `LCM_Inventory\tools\Save-LCMRules.ps1` |  | LCM_Inventory | keep | |
| 763 | SetGitRoot | LCM_Inventory | `LCM_Inventory\tools\Set-GitRoot.ps1` |  | LCM_Inventory | keep | |
| 764 | SetLcmActionProgress | LCM_Inventory | `LCM_Inventory\tools\Set-LcmActionProgress.ps1` |  | LCM_Inventory | keep | |
| 765 | SetLcmMachineRegistry | LCM_Inventory | `LCM_Inventory\tools\Set-LcmMachineRegistry.ps1` |  | LCM_Inventory | keep | |
| 766 | SetLcmReliefMode | LCM_Inventory | `LCM_Inventory\tools\Set-LcmReliefMode.ps1` |  | LCM_Inventory | keep | |
| 767 | SetRealRepoTestPlan | LCM_Inventory | `LCM_Inventory\tools\Set-RealRepoTestPlan.ps1` |  | LCM_Inventory | keep | |
| 686 | ShowActions | LCM_Inventory | `LCM_Inventory\tools\Show-Actions.ps1` |  | LCM_Inventory | keep | |
| 677 | ShowCM | LCM_Inventory | `LCM_Inventory\tools\Show-LcmControl.ps1` |  | LCM_Inventory | keep | |
| 678 | ShowCmdAnalysis | LCM_Inventory | `LCM_Inventory\tools\Show-CmdFolderAnalysis.ps1` |  | LCM_Inventory | keep | |
| 672 | ShowDaemon | LCM_Inventory | `LCM_Inventory\tools\Show-LcmDaemon.ps1` |  | LCM_Inventory | keep | |
| 673 | ShowFailureAnalysis | LCM_Inventory | `LCM_Inventory\tools\Show-FailureAnalysis.ps1` |  | LCM_Inventory | keep | |
| 768 | ShowFailureDiagnostic | LCM_Inventory | `LCM_Inventory\tools\Show-LcmFailureDiagnostic.ps1` |  | LCM_Inventory | keep | |
| 674 | ShowLastLog | LCM_Inventory | `LCM_Inventory\tools\Show-LastLog.ps1` |  | LCM_Inventory | keep | |
| 769 | ShowLcmActiveLauncher | LCM_Inventory | `LCM_Inventory\tools\Show-LcmActiveLauncher.ps1` |  | LCM_Inventory | keep | |
| 770 | ShowLcmAnalysisViewer | LCM_Inventory | `LCM_Inventory\tools\Show-LcmAnalysisViewer.ps1` |  | LCM_Inventory | keep | |
| 771 | ShowLCMInventoryApp | LCM_Inventory | `LCM_Inventory\tools\Show-LCM_InventoryApp.ps1` |  | LCM_Inventory | keep | |
| 772 | ShowLCMReadiness | LCM_Inventory | `LCM_Inventory\tools\Show-LCM_Readiness.ps1` |  | LCM_Inventory | keep | |
| 773 | ShowRepos | LCM_Inventory | `LCM_Inventory\tools\Show-Repos.ps1` |  | LCM_Inventory | keep | |
| 774 | ShowRules | LCM_Inventory | `LCM_Inventory\tools\Show-Rules.ps1` |  | LCM_Inventory | keep | |
| 775 | ShowStrategies | LCM_Inventory | `LCM_Inventory\tools\Show-Strategies.ps1` |  | LCM_Inventory | keep | |
| 690 | ShowToolIndex | LCM_Inventory | `LCM_Inventory\tools\Show-ToolIndex.ps1` |  | LCM_Inventory | keep | |
| 776 | ShowToolIntents | LCM_Inventory | `LCM_Inventory\tools\Show-ToolIntents.ps1` |  | LCM_Inventory | keep | |
| 777 | SplitTextFile | LCM_Inventory | `LCM_Tools\tools\Split-TextFile.ps1` | link; catalog says LCM_Inventory, file lives in LCM_Tools | General_Tools | keep | |
| 778 | StartMacriumDailyBackup | LCM_Inventory | `LCM_Inventory\tools\Start-MacriumDailyBackup.ps1` |  | LCM_Inventory | keep | |
| 779 | StartRemoteBridge | LCM_Inventory | `LCM_Inventory\tools\Start-RemoteBridge.ps1` |  | LCM_Inventory | keep | |
| 780 | SubmitReviewResult | LCM_Inventory | `LCM_Inventory\tools\Submit-ReviewResult.ps1` |  | LCM_Inventory | keep | |
| 781 | SyncGeminiInbox | LCM_Inventory | `LCM_Inventory\tools\Sync-GeminiInbox.ps1` |  | LCM_Inventory | keep | |
| 782 | SyncLcmAppCatalog | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmAppCatalog.ps1` |  | LCM_Inventory | keep | |
| 783 | SyncLcmCatalogMacros | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmCatalogMacros.ps1` |  | LCM_Inventory | keep | |
| 784 | SyncLcmModuleVersions | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmModuleVersions.ps1` |  | LCM_Inventory | keep | |
| 785 | SyncLcmProposalsDb | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmProposalsDb.ps1` |  | LCM_Inventory | keep | |
| 786 | SyncLcmToolCatalogDb | LCM_Inventory | `LCM_Inventory\tools\Sync-LcmToolCatalogDb.ps1` |  | LCM_Inventory | keep | |
| 787 | syncproposalsdb | LCM_Inventory | `LCM_Inventory\tools\sync_proposals_db.py` |  | LCM_Inventory | keep | |
| 788 | synctoolcatalogdb | LCM_Inventory | `LCM_Inventory\tools\sync_tool_catalog_db.py` |  | LCM_Inventory | keep | |
| 789 | SyncToolSymlinks | LCM_Inventory | `LCM_Inventory\tools\Sync-ToolSymlinks.ps1` |  | LCM_Inventory | keep | |
| 790 | TestDocumentationCompleteness | LCM_Inventory | `LCM_Inventory\tools\Test-DocumentationCompleteness.ps1` |  | LCM_Inventory | keep | |
| 791 | TestExternalTools | LCM_Inventory | `LCM_Inventory\tools\Test-ExternalTools.ps1` |  | LCM_Inventory | keep | |
| 792 | TestGeneralReadiness | LCM_Inventory | `LCM_Inventory\tools\Test-GeneralReadiness.ps1` |  | LCM_Inventory | keep | |
| 793 | TestGuardrail | LCM_Inventory | `LCM_Inventory\tools\Test-Guardrail.ps1` |  | LCM_Inventory | keep | |
| 682 | TestLCM_Readiness | LCM_Inventory | `LCM_Inventory\tools\Test-LCM_Readiness.ps1` |  | LCM_Inventory | keep | |
| 794 | TestLcmDeterministicGate | LCM_Inventory | `LCM_Inventory\tools\Test-LcmDeterministicGate.ps1` |  | LCM_Inventory | keep | |
| 795 | TestLCMDrift | LCM_Inventory | `LCM_Inventory\tools\Test-LCM_Drift.ps1` |  | LCM_Inventory | keep | |
| 796 | TestLCMIncrementalGovernance | LCM_Inventory | `LCM_Inventory\tools\Test-LCMIncrementalGovernance.ps1` |  | LCM_Inventory | keep | |
| 797 | TestLCMRuleHealth | LCM_Inventory | `LCM_Inventory\tools\Test-LCMRuleHealth.ps1` |  | LCM_Inventory | keep | |
| 798 | TestLcmStrategyConsistency | LCM_Inventory | `LCM_Inventory\tools\Test-LcmStrategyConsistency.ps1` |  | LCM_Inventory | keep | |
| 675 | TestMacriumBaseline | LCM_Inventory | `LCM_Inventory\tools\Test-MacriumCurrentBaseline.ps1` |  | LCM_Inventory | keep | |
| 799 | TestRealRepoProposalCleanup | LCM_Inventory | `LCM_Inventory\tools\Test-RealRepoProposalCleanup.ps1` |  | LCM_Inventory | keep | |
| 800 | TestReviewCommitGate | LCM_Inventory | `LCM_Inventory\tools\Test-ReviewCommitGate.ps1` |  | LCM_Inventory | keep | |
| 680 | ToolsExplorer | LCM_Inventory | `LCM_Inventory\tools\Show-ToolsExplorer.ps1` |  | LCM_Inventory | keep | |
| 801 | UpdateGemini | LCM_Inventory | `LCM_Inventory\tools\Update-Gemini.ps1` |  | LCM_Inventory | keep | |
| 802 | UpdateProposal | LCM_Inventory | `LCM_Inventory\tools\Update-Proposal.ps1` |  | LCM_Inventory | keep | |
| 803 | UpdateToolCatalog | LCM_Inventory | `LCM_Inventory\tools\Update-ToolCatalog.ps1` |  | LCM_Inventory | keep | |
| 805 | ValidateRules | LCM_Inventory | `LCM_Inventory\tools\ValidateRules.ps1` |  | LCM_Inventory | keep | |
| 807 | InvokeSupervisionRunner | LCM_Supervision | `LCM_Supervision\tools\Invoke-SupervisionRunner.ps1` | link | LCM_Supervision | keep | |
| 806 | ManageSupervisionTask | LCM_Supervision | `LCM_Supervision\tools\Manage-SupervisionTask.ps1` | link | LCM_Supervision | keep | |
| 808 | ShowSupervision | LCM_Supervision | `LCM_Supervision\tools\Show-Supervision.ps1` | link | LCM_Supervision | keep | |
| 814 | Add2Path | LCM_Tools | `LCM_Tools\tools\Add2Path.ps1` | link | General_Tools | keep | |
| 815 | AdminShell | LCM_Tools | `LCM_Tools\tools\AdminShell.ps1` | link | General_Tools | keep | |
| 817 | BackgroundApply | LCM_Tools | `LCM_Tools\tools\BackgroundApply.ps1` | link | General_Tools | keep | |
| 819 | BootIdentity | LCM_Tools | `LCM_Tools\tools\BootIdentity.ps1` | link | General_Tools | keep | |
| 820 | Cleanup | LCM_Tools | `LCM_Tools\tools\Cleanup.ps1` | link | General_Tools | keep | |
| 821 | CleanWindowsUpdates | LCM_Tools | `LCM_Tools\tools\CleanWindowsUpdates.ps1` | link | General_Tools | keep | |
| 824 | CreateDesktopBGInfo | LCM_Tools | `LCM_Tools\tools\Create_DesktopBGInfo.ps1` | link | General_Tools | keep | |
| 828 | Disable | LCM_Tools | `LCM_Tools\tools\Disable.ps1` | link | General_Tools | keep | |
| 829 | DiskAssignmentStatus | LCM_Tools | `LCM_Tools\tools\DiskAssignmentStatus.ps1` | link | General_Tools | keep | |
| 831 | EFIChecker | LCM_Tools | `LCM_Tools\tools\EFIChecker.ps1` | link | General_Tools | keep | |
| 832 | Enable | LCM_Tools | `LCM_Tools\tools\Enable.ps1` | link | General_Tools | keep | |
| 836 | ExportOneNoteSectionToMarkdown | LCM_Tools | `LCM_Tools\tools\Export-OneNoteSectionToMarkdown.ps1` | link | General_Tools | keep | |
| 809 | FolderTimeUpdate | LCM_Tools | `LCM_Inventory\tools\FolderTimeUpdate.ps1` | identical: LCM_Tools\tools\FolderTimeUpdate.ps1; operator folder-timestamp tool; delete the identical LCM_Inventory copy | General_Tools | keep | |
| 838 | GetPartialFileContent | LCM_Tools | `LCM_Tools\tools\GetPartialFileContent.ps1` | link | General_Tools | keep | |
| 839 | GetRecoveryVolume | LCM_Tools | `LCM_Tools\tools\Get-RecoveryVolume.ps1` | link | General_Tools | keep | |
| 840 | GetSamurizeInfo | LCM_Tools | `LCM_Tools\tools\Get_SamurizeInfo.ps1` | link | General_Tools | keep | |
| 841 | GetTailFileContent | LCM_Tools | `LCM_Tools\tools\GetTailFileContent.ps1` | link | General_Tools | keep | |
| 842 | GitRestoreHubToLocalAll | LCM_Tools | `LCM_Tools\tools\Git_Restore_HubToLocal_All.ps1` | link | General_Tools | keep | |
| 843 | InstallAutoDTBGInfo | LCM_Tools | `LCM_Tools\tools\InstallAutoDT_BG_Info.ps1` | link | General_Tools | keep | |
| 844 | InstallGoEnvironment | LCM_Tools | `LCM_Tools\tools\Install-GoEnvironment.ps1` | link | General_Tools | keep | |
| 851 | ListDeviceNameandPath | LCM_Tools | `LCM_Tools\tools\List-Device-Name-and-Path.ps1` | link | General_Tools | keep | |
| 853 | OneNoteCOMDiagnosticHierarchyProbe | LCM_Tools | `LCM_Tools\tools\OneNoteCOM_DiagnosticHierarchyProbe.ps1` | link | General_Tools | keep | |
| 854 | OneNoteHierarchyDiscovery | LCM_Tools | `LCM_Tools\tools\OneNoteHierarchyDiscovery.ps1` | link | General_Tools | keep | |
| 858 | ProfileModify | LCM_Tools | `LCM_Tools\tools\ProfileModify.ps1` | link | General_Tools | keep | |
| 859 | ProfileRecoveryToolkit | LCM_Tools | `LCM_Tools\tools\ProfileRecoveryToolkit.ps1` | link | General_Tools | keep | |
| 861 | RelocateJunctions | LCM_Tools | `LCM_Tools\tools\RelocateJunctions.ps1` | link | General_Tools | keep | |
| 863 | ReplaceByJunction | LCM_Tools | `LCM_Inventory\tools\ReplaceByJunction.ps1` | identical: LCM_Tools\tools\ReplaceByJunction.ps1; delete the identical LCM_Inventory copy (26.8 KB) | General_Tools | keep | |
| 865 | SafelyRepairUserProfile | LCM_Tools | `LCM_Tools\tools\SafelyRepairUserProfile.ps1` | link | General_Tools | keep | |
| 870 | SplitOneNoteExportDocxForGemini | LCM_Tools | `LCM_Tools\tools\Split-OneNoteExportDocxForGemini.ps1` | link | General_Tools | keep | |
| 872 | SystemConfigurationasusdebloater | LCM_Tools | `SystemConfiguration\Source\asus-debloater.ps1` | namesake: LCM_Inventory\tools\asus-debloater.ps1, LCM_Tools\tools\asus-debloater.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | |
| 874 | SystemConfigurationGoAdm | LCM_Tools | `SystemConfiguration\Source\GoAdm.ps1` | namesake: LCM_Tools\tools\GoAdm.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | |
| 876 | SystemConfigurationsearch certificate stores for private key container Guids | LCM_Tools | `SystemConfiguration\Source\search certificate stores for private key container Guids.ps1` | namesake: LCM_Tools\tools\search certificate stores for private key container Guids.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | |
| 878 | SystemConfigurationSetMachineWideExecutionPolicy | LCM_Tools | `SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1` | namesake: LCM_Tools\tools\Set-MachineWideExecutionPolicy.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | |
| 880 | SystemConfigurationTestPowerShellHklmState | LCM_Tools | `SystemConfiguration\Source\Test-PowerShellHklmState.ps1` | namesake: LCM_Tools\tools\Test-PowerShellHklmState.ps1; catalog subsystem LCM_Tools -> SystemConfiguration (mechanical) | SystemConfiguration | keep | |
| 881 | TestFileReadIntegrity | LCM_Tools | `LCM_Inventory\tools\Test-FileReadIntegrity.ps1` | identical: LCM_Tools\tools\Test-FileReadIntegrity.ps1; delete the identical LCM_Inventory copy | General_Tools | keep | |
| 883 | Toggle Windows Search on off | LCM_Tools | `LCM_Tools\tools\Toggle Windows Search on off.ps1` | link | General_Tools | keep | |
| 884 | Uninstall | LCM_Tools | `LCM_Tools\tools\Uninstall.ps1` | link | General_Tools | keep | |
| 885 | UninstallAutoDTBGInfo | LCM_Tools | `LCM_Tools\tools\UninstallAutoDT_BG_Info.ps1` | link | General_Tools | keep | |
| 886 | Verifyer | LCM_Tools | `LCM_Tools\tools\Verifyer.ps1` | link | General_Tools | keep | |

## Mechanical catalog fixes (77, no disposition needed)

| ID | Tool | Catalog path | Physical home | Subsystem now -> by home |
|---:|:---|:---|:---|:---|
| 669 | SuperController | `LCM_Inventory\tools\Show-SuperController.ps1` | `LCM_Inventory\tools\Show-SuperController.ps1` | LCM -> LCM_Inventory |
| 777 | SplitTextFile | `LCM_Inventory\tools\Split-TextFile.ps1` | `LCM_Tools\tools\Split-TextFile.ps1` | LCM_Inventory -> LCM_Tools |
| 806 | ManageSupervisionTask | `LCM_Inventory\tools\Manage-SupervisionTask.ps1` | `LCM_Supervision\tools\Manage-SupervisionTask.ps1` | LCM_Supervision -> LCM_Supervision |
| 807 | InvokeSupervisionRunner | `LCM_Inventory\tools\Invoke-SupervisionRunner.ps1` | `LCM_Supervision\tools\Invoke-SupervisionRunner.ps1` | LCM_Supervision -> LCM_Supervision |
| 808 | ShowSupervision | `LCM_Inventory\tools\Show-Supervision.ps1` | `LCM_Supervision\tools\Show-Supervision.ps1` | LCM_Supervision -> LCM_Supervision |
| 809 | FolderTimeUpdate | `LCM_Inventory\tools\FolderTimeUpdate.ps1` | `LCM_Inventory\tools\FolderTimeUpdate.ps1` | LCM_Tools -> LCM_Inventory |
| 812 | Activate | `LCM_Inventory\tools\Activate.ps1` | `LCM_Tools\tools\Activate.ps1` | LCM_Tools -> LCM_Tools |
| 813 | Activatepy | `LCM_Inventory\tools\Activate_py.ps1` | `LCM_Tools\tools\Activate_py.ps1` | LCM_Tools -> LCM_Tools |
| 814 | Add2Path | `LCM_Inventory\tools\Add2Path.ps1` | `LCM_Tools\tools\Add2Path.ps1` | LCM_Tools -> LCM_Tools |
| 815 | AdminShell | `LCM_Inventory\tools\AdminShell.ps1` | `LCM_Tools\tools\AdminShell.ps1` | LCM_Tools -> LCM_Tools |
| 816 | AllowSecureWinaeroTweaker | `LCM_Inventory\tools\AllowSecureWinaeroTweaker.ps1` | `LCM_Tools\tools\AllowSecureWinaeroTweaker.ps1` | LCM_Tools -> LCM_Tools |
| 817 | BackgroundApply | `LCM_Inventory\tools\BackgroundApply.ps1` | `LCM_Tools\tools\BackgroundApply.ps1` | LCM_Tools -> LCM_Tools |
| 818 | Bad CopyJunctionsOnly | `LCM_Inventory\tools\Bad Copy-JunctionsOnly.ps1` | `LCM_Tools\tools\Bad Copy-JunctionsOnly.ps1` | LCM_Tools -> LCM_Tools |
| 819 | BootIdentity | `LCM_Inventory\tools\BootIdentity.ps1` | `LCM_Tools\tools\BootIdentity.ps1` | LCM_Tools -> LCM_Tools |
| 820 | Cleanup | `LCM_Inventory\tools\Cleanup.ps1` | `LCM_Tools\tools\Cleanup.ps1` | LCM_Tools -> LCM_Tools |
| 821 | CleanWindowsUpdates | `LCM_Inventory\tools\CleanWindowsUpdates.ps1` | `LCM_Tools\tools\CleanWindowsUpdates.ps1` | LCM_Tools -> LCM_Tools |
| 822 | CopilotReasoningAnalysis | `LCM_Inventory\tools\Invoke-CopilotReasoningAnalysis.ps1` | `LCM_Tools\tools\Invoke-CopilotReasoningAnalysis.ps1` | LCM_Tools -> LCM_Tools |
| 823 | CreateContextSnapshot | `LCM_Inventory\tools\Create-ContextSnapshot.ps1` | `LCM_Tools\tools\Create-ContextSnapshot.ps1` | LCM_Tools -> LCM_Tools |
| 824 | CreateDesktopBGInfo | `LCM_Inventory\tools\Create_DesktopBGInfo.ps1` | `LCM_Tools\tools\Create_DesktopBGInfo.ps1` | LCM_Tools -> LCM_Tools |
| 826 | deactivate | `LCM_Inventory\tools\deactivate.ps1` | `LCM_Tools\tools\deactivate.ps1` | LCM_Tools -> LCM_Tools |
| 827 | DesktopSubFoldersLauncher | `LCM_Inventory\tools\DesktopSubFoldersLauncher.ps1` | `LCM_Tools\tools\DesktopSubFoldersLauncher.ps1` | LCM_Tools -> LCM_Tools |
| 828 | Disable | `LCM_Inventory\tools\Disable.ps1` | `LCM_Tools\tools\Disable.ps1` | LCM_Tools -> LCM_Tools |
| 829 | DiskAssignmentStatus | `LCM_Inventory\tools\DiskAssignmentStatus.ps1` | `LCM_Tools\tools\DiskAssignmentStatus.ps1` | LCM_Tools -> LCM_Tools |
| 830 | DiskState | `LCM_Inventory\tools\DiskState.ps1` | `LCM_Tools\tools\DiskState.ps1` | LCM_Tools -> LCM_Tools |
| 831 | EFIChecker | `LCM_Inventory\tools\EFIChecker.ps1` | `LCM_Tools\tools\EFIChecker.ps1` | LCM_Tools -> LCM_Tools |
| 832 | Enable | `LCM_Inventory\tools\Enable.ps1` | `LCM_Tools\tools\Enable.ps1` | LCM_Tools -> LCM_Tools |
| 833 | ExportAntigravityReasoningTranscript | `LCM_Inventory\tools\Export-AntigravityReasoningTranscript.ps1` | `LCM_Inventory\tools\Export-AntigravityReasoningTranscript.ps1` | LCM_Tools -> LCM_Inventory |
| 834 | ExportCopilotReasoningTranscript | `LCM_Inventory\tools\Export-CopilotReasoningTranscript.ps1` | `LCM_Tools\tools\Export-CopilotReasoningTranscript.ps1` | LCM_Tools -> LCM_Tools |
| 835 | ExportCopilotSessionHandoff | `LCM_Inventory\tools\Export-CopilotSessionHandoff.ps1` | `LCM_Tools\tools\Export-CopilotSessionHandoff.ps1` | LCM_Tools -> LCM_Tools |
| 836 | ExportOneNoteSectionToMarkdown | `LCM_Inventory\tools\Export-OneNoteSectionToMarkdown.ps1` | `LCM_Tools\tools\Export-OneNoteSectionToMarkdown.ps1` | LCM_Tools -> LCM_Tools |
| 837 | GetDevicePathfromDeviceName | `LCM_Inventory\tools\Get-DevicePath-from-DeviceName.ps1` | `LCM_Tools\tools\Get-DevicePath-from-DeviceName.ps1` | LCM_Tools -> LCM_Tools |
| 838 | GetPartialFileContent | `LCM_Inventory\tools\GetPartialFileContent.ps1` | `LCM_Tools\tools\GetPartialFileContent.ps1` | LCM_Tools -> LCM_Tools |
| 839 | GetRecoveryVolume | `LCM_Inventory\tools\Get-RecoveryVolume.ps1` | `LCM_Tools\tools\Get-RecoveryVolume.ps1` | LCM_Tools -> LCM_Tools |
| 840 | GetSamurizeInfo | `LCM_Inventory\tools\Get_SamurizeInfo.ps1` | `LCM_Tools\tools\Get_SamurizeInfo.ps1` | LCM_Tools -> LCM_Tools |
| 841 | GetTailFileContent | `LCM_Inventory\tools\GetTailFileContent.ps1` | `LCM_Tools\tools\GetTailFileContent.ps1` | LCM_Tools -> LCM_Tools |
| 842 | GitRestoreHubToLocalAll | `LCM_Inventory\tools\Git_Restore_HubToLocal_All.ps1` | `LCM_Tools\tools\Git_Restore_HubToLocal_All.ps1` | LCM_Tools -> LCM_Tools |
| 843 | InstallAutoDTBGInfo | `LCM_Inventory\tools\InstallAutoDT_BG_Info.ps1` | `LCM_Tools\tools\InstallAutoDT_BG_Info.ps1` | LCM_Tools -> LCM_Tools |
| 844 | InstallGoEnvironment | `LCM_Inventory\tools\Install-GoEnvironment.ps1` | `LCM_Tools\tools\Install-GoEnvironment.ps1` | LCM_Tools -> LCM_Tools |
| 846 | LcmJunctionFixer | `LCM_Inventory\tools\LcmJunctionFixer.ps1` | `LCM_Tools\tools\LcmJunctionFixer.ps1` | LCM_Tools -> LCM_Tools |
| 847 | LcmRepositoryNamingMigrationStaged | `LCM_Inventory\tools\Invoke-LcmRepositoryNamingMigrationStaged.ps1` | `LCM_Tools\tools\Invoke-LcmRepositoryNamingMigrationStaged.ps1` | LCM_Tools -> LCM_Tools |
| 848 | LCMReviewIntake | `LCM_Inventory\tools\Invoke-LCMReviewIntake.ps1` | `LCM_Tools\tools\Invoke-LCMReviewIntake.ps1` | LCM_Tools -> LCM_Tools |
| 849 | LCMStructureFixPostcleanup | `LCM_Inventory\tools\LCM_StructureFix-Post-cleanup.ps1` | `LCM_Tools\tools\LCM_StructureFix-Post-cleanup.ps1` | LCM_Tools -> LCM_Tools |
| 850 | LCMToolsSafeCopy | `LCM_Inventory\tools\SafeCopy.ps1` | `LCM_Tools\tools\SafeCopy.ps1` | LCM_Tools -> LCM_Tools |
| 851 | ListDeviceNameandPath | `LCM_Inventory\tools\List-Device-Name-and-Path.ps1` | `LCM_Tools\tools\List-Device-Name-and-Path.ps1` | LCM_Tools -> LCM_Tools |
| 853 | OneNoteCOMDiagnosticHierarchyProbe | `LCM_Inventory\tools\OneNoteCOM_DiagnosticHierarchyProbe.ps1` | `LCM_Tools\tools\OneNoteCOM_DiagnosticHierarchyProbe.ps1` | LCM_Tools -> LCM_Tools |
| 854 | OneNoteHierarchyDiscovery | `LCM_Inventory\tools\OneNoteHierarchyDiscovery.ps1` | `LCM_Tools\tools\OneNoteHierarchyDiscovery.ps1` | LCM_Tools -> LCM_Tools |
| 855 | PostCompute | `LCM_Inventory\tools\PostCompute.ps1` | `LCM_Tools\tools\PostCompute.ps1` | LCM_Tools -> LCM_Tools |
| 856 | PostWrite | `LCM_Inventory\tools\PostWrite.ps1` | `LCM_Tools\tools\PostWrite.ps1` | LCM_Tools -> LCM_Tools |
| 857 | PreCompute | `LCM_Inventory\tools\PreCompute.ps1` | `LCM_Tools\tools\PreCompute.ps1` | LCM_Tools -> LCM_Tools |
| 858 | ProfileModify | `LCM_Inventory\tools\ProfileModify.ps1` | `LCM_Tools\tools\ProfileModify.ps1` | LCM_Tools -> LCM_Tools |
| 859 | ProfileRecoveryToolkit | `LCM_Inventory\tools\ProfileRecoveryToolkit.ps1` | `LCM_Tools\tools\ProfileRecoveryToolkit.ps1` | LCM_Tools -> LCM_Tools |
| 860 | ReasoningAnalysisAuto | `LCM_Inventory\tools\Invoke-ReasoningAnalysisAuto.ps1` | `LCM_Inventory\tools\Invoke-ReasoningAnalysisAuto.ps1` | LCM_Tools -> LCM_Inventory |
| 861 | RelocateJunctions | `LCM_Inventory\tools\RelocateJunctions.ps1` | `LCM_Tools\tools\RelocateJunctions.ps1` | LCM_Tools -> LCM_Tools |
| 862 | RenameTestFolders | `LCM_Inventory\tools\RenameTestFolders.ps1` | `LCM_Tools\tools\RenameTestFolders.ps1` | LCM_Tools -> LCM_Tools |
| 863 | ReplaceByJunction | `LCM_Inventory\tools\ReplaceByJunction.ps1` | `LCM_Inventory\tools\ReplaceByJunction.ps1` | LCM_Tools -> LCM_Inventory |
| 864 | RunShell | `LCM_Inventory\tools\RunShell.ps1` | `LCM_Tools\tools\RunShell.ps1` | LCM_Tools -> LCM_Tools |
| 865 | SafelyRepairUserProfile | `LCM_Inventory\tools\SafelyRepairUserProfile.ps1` | `LCM_Tools\tools\SafelyRepairUserProfile.ps1` | LCM_Tools -> LCM_Tools |
| 866 | SetPSEnvMachine | `LCM_Inventory\tools\Set_PS_Env_Machine.ps1` | `LCM_Tools\tools\Set_PS_Env_Machine.ps1` | LCM_Tools -> LCM_Tools |
| 867 | SetUserEnv | `LCM_Inventory\tools\SetUser_Env.ps1` | `LCM_Tools\tools\SetUser_Env.ps1` | LCM_Tools -> LCM_Tools |
| 868 | ShortPromptPS | `LCM_Inventory\tools\ShortPromptPS.ps1` | `LCM_Tools\tools\ShortPromptPS.ps1` | LCM_Tools -> LCM_Tools |
| 869 | ShowPathPS | `LCM_Inventory\tools\ShowPathPS.ps1` | `LCM_Tools\tools\ShowPathPS.ps1` | LCM_Tools -> LCM_Tools |
| 870 | SplitOneNoteExportDocxForGemini | `LCM_Inventory\tools\Split-OneNoteExportDocxForGemini.ps1` | `LCM_Tools\tools\Split-OneNoteExportDocxForGemini.ps1` | LCM_Tools -> LCM_Tools |
| 871 | SyncLCMResearchSnapshot | `LCM_Inventory\tools\Sync-LCMResearchSnapshot.ps1` | `LCM_Tools\tools\Sync-LCMResearchSnapshot.ps1` | LCM_Tools -> LCM_Tools |
| 872 | SystemConfigurationasusdebloater | `SystemConfiguration\Source\asus-debloater.ps1` | `SystemConfiguration\Source\asus-debloater.ps1` | LCM_Tools -> SystemConfiguration |
| 874 | SystemConfigurationGoAdm | `SystemConfiguration\Source\GoAdm.ps1` | `SystemConfiguration\Source\GoAdm.ps1` | LCM_Tools -> SystemConfiguration |
| 875 | SystemConfigurationGoAdm | `LCM_Inventory\tools\GoAdm.ps1` | `LCM_Tools\tools\GoAdm.ps1` | LCM_Tools -> LCM_Tools |
| 876 | SystemConfigurationsearch certificate stores for private key container Guids | `SystemConfiguration\Source\search certificate stores for private key container Guids.ps1` | `SystemConfiguration\Source\search certificate stores for private key container Guids.ps1` | LCM_Tools -> SystemConfiguration |
| 877 | SystemConfigurationsearch certificate stores for private key container Guids | `LCM_Inventory\tools\search certificate stores for private key container Guids.ps1` | `LCM_Tools\tools\search certificate stores for private key container Guids.ps1` | LCM_Tools -> LCM_Tools |
| 878 | SystemConfigurationSetMachineWideExecutionPolicy | `SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1` | `SystemConfiguration\Source\Set-MachineWideExecutionPolicy.ps1` | LCM_Tools -> SystemConfiguration |
| 879 | SystemConfigurationSetMachineWideExecutionPolicy | `LCM_Inventory\tools\Set-MachineWideExecutionPolicy.ps1` | `LCM_Tools\tools\Set-MachineWideExecutionPolicy.ps1` | LCM_Tools -> LCM_Tools |
| 880 | SystemConfigurationTestPowerShellHklmState | `SystemConfiguration\Source\Test-PowerShellHklmState.ps1` | `SystemConfiguration\Source\Test-PowerShellHklmState.ps1` | LCM_Tools -> SystemConfiguration |
| 881 | TestFileReadIntegrity | `LCM_Inventory\tools\Test-FileReadIntegrity.ps1` | `LCM_Inventory\tools\Test-FileReadIntegrity.ps1` | LCM_Tools -> LCM_Inventory |
| 882 | TestPowerShellHklmState | `LCM_Inventory\tools\Test-PowerShellHklmState.ps1` | `LCM_Tools\tools\Test-PowerShellHklmState.ps1` | LCM_Tools -> LCM_Tools |
| 883 | Toggle Windows Search on off | `LCM_Inventory\tools\Toggle Windows Search on off.ps1` | `LCM_Tools\tools\Toggle Windows Search on off.ps1` | LCM_Tools -> LCM_Tools |
| 884 | Uninstall | `LCM_Inventory\tools\Uninstall.ps1` | `LCM_Tools\tools\Uninstall.ps1` | LCM_Tools -> LCM_Tools |
| 885 | UninstallAutoDTBGInfo | `LCM_Inventory\tools\UninstallAutoDT_BG_Info.ps1` | `LCM_Tools\tools\UninstallAutoDT_BG_Info.ps1` | LCM_Tools -> LCM_Tools |
| 886 | Verifyer | `LCM_Inventory\tools\Verifyer.ps1` | `LCM_Tools\tools\Verifyer.ps1` | LCM_Tools -> LCM_Tools |
