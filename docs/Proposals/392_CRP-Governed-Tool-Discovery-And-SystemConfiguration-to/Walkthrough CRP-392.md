# Walkthrough: CRP-392

Date: 2026-12-29 18:34:36

- SystemConfiguration/Source is now tools; 10 files there and 4 in General_Tools retired; 5 scripts moved to LCM_Inventory/tools. No reference outside the repositories was found (tasks, run keys, variables, shortcuts, runtime folder).
- Elevation: CheckElevation 0 violations. The self-permission of GoAdm and Set-MachineWideExecutionPolicy moved to their new short names (same scripts, nothing new granted). VolumeInventory DiskAssignmentStatus is not listed (no permission existed).
- DoT: 0 dangling, 0 unowned. Retired launcher names (16): DiagnoseOneDriveSync, Forced USO Unlock, PSSystemPrivilege, RenderLcmDisplay, SystemConfigurationAcronisMiniFilterCleanup, SystemConfigurationAsusDebloater, SystemConfigurationGetInternetConnectivityData, SystemConfigurationGetvEthernetData, SystemConfigurationGoAdm, SystemConfigurationInvokeAsusDebloater, SystemConfigurationSetBluetoothAlwaysOn, SystemConfigurationSetMachineWideExecutionPolicy, SystemConfigurationTestPowerShellHklmState, XYSystemPrivilege, lcmatomcalls, lcmdisplayregistry.
- Found and fixed on the way: two tests still expected the state before CRP-452 and CRP-477.
- Documentation impact: none (General_Tools only loses superseded duplicate scripts).

## Test 2026-12-30 13:26:46 (operator: no longer held, continued to in_review)

- Pester (DotIntegrity, ToolPermissionLevels, ToolValidation, TrampolineBanner): 12 passed, 0 failed.
- Parse of SystemConfiguration/tools and General_Tools/tools: 0 errors. SystemConfiguration/Source is gone.
- DoT integrity: 0 dangling; without gateway list 3 unowned (RenameProposal, run, ShowCrpDates), all catalog rows of type Gateway, so 0 unowned.

## Closing

### Result

1. DoT integrity 0 dangling, 0 unowned: met (2026-12-30; three gateway rows are catalog entries).
2. Former launcher names resolve or are listed as retired: met (16 listed above).
3. tools.sql dump before the change: not recorded in this Walkthrough.
4. Parse gate for moved and edited scripts: met (0 errors, 2026-12-30).

Open points: none new. The 75 atom rows under the former Source folder are archived history. Accepted by the operator
on 2027-01-01 against this record; the BCR baseline is newer than the change.

### Completion record
Completed: 2027-01-01 09:32:55  
Accepted by: rgbig  
Commits: LCM_AI 2bd3831, LCM_Inventory 5a534b60
