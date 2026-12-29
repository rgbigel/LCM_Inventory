# Walkthrough: CRP-392

Date: 2026-12-29 18:34:36

- SystemConfiguration/Source is now tools; 10 files there and 4 in General_Tools retired; 5 scripts moved to LCM_Inventory/tools. No reference outside the repositories was found (tasks, run keys, variables, shortcuts, runtime folder).
- Elevation: CheckElevation 0 violations. The self-permission of GoAdm and Set-MachineWideExecutionPolicy moved to their new short names (same scripts, nothing new granted). VolumeInventory DiskAssignmentStatus is not listed (no permission existed).
- DoT: 0 dangling, 0 unowned. Retired launcher names (16): DiagnoseOneDriveSync, Forced USO Unlock, PSSystemPrivilege, RenderLcmDisplay, SystemConfigurationAcronisMiniFilterCleanup, SystemConfigurationAsusDebloater, SystemConfigurationGetInternetConnectivityData, SystemConfigurationGetvEthernetData, SystemConfigurationGoAdm, SystemConfigurationInvokeAsusDebloater, SystemConfigurationSetBluetoothAlwaysOn, SystemConfigurationSetMachineWideExecutionPolicy, SystemConfigurationTestPowerShellHklmState, XYSystemPrivilege, lcmatomcalls, lcmdisplayregistry.
- Found and fixed on the way: two tests still expected the state before CRP-452 and CRP-477.
- Documentation impact: none (General_Tools only loses superseded duplicate scripts).
