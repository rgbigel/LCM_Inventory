# Specification: CRP-392

Module: docs/Proposals/392_CRP-Governed-Tool-Discovery-And-SystemConfiguration-to/Specification CRP-392.md  
Purpose: Governed Tool Discovery And SystemConfiguration tools Folder  
Path: LCM_Inventory/docs/Proposals/392_CRP-Governed-Tool-Discovery-And-SystemConfiguration-to/Specification CRP-392.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: In Review  
Date: 2026-12-09 19:21:22

```yaml
CRP-ID: CRP-392
Title: Governed Tool Discovery And SystemConfiguration tools Folder
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-01 16:47:04
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-01: `SystemConfiguration\Source` uses a name meant for general programs; LCM uses `tools`. DoT misses tools of governed repositories because scan roots are a hard-coded list. Both are fixed here, together with a classification of every script into user-facing tool, subsystem App, internal helper or manual instruction.

- Held: sequenced after CRP-358 and BUG-391 (same files). Operator 2026-12-01 00:00:00 option A; two tickets (Q1).
- Review: this Specification only (Plan and Walkthrough not written yet).

### Operator decisions 2026-12-01 00:00:00

- Q1: two tickets (BUG-391, CRP-392).
- Q2: the classification is presented as a list of choices (section 4); the operator decides per entry.
- Q3: the four cross-repository duplicates stay in SystemConfiguration (details section 5).
- Q4: right program per file type; `.txt` launches nothing (manual instructions); implemented in BUG-391.
- LCM_Tools IS governed; it is a toolbox whose content is not yet absorbed into the methodology and tooling.

## 2. Gate 0 Contract

### Target State

1. `SystemConfiguration\Source` renamed to `SystemConfiguration\tools` (lowercase, as `LCM_Inventory\tools`); every reference updated: scan configuration, `Update-ToolCatalog.ps1`, `Create-LcmTool.ps1`, elevation data (in `tools.db` after CRP-358), DOX `Path:` headers and self-references of the moved scripts, `install/Installation.md`, the two `PC_Host_Subsystem_Architecture_Proposal.md` copies (updated in place with a status line), `DataDesign-Tools.md`.
2. Scan roots derived from `inventory.json` (all `lcm-governed` repositories) instead of a per-repository hard-coded list.
3. Every scanned file classified in `tools.db` per section 4 (existing audience/role columns where they fit); only user-facing tools and App entries get trampolines.
4. Duplicates resolved per section 5 and section 4 (code R).

### Invariants and Exit Criteria

- BUG-391 integrity check: 0 dangling, 0 unowned after regeneration.
- Every former trampoline name either still resolves or is listed as retired in the Walkthrough.
- `tools.sql` dump before the change, deleted after the completion checks.
- Parse gate for every moved or edited script.

### Explicit Non-Goals

- No rename of `Source`/`src`/`scripts` in AuthorizeMasterUser, BackgroundModifier, BootEntryManager, VolumeInventory (later, one repository at a time, own items).
- No absorption of the rest of LCM_Tools beyond the duplicates named here.
- No script content changes beyond paths, headers and self-references.
- Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Findings (verified 2026-12-01 00:00:00)

- In the five uncovered repositories, `tools\` holds only repository tooling (`Test-RepoReadiness.ps1`, `Invoke-ElevatedTest.ps1`); the user-facing programs sit in `Source`, `src` or the root and are installed into the runtime `cmd` folder by their own installers.
- `inventory.json` classifies LCM_Tools as `standard-git` / `not-lcm`, contradicting RULE-SUB-008 and the operator statement; scan-root derivation (target 2) depends on fixing this.
- `DoT\AuthorizeMasterUser.cmd` points into LCM_Tools, not into the AuthorizeMasterUser repository: a fifth cross-repository duplicate.
- SystemConfiguration contains duplicates of its own (section 4, code R).

## 4. Classification Choices (operator decides)

Codes: **T** user-facing tool (trampoline) - **A** App entry (trampoline to the App) - **I** internal (no trampoline) - **M** manual instruction `.txt` (listed, not launched) - **L** LCM workspace utility, candidate for LCM_Inventory (never into LCM_Tools: items from other subsystems do not move there, operator 2026-11-16 00:00:00) - **R** retire (history keeps it) - **?** no proposal.
Edit the Decision column; empty = Proposed accepted.

### 4.1 SystemConfiguration\Source

| File | Proposed | Reason | Decision |
|:---|:---|:---|:---|
| `@00`..`@22` (`.ps1`, `.cmd`, `.reg`, `.lnk`) | T | numbered customization steps, run singly | |
| `@01-...Encryption.txt`, `@09-...Folder_Comments.txt` | M | manual instruction | |
| `Apply-AllCustomizations.ps1` | A | runs all `@nn` steps: SystemConfiguration App entry | |
| `Get-InternetConnectivityData.ps1`, `Get-vEthernetData.ps1`, `Set-BluetoothAlwaysOn.ps1` | T | headed current versions | |
| `GetInternetConnectivityData.ps1`, `GetvEthernetData.ps1`, `SetBluetoothAlwaysOn.ps1` | R | older, smaller versions of the line above | |
| `AcronisMiniFilterCleanup.cmd`, `Forced USO Unlock.cmd`, `PS_SystemPrivilege.cmd`, `XY_SystemPrivilege.cmd`, `Diagnose-OneDriveSync.ps1` | R | byte-identical to `Invoke-AcronisMiniFilterCleanup.cmd`, `Unlock-ForcedUSO.cmd`, `Enter-PSSystemPrivilege.cmd`, `Enter-XYSystemPrivilege.cmd`, `Test-OneDriveSync.ps1` | |
| `asus-debloater.ps1` (1.1.0) | R | superseded by `Invoke-AsusDebloater.ps1` (1.2.0) | |
| `@19-DefineSecureD.ps1` vs `Set-SecureDVolume.ps1` | ? | same size and purpose, not identical | |
| `9_Use_Stylefolder_for_Folder_Comments.txt` (0 bytes) | R | empty copy of `@09` | |
| `New Text Document.txt` | R | stray copy of a KillLogitechUpdateFull header | |
| `-- 2*.reg` (space names) vs `--_2*.reg` (underscore names) | ? | pairs; `2c` identical, others differ in encoding or content; `--` prefix meaning unknown | |
| `11_Restore_the_classic_context_menus...reg`, `Add_all_folders...reg`, `Restore Extra Folders...reg`, `force_office_links_desktop.reg` | ? | non-`@` registry files, currently no trampoline | |
| `Use_OneNote_Windows_11_22h2_Dev_Port-SM29D6P3.txt` | M | manual instruction | |
| `ConvertTo-WorkspaceUtf8.ps1`, `Test-WorkspaceAsciiCompliance.ps1`, `Fix-LocalizedNames.ps1`, `Set-OneDriveGitExclusions.ps1`, `Stop-StuckGitProcess.ps1` | L | enforces LCM workspace rules, not machine configuration | |
| `Get-ChkdskBootLog.ps1`, `Get-DevicePathFromDeviceName.ps1`, `Get-SystemAclAudit.ps1`, `Repair-SystemAcl.ps1`, `Repair-UserProfile.ps1`, `Test-UserProfileHealth.ps1`, `Repair-EdgeWebViewRuntime.ps1`, `Reset-RecycleBin.ps1`, `Restore-EnvironmentRegistryKeys.ps1`, `Set-WindowsSearchService.ps1`, `Set-MouseFlickerInvariants.ps1`, `Kill-LogitechUpdate.ps1`, `ToggleSecure.ps1`, `Test-OneDriveSync.ps1`, `Invoke-AsusDebloater.ps1`, `GoAdm.ps1`, `Set-MachineWideExecutionPolicy.ps1`, `Test-PowerShellHklmState.ps1`, `Enter-*.cmd`, `Invoke-AcronisMiniFilterCleanup.cmd`, `Unlock-ForcedUSO.cmd`, `DismItFromE.cmd`, `Enter-CmdAdmin.cmd`, `Search-Everywhere.cmd`, `search certificate stores ... Guids.ps1` | T | machine maintenance and diagnostics | |
| `Install-OCRTools.ps1`, `Install-Tesseract.ps1`, `Install-PowerShell7Runtime.ps1`, `Invoke-BatchOcr.ps1` | T | installers of third-party runtimes, OCR batch | |
| `Build-MacriumScheduleTemplate.ps1` | T | backup schedule templates | |
| `Save-Clipboard.ps1` | T | user utility | |

### 4.2 Other governed repositories

| Repository | File | Proposed | Decision |
|:---|:---|:---|:---|
| all | `tools\Test-RepoReadiness.ps1`, `tools\Invoke-ElevatedTest.ps1` | I | |
| AuthorizeMasterUser | `Source\AuthorizeMasterUser.ps1` | A | |
| AuthorizeMasterUser | `Source\ACL-Check.ps1`, `ACL-Check-NoElev.ps1`, `ACL-Fix.ps1` | ? (no headers) | |
| BackgroundModifier | `Source\BackgroundModifier.ps1` | A | |
| BackgroundModifier | `Source\Background*Harness.ps1`, `BackgroundRenderer.ps1`, `BackgroundSetter.ps1` | I | |
| BackgroundModifier | `Install\*.ps1` | I (installation per `install/Installation.md`) | |
| BGMSAMVInv | (no user-facing script found) | - | |
| BootEntryManager | `Source\BootEntryManager.ps1` | A | |
| BootEntryManager | `BootEntryManager_Install.ps1` | I | |
| VolumeInventory | `src\VolumeInventory.ps1` | A | |
| VolumeInventory | `src\DiskAssignmentStatus.ps1` | T | |
| VolumeInventory | `src\Get-RecoveryVolume.ps1`, `scripts\Install-VolumeInventory.ps1` | I | |

## 5. Cross-Repository Duplicates (Q3: SystemConfiguration authoritative)

| Script | LCM_Tools\tools copy | SystemConfiguration copy | Action |
|:---|:---|:---|:---|
| `asus-debloater.ps1` | no header, raw | 1.1.0 (2026-08-21), itself superseded by `Invoke-AsusDebloater.ps1` 1.2.0 | delete both old copies; keep `Invoke-AsusDebloater.ps1` |
| `GoAdm.ps1` | 2.0.2, `-t` switch, header path `\cmd\GoAdm.ps1` | 2.2.0 (2026-08-26), `-TraceMode -ShowAll -Help` | delete LCM_Tools copy after confirming `-t` is covered (alias of `-TraceMode`) |
| `Set-MachineWideExecutionPolicy.ps1` | 1.0.0 (2026-06-05), legacy header | 1.1.0 (2026-08-25), DOX header | delete LCM_Tools copy |
| `Test-PowerShellHklmState.ps1` | carries the header of `Set-MachineWideExecutionPolicy.ps1` (copy error) | 1.1.0 (2026-08-25), audits HKLM policy | delete LCM_Tools copy |
| `AuthorizeMasterUser` | target of `DoT\AuthorizeMasterUser.cmd` | own repository | repository authoritative; to be confirmed at implementation |

- LCM_Tools copies came in with the raw toolbox absorption of 2026-11-11 00:00:00 (LCM_Tools commit `8cadfcf`, from OneDrive and Archiv-CMD).
- After deletion the trampolines lose their `SystemConfiguration` prefix (`GoAdm.cmd` etc. point to SystemConfiguration).

## 6. Open Items

- Section 4 decisions (operator). DONE (Decisions CRP-392.md).
- Fix the LCM_Tools classification in the source `inventory.json` is generated from (governed), before target 2. Carried to CRP-394.
- Trampoline target for Apps installed into the runtime `cmd` folder: repository entry or installed copy (operator question, asked 2026-12-01 00:00:00). DONE (row 23: the repository script).

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- register lcm_junction_guard.py and lcm_open_items.py in tools.db; GoodMorning runs --check? (from BUG-395 open item 3) [source: BUG-395 Specification BUG-395.md] DONE (both are catalog rows).
- register the line-ending repair tool (now Repair-LcmLineEndings.py) in tools.db (from CRP-332) [source: CRP-332 Implementation Plan CRP-332.md] DONE (catalog row).
- classification, path and version of the 8 external executables registered for documentation only (from CRP-345) [source: CRP-345 Walkthrough CRP-345.md] Carried to CRP-394.
