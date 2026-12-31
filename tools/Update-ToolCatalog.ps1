<#
.SYNOPSIS
  Scans and synchronizes all LCM Workspace & Subsystem tools into canonical catalog artifacts.
.DESCRIPTION
  Module: Update-ToolCatalog
  Purpose: Scans and synchronizes all LCM Workspace & Subsystem tools into the tool store
           (LCM_Inventory/data/tools/tools.db: tools, tool_intents, atoms), documentation index (LCM_Inventory/docs/README.md), and standardizes
           clean short-name command trampolines in LCM_Inventory/Cmd/ adhering to the 4-category taxonomy
           (Setters, Showers, Getters, Action Runners).
           Extracts AST dependencies, enforces ShortName uniqueness, and cleans legacy long .cmd files.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: LCM_Inventory\tools\Update-ToolCatalog.ps1
  Authors: Rolf, Claude, LCM_AI Engine
  Version: 11.0.0
  Implementation Choices (CRP-427): Admin is 1 (eligible for elevation) or 0; AllowedAtoms lists the elevated
  actions of a tool. The stored value is kept across builds; a new tool starts as 0.
  Date: 2026-12-30 19:58:10
  Implementation Choices (CRP-358): the catalog and the intents are read from and written to tools.db through
  Get-LcmToolStoreDocument / Save-LcmToolStoreDocument (modules/LcmToolCatalog.psm1); the JSON files are retired.
  Implementation Choices (BUG-388): generated trampolines never start pwsh with -NoExit.
  Implementation Choices (BUG-421): the elevation branch of an admin trampoline dispatches its tool (the elevated
  atom) through DO with -elevated -noexit (elevated consoles stay open, RULE-ELEV-005), never the trampoline itself,
  and exits with the DO exit code; DO refuses an
  elevation it does not grant, so a non-elevated window can no longer re-dispatch in a loop.
  Implementation Choices (BUG-429): the build ends with the DO elevation policy export (Export-LcmElevationPolicy.py,
  CRP-343 T3), because the daemon reads only data/tools/elevation_policy.json; a failed export fails the build. With
  LCM_TOOLS_DB_PATH set (isolated store) the export reads that store and writes the policy next to it.
  Implementation Choices (CRP-366): Python launchers and examples name the registered interpreter
  (tools.db table runtimes via LcmRuntimeAtoms, RULE-PY-010) instead of a bare 'python' resolved through PATH;
  if the registry cannot be read, a warning is shown and the launchers keep 'python' (bookkeeping never aborts).
  Implementation Choices (BUG-368): Python intents record the registered interpreter as executable (was pwsh.exe).
  Implementation Choices (CRP-345): tools/automation/*.ahk are scanned as type AutoHotkey and registered as intents with executable AutoHotkey64.exe and the declared IntentElevated flag; they get no .cmd trampoline (run only through Invoke-LcmAhkAtom).
.PARAMETER Silent
  Suppresses non-error terminal output (useful in automated pipelines).
.PARAMETER ShowAll
  Displays granular scan discovery logs for every inspected directory.
.PARAMETER LogFile
  Custom log file destination. Defaults to LCM_Inventory\data\logs\lcm\Update-ToolCatalog-yyyyMMdd_HHmmss.log.
.PARAMETER Help
  Displays this comprehensive parameter reference and usage instructions (Aliases: -h, -?).
.EXAMPLE
  pwsh tools/Update-ToolCatalog.ps1 -h
.EXAMPLE
  pwsh tools/Update-ToolCatalog.ps1
.EXAMPLE
  pwsh tools/Update-ToolCatalog.ps1 -ShowAll
#>

[CmdletBinding()]
param(
  [switch]$Silent,
  [switch]$ShowAll,
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = '11.0.0'
$scriptName = "Update-ToolCatalog"

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " TOOL CATALOG & SHORT-NAME SYNCHRONIZATION ENGINE (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Scans and synchronizes all LCM Workspace & Subsystem tools into"
  Write-Host "  LCM_Inventory/data/tools/tools.db, LCM_Inventory/docs/README.md, and standardizes short-name"
  Write-Host "  command trampolines in LCM_Inventory/Cmd/ with AST dependency tracking."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Update-ToolCatalog.ps1 [-Silent] [-ShowAll] [-LogFile <path>] [-h]"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -Silent        : Suppresses interactive console status outputs."
  Write-Host "  -ShowAll       : Exposes verbose scan logs for each file and link target."
  Write-Host "  -LogFile <str> : Custom log file destination."
  Write-Host "  -h, -Help, -?  : Displays this comprehensive parameter reference."
  Write-Host ""
  Write-Host "EXAMPLES:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Update-ToolCatalog.ps1"
  Write-Host "  pwsh tools/Update-ToolCatalog.ps1 -ShowAll"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

# ------------------------------------------------------------------------------
# 1. Initialize Logging Context per RULE-PS-009
# ------------------------------------------------------------------------------
$workspaceRoot = if (-not [string]::IsNullOrWhiteSpace($env:LCM_WORKSPACE_ROOT)) {
  $env:LCM_WORKSPACE_ROOT.TrimEnd('\', '/')
} elseif ($PSScriptRoot -and (Test-Path -LiteralPath (Join-Path $PSScriptRoot '..\..\LCM_Inventory'))) {
  (Resolve-Path (Join-Path $PSScriptRoot '..\..')).Path
} elseif (-not [string]::IsNullOrWhiteSpace($env:Git_Root)) {
  $env:Git_Root.TrimEnd('\', '/')
} else {
  ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
}
$inventoryRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$toolsDir = Join-Path $inventoryRoot 'tools'
$cmdDir = Join-Path $inventoryRoot 'DoT'
$logDir = Join-Path $inventoryRoot 'data\logs\lcm'
$configDir = Join-Path $inventoryRoot 'config'
$docsDir = Join-Path $inventoryRoot 'docs'

if (-not (Test-Path -Path $logDir)) { New-Item -Path $logDir -ItemType Directory -Force | Out-Null }
if (-not (Test-Path -Path $cmdDir)) { New-Item -Path $cmdDir -ItemType Directory -Force | Out-Null }
if (-not (Test-Path -Path $configDir)) { New-Item -Path $configDir -ItemType Directory -Force | Out-Null }
if (-not (Test-Path -Path $docsDir)) { New-Item -Path $docsDir -ItemType Directory -Force | Out-Null }

if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
  $LogFile = Join-Path $logDir "$($scriptName)-$($timestampStr).log"
}
$script:ActiveLogFile = $LogFile
$script:ShowDetails = $ShowAll
$script:RepoElevationCache = @{}

Import-Module -Name (Join-Path $PSScriptRoot '..\..\LCM_Shared\Modules\Logging.psm1')  # CRP-487

Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " TOOL CATALOG SYNCHRONIZATION ENGINE (v$($scriptVersion))" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Workspace Root: $workspaceRoot" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Command Hub   : $cmdDir" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Audit Log     : $LogFile" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO

# CRP-358: tools.db is the only tool store (no JSON catalog any more)
$catalogStoreLabel = 'LCM_Inventory/data/tools/tools.db'
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmToolCatalog.psm1') -Force
$readmePath = Join-Path $docsDir 'README.md'

# ------------------------------------------------------------------------------
# 2. Authoritative Metadata Dictionary with Role, Audience, and Short-Names
# ------------------------------------------------------------------------------
$metadataOverrides = @{
  "LCM_Inventory\tools\Invoke-LcmDo.ps1" = @{
    ShortName   = "do"
    Aliases     = @("InvokeLcmDo", "lcmdo")
    Group       = "LCM_Inventory"
    Domain      = "LCM_Inventory"
    Audience    = "User"
    Role        = "Gateway"
    NoExit      = $false
    Category    = "Execution Gateway"
    Description = "Dispatches commands through the LCM Desktop Daemon on port 9876 for elevated or sandbox-free user desktop execution."
    Example     = 'do -Command "es.exe FolderTimeUpdate" -Sync'
  }
  "General_Tools\tools\FolderTimeUpdate.ps1" = @{
    ShortName   = "FolderTimeUpdate"
    Group       = "General_Tools"
    Domain      = "General_Tools"
    Audience    = "User"
    Role        = "DesktopGUI"
    NoExit      = $false
    Category    = "Utility"
    Description = "Updates folder modified timestamps based on newest contained child elements."
    Example     = 'FolderTimeUpdate'
  }
  "General_Tools\tools\Sync-LCMResearchSnapshot.ps1" = @{
    ShortName   = "SyncLCMResearchSnapshot"
    Group       = "General_Tools"
    Domain      = "General_Tools"
    Audience    = "Developer"
    Role        = "Utility"
    NoExit      = $false
    Category    = "Research Snapshot"
    Description = "Mirrors selected LCM workspace research and governance files to a configured snapshot destination."
  }
  # System Invariants & Hardware Stability
  # CRP-345: AHK atoms - registered intents only, run through Invoke-LcmAhkAtom (no .cmd trampoline).
  "CapsOff.ahk" = @{
    ShortName      = "CapsOffAtom"
    Group          = "General_Tools"
    Domain         = "General_Tools"
    Audience       = "User"
    Role           = "Atom"
    IntentElevated = $false
    NoExit         = $false
    Category       = "Keyboard"
    Description    = "AHK script (resident, started at logon from the Startup folder): forces Caps Lock off via SetCapsLockState AlwaysOff and a 500 ms timer; source General_Tools/tools/AHK/CapsOff.ahk."
    Example        = "Start-Process AutoHotkey64.exe 'General_Tools\tools\AHK\CapsOff.ahk'"
  }
  "Mount-MacriumBrowseDialog.ahk" = @{
    ShortName      = "MacriumBrowseDialogAtom"
    Group          = "LCM_Inventory"
    Domain         = "LCM_Inventory"
    Audience       = "Developer"
    Role           = "Atom"
    IntentElevated = $true
    NoExit         = $false
    Category       = "Macrium BCR Baseline"
    Description    = "AHK atom: completes the Macrium Reflect Browse Image dialog (writable mount); elevated, called by Invoke-MacriumMountWorker.ps1."
    Example        = "Invoke-LcmAhkAtom -Intent mount-macriumbrowsedialog -ArgumentList 60"
  }
  "Select-BeyondCompareTab.ahk" = @{
    ShortName      = "BeyondCompareTabAtom"
    Group          = "LCM_Inventory"
    Domain         = "LCM_Inventory"
    Audience       = "Developer"
    Role           = "Atom"
    IntentElevated = $false
    NoExit         = $false
    Category       = "Beyond Compare Review"
    Description    = "AHK atom: lists the tabs of one Beyond Compare window, activates the tab with a title prefix, or activates and refreshes it (CRP-346)."
    Example        = "Invoke-LcmAhkAtom -Intent select-beyondcomparetab -ArgumentList <hwnd>, refresh, _LCM"
  }
  "Invoke-MacriumDailyBcrBaseline.ps1" = @{
    ShortName   = "MacriumDailyBcrBaseline"
    Audience    = "Developer"
    Role        = "ReviewGate"
    Category    = "Beyond Compare Review"
    Description = "Prepares today Macrium Reflect image as writable Beyond Compare baseline with AutoHotkey (AHK) UI automation."
  }
  "Kill-LogitechUpdate.ps1" = @{
    ShortName   = "KillLogitech"
    Audience    = "User"
    Role        = "Invariants"
    Category    = "Hardware Stability"
    Description = "Enforces 54/54 Logitech updater suppressions across tasks, registry run keys, and services."
  }
  "Set-MouseFlickerInvariants.ps1" = @{
    ShortName   = "SetMouseFlicker"
    Audience    = "User"
    Role        = "Invariants"
    Category    = "Hardware Stability"
    Description = "Enforces AMD Radeon RX 580 ULPS disabled, DWM MPO OverlayTestMode=5, and PowerToys hook locks."
  }
  "Restore-SystemSettings.ps1" = @{
    ShortName   = "RestoreSystemSettings"
    Audience    = "User"
    Role        = "Invariants"
    Category    = "System Invariants"
    Description = "Authoritative LCM system restore tool restoring background services while enforcing anti-flicker invariants."
  }
  # Workspace Supervision Engine
  "Show-SupervisionHub.ps1" = @{
    ShortName   = "ShowSupervisionHub"
    Audience    = "User"
    Role        = "Visualization"
    Category    = "Supervision & Health"
    Description = "Renders and launches the interactive Workspace Supervision Hub dashboard on your desktop."
    Example     = 'pwsh -File "LCM_Supervision\tools\Show-SupervisionHub.ps1"'
  }
  "Manage-SupervisionTask.ps1" = @{
    ShortName   = "ManageSupervisionTask"
    Audience    = "User"
    Role        = "Management"
    Category    = "Supervision & Health"
    Description = "CM Task Controller to Start, Stop, Pause, Resume, Add, Delete, and Run supervision tasks."
    Example     = 'pwsh -File "LCM_Supervision\tools\Manage-SupervisionTask.ps1" -Action Get'
  }
  "Invoke-SupervisionRunner.ps1" = @{
    ShortName   = "InvokeSupervisionRunner"
    Audience    = "Developer"
    Role        = "Management"
    Category    = "Supervision & Health"
    Description = "Unified task dispatcher executing supervision cycles and logging observation telemetry."
    Example     = 'pwsh -File "LCM_Supervision\tools\Invoke-SupervisionRunner.ps1" -All'
  }
  # System Customizations (@00- to @21-)
  "@00-RegKeyDefaultTypeSet.cmd" = @{
    ShortName   = "RegKeyDefaultTypeSet"
    Aliases     = @("@00-RegKeyDefaultTypeSet", "@00-RegKey")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Registry Tweaks"
    Description = "Configures default registry key types, associations, and type safety flags."
    Example     = 'pwsh -File "SystemConfiguration\tools\@00-RegKeyDefaultTypeSet.cmd"'
  }
  "@00-Set_System_Font_Verdana-MedionPC.reg" = @{
    ShortName   = "SetSystemFontVerdanaMedion"
    Audience    = "User"
    Role        = "Customization"
    Category    = "System Fonts"
    Description = "Sets system UI font to Verdana (Medion PC hardware profile)."
    Example     = 'reg import "SystemConfiguration\tools\@00-Set_System_Font_Verdana-MedionPC.reg"'
  }
  "@00-Set_System_Font_Verdana.reg" = @{
    ShortName   = "SetSystemFontVerdana"
    Audience    = "User"
    Role        = "Customization"
    Category    = "System Fonts"
    Description = "Sets system UI font to Verdana across all Windows desktop interface elements."
    Example     = 'reg import "SystemConfiguration\tools\@00-Set_System_Font_Verdana.reg"'
  }
  "SkipTPM.cmd" = @{
    ShortName   = "SkipTPM"
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "System Setup"
    Description = "Applies bypass registry keys for TPM and CPU compatibility checks during dynamic updates."
    Example     = 'pwsh -File "SystemConfiguration\tools\SkipTPM.cmd"'
  }
  "@01-Use_GPEDIT.msc_to_disable_Encryption.txt" = @{
    ShortName   = "DisableEncryptionGuide"
    Audience    = "User"
    Role        = "Customization"
    Category    = "System Security"
    Description = "Reference guide and instructions for disabling BitLocker and drive encryption via Group Policy."
    Example     = 'notepad "SystemConfiguration\tools\@01-Use_GPEDIT.msc_to_disable_Encryption.txt"'
  }
  "@02-Set_the_date_and_time_format_(ADM_systemwide).ps1" = @{
    ShortName   = "SetDateTimeFormatAdm"
    Aliases     = @("@02-SetDateTimeFormatAdm")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Regional Settings"
    Description = "Configures ISO-standard date/time format (yyyy-MM-dd HH:mm:ss) system-wide across all user profiles."
    Example     = 'pwsh -File "SystemConfiguration\tools\@02-Set_the_date_and_time_format_(ADM_systemwide).ps1"'
  }
  "@03-Set_the_date_and_time_format_(HKCU_and_Current).reg" = @{
    ShortName   = "SetDateTimeFormatHkcu"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Regional Settings"
    Description = "Applies ISO date/time format registry overrides for current user (HKCU)."
    Example     = 'reg import "SystemConfiguration\tools\@03-Set_the_date_and_time_format_(HKCU_and_Current).reg"'
  }
  "@04-Remove_Removable_Drive_Icon.reg" = @{
    ShortName   = "RemoveRemovableDriveIcon"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Explorer Tweaks"
    Description = "Removes redundant removable drive duplicate icons from Explorer navigation tree."
    Example     = 'reg import "SystemConfiguration\tools\@04-Remove_Removable_Drive_Icon.reg"'
  }
  "@05-Kill_Explorer_showing_friendly_names.reg" = @{
    ShortName   = "KillExplorerFriendlyNames"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Explorer Tweaks"
    Description = "Disables friendly dates and abstracted filenames in Windows Explorer for raw canonical names."
    Example     = 'reg import "SystemConfiguration\tools\@05-Kill_Explorer_showing_friendly_names.reg"'
  }
  "@06-Configure_Easy_Context_Menu.lnk" = @{
    ShortName   = "ConfigureEasyContextMenu"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Context Menus"
    Description = "Shortcut launcher for Easy Context Menu configuration utility."
    Example     = 'start "SystemConfiguration\tools\@06-Configure_Easy_Context_Menu.lnk"'
  }
  "@07-Autorun_Entry_for_RenderLockScreen.cmd" = @{
    ShortName   = "AutorunRenderLockScreen"
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Desktop Personalization"
    Description = "Configures autorun startup registry entry for lock screen rendering runner."
    Example     = 'pwsh -File "SystemConfiguration\tools\@07-Autorun_Entry_for_RenderLockScreen.cmd"'
  }
  "@08-WinSetView.lnk" = @{
    ShortName   = "WinSetView"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Explorer Tweaks"
    Description = "Shortcut launcher for WinSetView folder view preferences customizer."
    Example     = 'start "SystemConfiguration\tools\@08-WinSetView.lnk"'
  }
  "@09-Use_Stylefolder_for_Folder_Comments.txt" = @{
    ShortName   = "StylefolderCommentsGuide"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Explorer Tweaks"
    Description = "Instruction guide for configuring desktop.ini folder comments via Stylefolder."
    Example     = 'notepad "SystemConfiguration\tools\@09-Use_Stylefolder_for_Folder_Comments.txt"'
  }
  "@10-More_Options_OFF.reg" = @{
    ShortName   = "MoreOptionsOff"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Context Menus"
    Description = "Disables Windows 11 'Show more options' collapsed context menu to restore classic full menu."
    Example     = 'reg import "SystemConfiguration\tools\@10-More_Options_OFF.reg"'
  }
  "@11-FileMenuTools.lnk" = @{
    ShortName   = "FileMenuTools"
    Audience    = "User"
    Role        = "Customization"
    Category    = "Context Menus"
    Description = "Shortcut launcher for FileMenuTools context menu extension."
    Example     = 'start "SystemConfiguration\tools\@11-FileMenuTools.lnk"'
  }
  "@12-Winaero_Tweaker.lnk" = @{
    ShortName   = "WinaeroTweaker"
    Audience    = "User"
    Role        = "Customization"
    Category    = "System Personalization"
    Description = "Shortcut launcher for Winaero Tweaker Windows customization suite."
    Example     = 'start "SystemConfiguration\tools\@12-Winaero_Tweaker.lnk"'
  }
  "@13-PowerToys.lnk" = @{
    ShortName   = "PowerToys"
    Audience    = "User"
    Role        = "Customization"
    Category    = "System Personalization"
    Description = "Shortcut launcher for Microsoft PowerToys suite."
    Example     = 'start "SystemConfiguration\tools\@13-PowerToys.lnk"'
  }
  "@14-SecureDesktopOff.ps1" = @{
    ShortName   = "SecureDesktopOff"
    Aliases     = @("@14-SecureDesktopOff")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Security Tweaks"
    Description = "Disables UAC secure desktop dimming switch (PromptOnSecureDesktop=0) for automation workflows."
    Example     = 'pwsh -File "SystemConfiguration\tools\@14-SecureDesktopOff.ps1"'
  }
  "@15-PS7AppKiller.ps1" = @{
    ShortName   = "PS7AppKiller"
    Aliases     = @("@15-PS7AppKiller")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Process Management"
    Description = "Terminates lingering or frozen background PowerShell 7 host processes."
    Example     = 'pwsh -File "SystemConfiguration\tools\@15-PS7AppKiller.ps1"'
  }
  "@16-GoAdm_changer.ps1" = @{
    ShortName   = "GoAdmChanger"
    Aliases     = @("@16-GoAdm_changer")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Administrative Privileges"
    Description = "Configures and switches GoAdm administrative privilege profiles."
    Example     = 'pwsh -File "SystemConfiguration\tools\@16-GoAdm_changer.ps1"'
  }
  "@17-FiraFonts.ps1" = @{
    ShortName   = "FiraFonts"
    Aliases     = @("@17-FiraFonts")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "System Fonts"
    Description = "Installs and registers Fira Code and Fira Sans fonts system-wide in Windows Font Table."
    Example     = 'pwsh -File "SystemConfiguration\tools\@17-FiraFonts.ps1"'
  }
  "@18-ShellNewPS1.ps1" = @{
    ShortName   = "ShellNewPS1"
    Aliases     = @("@18-ShellNewPS1")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Explorer Tweaks"
    Description = "Registers PowerShell (.ps1) script creation entry in Windows Explorer 'New' context menu."
    Example     = 'pwsh -File "SystemConfiguration\tools\@18-ShellNewPS1.ps1"'
  }
  "@19-DefineSecureD.ps1" = @{
    ShortName   = "DefineSecureD"
    Aliases     = @("@19-DefineSecureD", "SetSecureD")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Volume Security"
    Description = "Sets secure NTFS ACLs, volume labels, and link permissions on D: drive."
    Example     = 'pwsh -File "SystemConfiguration\tools\@19-DefineSecureD.ps1"'
  }
  "@20-KillLogitechUpdateFull.ps1" = @{
    ShortName   = "KillLogitechUpdateFull"
    Aliases     = @("@20-KillLogitechUpdateFull")
    Audience    = "User"
    Role        = "Invariants"
    NoExit      = $true
    Category    = "Hardware Stability"
    Description = "Enforces 54/54 Logitech updater suppressions across scheduled tasks, registry run keys, and services."
    Example     = 'pwsh -File "SystemConfiguration\tools\@20-KillLogitechUpdateFull.ps1"'
  }
  "@21-FixMouseFlickerInvariants.ps1" = @{
    ShortName   = "FixMouseFlickerInvariants"
    Aliases     = @("@21-FixMouseFlickerInvariants")
    Audience    = "User"
    Role        = "Invariants"
    NoExit      = $true
    Category    = "Hardware Stability"
    Description = "Enforces AMD Radeon RX 580 ULPS disabled, DWM MPO OverlayTestMode=5, and PowerToys hook locks."
    Example     = 'pwsh -File "SystemConfiguration\tools\@21-FixMouseFlickerInvariants.ps1"'
  }
  "@21-DesktopSubFoldersLauncher.cmd" = @{
    ShortName   = "DesktopSubFoldersLauncher"
    Aliases     = @("@21-DesktopSubFoldersLauncher")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Desktop Personalization"
    Description = "Launches master customization applicator with optional trace, pause, and hidden parameters."
    Example     = 'DesktopSubFoldersLauncher'
  }

  # System Customizations & AI Memory
  "Apply-AllCustomizations.ps1" = @{
    ShortName   = "ApplyAllCustomizations"
    Aliases     = @("ApplyCustomizations", "ApplyCustomization", "ApplyAllCustomization")
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "System Customization"
    Description = "Executes all @00- to @21- system customization scripts in numerical order."
    Example     = 'ApplyCustomizations'
  }
  "Initialize-SharedAiMemory.ps1" = @{
    ShortName   = "InitializeAiMemory"
    Audience    = "User"
    Role        = "Customization"
    Category    = "AI Memory Management"
    Description = "Migrates, safeguards, and verifies %USERPROFILE%\.gemini with persistent Drive A:\.gemini and GitHub baseline."
    Example     = 'InitializeAiMemory'
  }
  "ToggleSecure.ps1" = @{
    ShortName   = "ToggleSecure"
    Audience    = "User"
    Role        = "Customization"
    NoExit      = $true
    Category    = "Registry Tweaks"
    Description = "Toggles or sets Windows EnableSecureUIPaths (HKLM Policies\System) with live confirmation."
    Example     = 'ToggleSecure'
  }
  "Show-LastLog.ps1" = @{
    ShortName   = "ShowLastLog"
    Audience    = "User"
    Role        = "Diagnostics"
    NoExit      = $true
    Category    = "Log Diagnostics"
    Description = "Displays the most recently updated audit log in the workspace with live tail and level filtering."
    Example     = 'ShowLastLog'
  }
  "Show-ToolsExplorer.ps1" = @{
    ShortName   = "ToolsExplorer"
    Aliases     = @("ToolExplorer", "ShowTools", "tools")
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Category    = "Tool Discovery"
    Description = "Opens the modern interactive LCM Tool Explorer dashboard in the browser or terminal."
    Example     = 'ToolsExplorer'
  }
  "Show-ToolIndex.ps1" = @{
    ShortName   = "ShowToolIndex"
    Audience    = "Developer"
    Role        = "GUI"
    NoExit      = $false
    Category    = "Tool Discovery"
    Description = "Underlying generation engine for the interactive LCM Tool Explorer HTML application."
    Example     = 'ShowToolIndex'
  }
  "Show-Actions.ps1" = @{
    ShortName   = "ShowActions"
    Audience    = "User"
    Role        = "Telemetry"
    NoExit      = $false
    Category    = "Audit Logs"
    Description = "Fast lightweight terminal reader displaying recent operational actions and tool execution step summaries."
    Example     = 'ShowActions'
  }
  "Show-CmdFolderAnalysis.ps1" = @{
    ShortName   = "ShowCmdAnalysis"
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Category    = "Tool Analysis"
    Description = "Interactive HTML viewer analyzing all legacy batch scripts and modern PowerShell tool equivalents."
  }
  "AdminShell.ps1" = @{
  }
  "Mount-MacriumLatestBaseline.ps1" = @{
  }
  "lcm_rule_checks.py" = @{
    ShortName   = "CheckRules"
    Description = "Rule checks of the publish gate on request (--all), rule-to-check table (--table) (CRP-373)."
  }
  "Test-LcmElevationConsistency.py" = @{
    ShortName   = "CheckElevation"
    Description = "Elevation check on request: tool sources against the elevation permissions of tools.db (BUG-457)."
  }
  "Invoke-MacriumBcrReview.ps1" = @{
    ShortName   = "BCR"
    Aliases     = @("MacriumBcrReview")
    Audience    = "User"
    Role        = "ReviewGate"
    NoExit      = $false
    Category    = "Proposal Review"
    Description = "Opens the exact CRP/BUG Macrium BCR review using writable baseline and AutoHotkey (AHK) UI automation with _LCM Beyond Compare profile."
    Example     = 'BCR -CRP CRP-284 -RepositoryName LCM_Inventory'
  }
  "Invoke-AsusDebloater.ps1" = @{
    ShortName   = "AsusDebloater"
    Audience    = "User"
    Role        = "Repair"
    Category    = "Hardware Stability"
    Description = "Suppresses unnecessary ASUS background services and scheduled updater tasks."
    Example     = 'pwsh -File "SystemConfiguration\tools\Invoke-AsusDebloater.ps1"'
  }
  "Show-HaInventory.ps1" = @{
    ShortName   = "ShowHaInventory"
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Category    = "Subsystem GUI"
    Description = "Generates and launches the authoritative Home Assistant HaSSD06 Subsystem Viewer dashboard."
  }
  "ShowHaInventory.ps1" = @{
    ShortName   = "ShowHaInventory"
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Category    = "Subsystem GUI"
    Description = "Alias for Show-HaInventory.ps1. Generates and opens browser dashboard (SHOW_HA_INVENTORY.html)."
  }
  "Invoke-HaUpdateGate.ps1" = @{
    ShortName   = "HaUpdateGate"
    Audience    = "User"
    Role        = "QualityGate"
    Category    = "Subsystem Update Gate"
    Description = "5-stage update runner (RULE-SUB-006): changelog review, CRP extraction, backup & execution."
    Example     = 'pwsh -File "HaSSD06_Inventory\tools\Invoke-HaUpdateGate.ps1"'
  }
  "Update-HaInventory.ps1" = @{
    ShortName   = "UpdateHaInventory"
    Audience    = "User"
    Role        = "Telemetry"
    Category    = "Subsystem Telemetry"
    Description = "Pulls live WebSocket registry & REST data to reconcile all entities, devices, & integrations."
    Example     = 'pwsh -File "HaSSD06_Inventory\tools\Update-HaInventory.ps1"'
  }
  "Show-HaAuthDialog.ps1" = @{
    ShortName   = "ShowHaAuthDialog"
    Audience    = "User"
    Role        = "Auth"
    Category    = "JIT Authentication"
    Description = "WPF desktop dialog for secure ephemeral credentials with password reveal (RULE-SUB-003)."
    Example     = 'pwsh -File "HaSSD06\tools\subsystem\Show-HaAuthDialog.ps1"'
  }
  "Test-LCM_Readiness.ps1" = @{
    ShortName   = "TestLCM_Readiness"
    Aliases     = @("TestWorkspaceReadiness")
    Audience    = "User"
    Role        = "QualityGate"
    Category    = "Quality Gate"
    Description = "Executes the 5-stage automated LCM readiness quality gate across all repositories."
    Example     = 'pwsh -File "LCM_Inventory\tools\Test-LCM_Readiness.ps1"'
  }
  "Get-ChkdskBootLog.ps1" = @{
    ShortName   = "GetChkdskBootLog"
    Audience    = "User"
    Role        = "Diagnostics"
    Category    = "Disk Diagnostics"
    Description = "Extracts and parses the most recent CHKDSK boot log from the Windows Event Log."
    Example     = 'pwsh -File "SystemConfiguration\tools\Get-ChkdskBootLog.ps1"'
  }
  "Get-SystemPortInventory.ps1" = @{
    ShortName   = "GetSystemPortInventory"
    Audience    = "User"
    Role        = "Diagnostics"
    Category    = "Network Diagnostics"
    Description = "Scans and audits all active local listening TCP/UDP ports and verifies port 9876 availability."
  }
  "Search-Everything.ps1" = @{
    ShortName   = "SearchEverything"
    Audience    = "User"
    Role        = "Utility"
    Category    = "File Search"
    Description = "CLI search interface utilizing Voidtools Everything command line utility (es.exe)."
  }
  "Register-LcmDesktopDaemon.ps1" = @{
    ShortName   = "RegisterDaemon"
    Audience    = "Developer"
    Role        = "Elevation"
    Category    = "Desktop Bridge"
    Description = "Registers the persistent LCM Desktop REST Bridge Daemon in Task Scheduler with automatic startup."
  }
  "Show-LcmDaemon.ps1" = @{
    ShortName   = "ShowDaemon"
    Audience    = "User"
    Role        = "Diagnostics"
    Category    = "Desktop Bridge"
    Description = "Displays live telemetry, runtime status, and log tailing for the LCM Desktop REST Bridge Daemon."
  }
  "Create-LcmTool.ps1" = @{
    ShortName   = "CreateTool"
    Audience    = "Developer"
    Role        = "Utility"
    Category    = "Tool Scaffolding"
    Description = "Scaffolds new LCM PowerShell tools, derives short names, and generates trampolines in LCM_Inventory/Cmd/."
  }
  "Show-LcmControl.ps1" = @{
    ShortName   = "ShowCM"
    Aliases     = @()
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Group       = "LCM"
    Domain      = "LCM"
    Category    = "Configuration Management"
    Description = "Unified LCM Control Hub dashboard and proposal lifecycle manager."
    Example     = 'ShowCM'
  }
  "Show-SuperController.ps1" = @{
    ShortName   = "SuperController"
    Aliases     = @()
    Audience    = "User"
    Role        = "GUI"
    NoExit      = $false
    Group       = "LCM"
    Domain      = "LCM"
    Category    = "Navigation"
    Description = "Workspace AI Super-Controller unified navigation dispatcher for ToolsExplorer and ShowCM."
    Example     = 'SuperController'
  }
}

# ------------------------------------------------------------------------------
# 2. Authoritative Tool Catalog Baseline (tools.db, CRP-358)
# ------------------------------------------------------------------------------
$authoritativeCatalog = @{}
$authoritativeByPath = @{}  # CRP-343 (2026-11-19): metadata is inherited by path; a name match counts only for a moved file
if (-not [string]::IsNullOrWhiteSpace($catalogStoreLabel)) {
  try {
    $existingCatalogList = @(Get-LcmToolStoreDocument -Store catalog)
    foreach ($entry in $existingCatalogList) {
      if (-not [string]::IsNullOrWhiteSpace($entry.Name)) {
        if ($entry.PSObject.Properties['RelativePath'] -and -not [string]::IsNullOrWhiteSpace($entry.RelativePath)) {
          $authoritativeByPath[$entry.RelativePath.Replace('/', '\').ToLowerInvariant()] = $entry
        }
        $authoritativeCatalog[$entry.Name] = $entry
        $stem = [System.IO.Path]::GetFileNameWithoutExtension($entry.Name)
        if (-not $authoritativeCatalog.ContainsKey($stem)) {
          $authoritativeCatalog[$stem] = $entry
        }
      }
    }
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Loaded authoritative catalog baseline ($($existingCatalogList.Count) tools) from $catalogStoreLabel" -Level INFO
  } catch {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Warning: Failed to parse authoritative catalog from $catalogStoreLabel : $_" -Level WARN
  }
}

# Merge persistent runtime overrides from LCM_Inventory\config\tool_catalog_overrides.json
$overridesFile = Join-Path $configDir 'tool_catalog_overrides.json'
$operatorAudience = @{}  # CRP-428
if (Test-Path -LiteralPath $overridesFile) {
  try {
    $dynOverrides = Get-Content -LiteralPath $overridesFile -Raw -Encoding UTF8 | ConvertFrom-Json
    foreach ($prop in $dynOverrides.PSObject.Properties) {
      $tName = $prop.Name
      $tVal = $prop.Value
      if (-not $metadataOverrides.ContainsKey($tName)) {
        $metadataOverrides[$tName] = @{}
      }
      foreach ($p in $tVal.PSObject.Properties) {
        $metadataOverrides[$tName][$p.Name] = $p.Value
        if ($p.Name -eq 'Audience') { $operatorAudience[$tName] = $true }
      }
    }
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Loaded dynamic runtime overrides from $overridesFile" -Level DEBUG
  } catch {}
}

# ------------------------------------------------------------------------------
# 3. Helper Functions: Taxonomy Short-Name Derivation & AST Dependency Parsing
# ------------------------------------------------------------------------------
function Resolve-LcmToolAudience {
  # CRP-428 (assignment rules, operator 2026-12-30): one stored audience. A declared User or Internal stays; an
  # operator edit is final; only a Developer value is reassigned by these rules.
  param([string]$Audience, [string]$RelativePath, [string]$FileName, [string]$Role, [bool]$OperatorEdit)

  # CRP-515: TestSupport (under Internal) = check programs that gates and completion run, assigned by who runs them
  $gateChecks = @('Test-GeneralReadiness.ps1', 'Test-RepoReadiness.ps1', 'Test-ReviewCommitGate.ps1', 'Test-Guardrail.ps1',
    'Test-LCMIncrementalGovernance.ps1', 'Test-LcmDeterministicGate.ps1', 'Test-LcmGitRootPaths.py', 'Test-LcmStrategyConsistency.ps1')
  if (-not $OperatorEdit -and $Audience -in 'Developer', 'Internal' -and $FileName -in $gateChecks) { return 'TestSupport' }
  if ($OperatorEdit -or $Audience -ne 'Developer') { return $Audience }
  if ($FileName -in @('Invoke-LCM_GoodMorning.ps1', 'Invoke-LCM_GoodNight.ps1', 'Invoke-LCM_Push.ps1', 'Make-Admin.ps1', 'do.exe', 'do.cmd', 'VolumeInventory.ps1')) { return 'User' }
  if ($FileName -in @('Repair-NodeNpm.ps1', 'Install-MermaidCli.ps1', 'Repair-ExternalToolPaths.ps1')) { return 'Internal' }
  $repository = ($RelativePath -split '[\\/]')[0]
  if ($repository -in @('LCM_Inventory', 'LCM_Supervision', 'LCM_Supervision_Inventory')) { return 'Internal' }
  if ($repository -eq 'SystemConfiguration' -and $Role -eq 'Internal') { return 'Internal' }
  return $Audience
}

function ConvertTo-LcmAdminLevel {
  # CRP-427: tools.admin 1 = eligible for elevation, 0 = not; anything else is 0.
  param($Value)
  if ($Value -is [bool]) { return [int]$Value }
  if ($null -ne $Value -and [string]$Value -eq '1') { return 1 }
  return 0
}

function Get-LcmToolShortName {
  param(
    [string]$FileName,
    [string]$BaseStem,
    [string]$Domain,
    [hashtable]$Meta
  )

  if ($Meta -and $Meta.ContainsKey('ShortName') -and -not [string]::IsNullOrWhiteSpace($Meta.ShortName)) {
    return $Meta.ShortName
  }

  $clean = $BaseStem
  # Strip legacy numbering e.g. @20-, @00-, 00-, $21-, --_$21-
  $clean = $clean -replace '^(--_)?(@|\$)?\d+[-_]?', ''
  $clean = $clean -replace '^\$\d+[-_]?', ''
  $clean = $clean -replace '^@\d+[-_]?', ''
  $clean = $clean -replace '^\d+[-_]?', ''
  $clean = $clean -replace '^\$', ''

  # Creators: Create<Noun>
  if ($clean -match '^(Create)[-_]?(.*)$') {
    $noun = ($Matches[2] -replace '[-_]', '')
    return "Create$noun"
  }
  # Setters: Set<Noun>
  if ($clean -match '^(Set)[-_]?(.*)$') {
    $noun = ($Matches[2] -replace '[-_]', '')
    return "Set$noun"
  }
  # Showers: Show<Noun>
  if ($clean -match '^(Show)[-_]?(.*)$') {
    $noun = ($Matches[2] -replace '[-_]', '')
    return "Show$noun"
  }
  # Getters: Get<Noun>
  if ($clean -match '^(Get)[-_]?(.*)$') {
    $noun = ($Matches[2] -replace '[-_]', '')
    return "Get$noun"
  }
  # Action Runners (Invoke- -> stripped, Test/Repair/Restore/Kill/Convert/Build/etc. -> ActionNoun)
  if ($clean -match '^(Invoke)[-_]?(.*)$') {
    $noun = ($Matches[2] -replace '[-_]', '')
    return $noun
  }
  if ($clean -match '^(Test|Diagnose|Repair|Restore|Kill|Convert|Build|Find|Fix|Initialize|Install|Register|Search|Stop|Submit|Toggle|Unlock|Enter|Save|Start|Sync|Update|Export)[-_]?(.*)$') {
    $prefix = $Matches[1]
    $noun = ($Matches[2] -replace '[-_]', '')
    return "$prefix$noun"
  }

  # Python tool special names
  if ($FileName.EndsWith('.py', [System.StringComparison]::OrdinalIgnoreCase)) {
    if ($clean -eq 'run_audit') { return 'HaAudit' }
    if ($clean -eq 'inspect_ha_logs') { return 'HaLogs' }
    if ($clean -eq 'invoke_ha_backup') { return 'HaBackup' }
    if ($clean -eq 'invoke_ha_core_update') { return 'HaCoreUpdate' }
    if ($clean -eq 'list_all_updates') { return 'HaListUpdates' }
    if ($clean -eq 'update_ha_inventory') { return 'HaUpdateInventory' }
  }

  return ($clean -replace '[-_]', '')
}

function Get-LcmToolDependencies {
  param(
    [string]$FilePath
  )
  $deps = [System.Collections.Generic.HashSet[string]]::new()
  if (-not (Test-Path -LiteralPath $FilePath)) { return @() }
  $ownName = [System.IO.Path]::GetFileName($FilePath)

  # 1. Parse header for .DEPENDENCIES
  try {
    $content = Get-Content -LiteralPath $FilePath -Raw -ErrorAction SilentlyContinue
    if ($content -match '(?ms)\.DEPENDENCIES\s*\r?\n(.*?)(?=\r?\n\s*\.[A-Z]+|\r?\n\s*#>)') {
      $depBlock = $Matches[1]
      foreach ($line in ($depBlock -split "\r?\n")) {
        $trimmed = $line.Trim().TrimStart('-', '*', ' ')
        if (-not [string]::IsNullOrWhiteSpace($trimmed)) {
          $deps.Add($trimmed) | Out-Null
        }
      }
    }
    # Parse #Requires statements
    if ($content -match '(?m)^\s*#Requires\s+-Modules?\s+([^\r\n]+)') {
      $modList = $Matches[1].Trim()
      foreach ($m in ($modList -split '[\s,]+')) {
        $mClean = $m.Trim('"', "'")
        if (-not [string]::IsNullOrWhiteSpace($mClean)) { $deps.Add("Module: $mClean") | Out-Null }
      }
    }
  } catch {}

  # 2. Extract referenced script files (*.ps1, *.psm1, *.py, *.cmd, *.bat) from strings
  try {
    if ($content) {
      $scriptMatches = [regex]::Matches($content, '[\''\""]([a-zA-Z0-9_\-\@\\\/]+\.(?:ps1|psm1|py|cmd|bat))[\''\""]')
      foreach ($sm in $scriptMatches) {
        $foundFn = [System.IO.Path]::GetFileName($sm.Groups[1].Value)
        if ($foundFn -and $foundFn -ne $ownName) {
          $deps.Add($foundFn) | Out-Null
        }
      }
      # Extract notable system/utility executables (e.g. PsExec.exe, BCompare.exe, Everything.exe)
      $exeMatches = [regex]::Matches($content, '(?i)(PsExec(?:\.exe)?|BCompare(?:\.exe)?|Everything(?:\.exe)?|es\.exe|git\.exe)')
      foreach ($em in $exeMatches) {
        $deps.Add($em.Groups[1].Value) | Out-Null
      }
    }
  } catch {}

  # 3. AST parsing for PowerShell scripts
  if ($FilePath.EndsWith('.ps1', [System.StringComparison]::OrdinalIgnoreCase) -or $FilePath.EndsWith('.psm1', [System.StringComparison]::OrdinalIgnoreCase)) {
    try {
      $tokens = $null
      $errors = $null
      $ast = [System.Management.Automation.Language.Parser]::ParseFile($FilePath, [ref]$tokens, [ref]$errors)
      $cmdAsts = $ast.FindAll({ $args[0] -is [System.Management.Automation.Language.CommandAst] }, $true)
      $commonSwitches = @('SilentlyContinue', 'Stop', 'Continue', 'Inquire', 'Ignore', 'Suspend', 'Force', 'Verbose', 'Debug')
      foreach ($cmd in $cmdAsts) {
        $cmdName = $cmd.GetCommandName()
        if ($cmdName -eq 'Import-Module') {
          $elements = $cmd.CommandElements
          for ($i = 1; $i -lt $elements.Count; $i++) {
            $elText = $elements[$i].Extent.Text.Trim('"', "'")
            if ($elText -notlike '-*' -and $elText -notlike '$*' -and $commonSwitches -notcontains $elText) {
              $deps.Add("Module: $elText") | Out-Null
              break
            }
          }
        }
      }
    } catch {}
  }
  return @($deps)
}

# ------------------------------------------------------------------------------
# 4. Scan Locations
# ------------------------------------------------------------------------------
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmToolScanLocations.psm1')
# CRP-366: Python launchers name the registered interpreter (RULE-PY-010).
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmRuntimeAtoms.psm1') -Force
try {
  $script:LcmPythonExe = Get-LcmRuntimePath -Key 'python'
} catch {
  Write-Warning ('CRP-366: {0} Python launchers keep python on PATH.' -f $_.Exception.Message)
  $script:LcmPythonExe = 'python'
}
$scanDefinitions = @(Get-LcmToolScanLocations)

$toolsList = [System.Collections.Generic.List[PSCustomObject]]::new()
$processedPaths = [System.Collections.Generic.HashSet[string]]::new()
$usedShortNames = [System.Collections.Generic.Dictionary[string, string]]::new([System.StringComparer]::OrdinalIgnoreCase)
$execStatus = "COMPLETED"
$createdCmdCount = 0
$purgedCount = 0

try {
  foreach ($sd in $scanDefinitions) {
    $targetDir = Join-Path $workspaceRoot $sd.Path
    if (-not (Test-Path $targetDir)) { continue }

    $files = @(Get-ChildItem -Path $targetDir -Filter $sd.Filter -File -ErrorAction SilentlyContinue)
    foreach ($f in $files) {
      if ($sd.ContainsKey('Exclude') -and $f.Name -in $sd.Exclude) { continue }
      if ($f.FullName.Contains("\scratch\") -or $f.FullName.Contains("\.venv\") -or $f.FullName.Contains("\__pycache__\") -or $f.FullName.Contains("\LCM_Inventory\Cmd\") -or $f.FullName.Contains("\LCM_Inventory\DoT\")) {
        continue
      }

      # Canonical target resolution for deduplication
      $targetCanonical = $f.FullName
      if ($f.LinkType -eq 'SymbolicLink' -or $f.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint)) {
        try {
          $resolved = [System.IO.File]::ResolveLinkTarget($f.FullName, $true)
          if ($resolved) {
            $targetCanonical = $resolved.FullName
          }
        } catch {}
      }

      $nameAndTargetKey = ($f.Name + "::" + $targetCanonical).ToLowerInvariant()
      if ($processedPaths.Contains($nameAndTargetKey)) {
        continue
      }
      $processedPaths.Add($nameAndTargetKey) | Out-Null

      $fileName = $f.Name
      $ext = $f.Extension.ToLowerInvariant()
      $lang = if ($ext -eq '.ps1') { 'PowerShell' } elseif ($ext -eq '.py') { 'Python' } elseif ($ext -in @('.cmd', '.bat')) { 'Batch' } elseif ($ext -eq '.exe') { 'Executable' } elseif ($ext -eq '.reg') { 'Registry' } elseif ($ext -eq '.lnk') { 'Shortcut' } elseif ($ext -eq '.txt') { 'Instruction' } elseif ($ext -eq '.ahk') { 'AutoHotkey' } else { 'Script' }

      $relPath = $f.FullName.Substring($workspaceRoot.Length).TrimStart('\', '/')
      $baseStem = [System.IO.Path]::GetFileNameWithoutExtension($fileName)

      # Resolve metadata from authoritative catalog or derive defaults
      $existing = $null
      $pathKey = $relPath.Replace('/', '\').ToLowerInvariant()
      if ($authoritativeByPath.ContainsKey($pathKey)) {
        $existing = $authoritativeByPath[$pathKey]
      } elseif ($authoritativeCatalog.ContainsKey($fileName)) {
        $existing = $authoritativeCatalog[$fileName]
      } elseif ($authoritativeCatalog.ContainsKey("$baseStem.ps1")) {
        $existing = $authoritativeCatalog["$baseStem.ps1"]
      } elseif ($authoritativeCatalog.ContainsKey("$baseStem.cmd")) {
        $existing = $authoritativeCatalog["$baseStem.cmd"]
      } elseif ($authoritativeCatalog.ContainsKey("$baseStem.py")) {
        $existing = $authoritativeCatalog["$baseStem.py"]
      } elseif ($authoritativeCatalog.ContainsKey($baseStem)) {
        $existing = $authoritativeCatalog[$baseStem]
      }
      # A name-only match belongs to another file unless that file no longer exists at its recorded path (moved file)
      if ($existing -and -not $authoritativeByPath.ContainsKey($pathKey) -and $existing.PSObject.Properties['RelativePath'] -and -not [string]::IsNullOrWhiteSpace($existing.RelativePath)) {
        if (Test-Path -LiteralPath (Join-Path $workspaceRoot $existing.RelativePath)) { $existing = $null }
      }

      $meta = @{}
      if ($existing) {
        if ($existing.PSObject.Properties['ShortName'] -and -not [string]::IsNullOrWhiteSpace($existing.ShortName)) { $meta['ShortName'] = $existing.ShortName }
        if ($existing.PSObject.Properties['Aliases'] -and $null -ne $existing.Aliases) { $meta['Aliases'] = @($existing.Aliases) }
        if ($existing.PSObject.Properties['Audience'] -and -not [string]::IsNullOrWhiteSpace($existing.Audience)) { $meta['Audience'] = $existing.Audience }
        if ($existing.PSObject.Properties['Role'] -and -not [string]::IsNullOrWhiteSpace($existing.Role)) { $meta['Role'] = $existing.Role }
        if ($existing.PSObject.Properties['Category'] -and -not [string]::IsNullOrWhiteSpace($existing.Category)) { $meta['Category'] = $existing.Category }
        if ($existing.PSObject.Properties['Description'] -and -not [string]::IsNullOrWhiteSpace($existing.Description)) { $meta['Description'] = $existing.Description }
        if ($existing.PSObject.Properties['Example'] -and -not [string]::IsNullOrWhiteSpace($existing.Example)) { $meta['Example'] = $existing.Example }
        if ($existing.PSObject.Properties['Group'] -and -not [string]::IsNullOrWhiteSpace($existing.Group)) { $meta['Group'] = $existing.Group }
        if ($existing.PSObject.Properties['Domain'] -and -not [string]::IsNullOrWhiteSpace($existing.Domain)) { $meta['Domain'] = $existing.Domain }
        if ($null -ne $existing.PSObject.Properties['Admin']) { $meta['Admin'] = ConvertTo-LcmAdminLevel $existing.Admin }  # CRP-343
        if ($existing.PSObject.Properties['AllowedAtoms'] -and $null -ne $existing.AllowedAtoms) { $meta['AllowedAtoms'] = @($existing.AllowedAtoms) }
        if ($null -ne $existing.PSObject.Properties['NoExit']) { $meta['NoExit'] = [bool]$existing.NoExit }
      } else {
        $meta['Audience'] = "Developer"
        $meta['Role'] = "Utility"
        $meta['Category'] = "Utility"
        $meta['Description'] = "$baseStem execution tool."
      }

      # Apply metadata overrides if defined for this file, relative path, or base stem
      $overrideKey = $null
      $normRel = if ($relPath) { $relPath.Replace('/', '\') } else { '' }
      $normRelFwd = if ($relPath) { $relPath.Replace('\', '/') } else { '' }

      if ($normRel -and $metadataOverrides.ContainsKey($normRel)) {
        $overrideKey = $normRel
      } elseif ($normRelFwd -and $metadataOverrides.ContainsKey($normRelFwd)) {
        $overrideKey = $normRelFwd
      } elseif ($metadataOverrides.ContainsKey($fileName)) {
        $overrideKey = $fileName
      } elseif ($metadataOverrides.ContainsKey("$baseStem.ps1")) {
        $overrideKey = "$baseStem.ps1"
      } elseif ($metadataOverrides.ContainsKey($baseStem)) {
        $overrideKey = $baseStem
      }
      if ($overrideKey) {
        foreach ($k in $metadataOverrides[$overrideKey].Keys) {
          $meta[$k] = $metadataOverrides[$overrideKey][$k]
        }
      }

      # Determine Short-Name per taxonomy & enforce uniqueness
      $rawShortName = Get-LcmToolShortName -FileName $fileName -BaseStem $baseStem -Domain $sd.Domain -Meta $meta
      $finalShortName = $rawShortName
      if ($usedShortNames.ContainsKey($finalShortName)) {
        # Check if identical target
        $existingPath = $usedShortNames[$finalShortName]
        if ($existingPath.ToLowerInvariant() -ne $targetCanonical.ToLowerInvariant()) {
          if ($sd.Domain -like '*HaSSD06*' -and $fileName -eq 'Test-RepoReadiness.ps1') {
            $finalShortName = "TestHaRepoReady"
          } else {
            $prefix = ($sd.Domain -replace '[^a-zA-Z0-9]', '')
            $cleanBase = $rawShortName -replace "^($prefix)+", ""
            $finalShortName = "$prefix$cleanBase"
          }
          # CRP-343 (2026-11-19): the disambiguated name must itself be free (repository prefix, then a counter)
          if ($usedShortNames.ContainsKey($finalShortName) -and $usedShortNames[$finalShortName].ToLowerInvariant() -ne $targetCanonical.ToLowerInvariant()) {
            $repoPrefix = (($relPath -split '[\\/]')[0] -replace '[^a-zA-Z0-9]', '')
            $repoBase = $repoPrefix + ($baseStem -replace '[^a-zA-Z0-9]', '')
            $candidate = $repoBase
            $counter = 2
            while ($usedShortNames.ContainsKey($candidate) -and $usedShortNames[$candidate].ToLowerInvariant() -ne $targetCanonical.ToLowerInvariant()) {
              $candidate = $repoBase + $counter
              $counter++
            }
            $finalShortName = $candidate
          }
          Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Disambiguated ShortName collision for $fileName -> $finalShortName" -Level WARN
        }
      }
      if (-not $usedShortNames.ContainsKey($finalShortName)) {
        $usedShortNames.Add($finalShortName, $targetCanonical)
      }

      $rawRoleVal = if ($meta.ContainsKey('Role')) { $meta.Role } else { 'Utility' }
      $roleVal = switch ($rawRoleVal) {
        'SystemInvariants'     { 'Invariants' }
        'SystemCustomization'  { 'Customization' }
        'SystemRepair'         { 'Repair' }
        'SystemDiagnostics'    { 'Diagnostics' }
        'SubsystemDiagnostics' { 'Diagnostics' }
        'SystemSecurity'       { 'Security' }
        'InventoryTelemetry'   { 'Telemetry' }
        'SubsystemTelemetry'   { 'Telemetry' }
        'InventoryAudit'       { 'Audit' }
        'SubsystemAudit'       { 'Audit' }
        'InventoryQuery'       { 'Query' }
        'SubsystemRecovery'    { 'Recovery' }
        'SubsystemAuth'        { 'Auth' }
        'SubsystemUpdate'      { 'Update' }
        'SubsystemUpdateGate'  { 'QualityGate' }
        'DesktopGUI'           { 'GUI' }
        'SubsystemGUI'         { 'GUI' }
        'ToolDiscovery'        { 'ToolManagement' }
        default                { $rawRoleVal }
      }
      $audVal  = if ($meta.ContainsKey('Audience')) { $meta.Audience } else { 'Developer' }
      $operatorEdit = [bool]($overrideKey -and $operatorAudience.ContainsKey($overrideKey))
      $audVal = Resolve-LcmToolAudience -Audience $audVal -RelativePath $relPath -FileName $fileName -Role $roleVal -OperatorEdit $operatorEdit
      $catVal  = if ($meta.ContainsKey('Category')) { $meta.Category } else { 'Utility' }
      $descVal = if ($meta.ContainsKey('Description')) { $meta.Description } else { "$baseStem execution tool." }

      # CRP-427: the stored value (or an operator edit) is kept; a new tool starts as no
      $adminLevel = if ($meta.ContainsKey('Admin')) { ConvertTo-LcmAdminLevel $meta.Admin } else { 0 }

      # Compute accurate environment-specific Example command (preferring ShortName)
      $exampleCmd = if ($meta.ContainsKey('Example') -and -not [string]::IsNullOrWhiteSpace($meta.Example) -and $meta.Example -notlike '*tools\*') {
        $meta.Example
      } elseif (-not [string]::IsNullOrWhiteSpace($finalShortName)) {
        $finalShortName
      } elseif ($lang -eq 'Python') {
        "`"$script:LcmPythonExe`" `"$relPath`""
      } elseif ($lang -eq 'Batch') {
        "cmd /c `"$relPath`""
      } elseif ($lang -eq 'Executable') {
        "`"$relPath`""
      } else {
        "pwsh -File `"$relPath`""
      }

      # Extract Explicit Parameters
      $paramsList = @()
      $ignoredParams = @('Help', 'h', '?', 'LogFile', 'Verbose', 'Debug', 'ErrorAction', 'WarningAction', 'InformationAction', 'ErrorVariable', 'WarningVariable', 'InformationVariable', 'OutVariable', 'OutBuffer', 'PipelineVariable', 'WhatIf', 'Confirm', 'NoLaunch')
      if ($ext -in @('.ps1', '.psm1')) {
        try {
          $tokens = $null
          $errors = $null
          $fileContent = Get-Content -LiteralPath $targetCanonical -Raw -ErrorAction SilentlyContinue
          $ast = [System.Management.Automation.Language.Parser]::ParseFile($targetCanonical, [ref]$tokens, [ref]$errors)
          if ($ast.ParamBlock -and $ast.ParamBlock.Parameters) {
            foreach ($p in $ast.ParamBlock.Parameters) {
              $pName = $p.Name.VariablePath.UserPath
              if ($ignoredParams -contains $pName) { continue }
              $pType = if ($p.StaticType) { $p.StaticType.Name } else { "String" }
              $isMandatory = $false
              foreach ($attr in $p.Attributes) {
                if ($attr.TypeName.Name -eq 'Parameter') {
                  if ($attr.Extent.Text -match 'Mandatory\s*=\s*\$true' -or $attr.Extent.Text -match 'Mandatory\b(?!\s*=\s*\$false)') {
                    $isMandatory = $true
                  }
                }
              }
              $pDefault = if ($p.DefaultValue) { $p.DefaultValue.Extent.Text.Trim('"', "'") } else { "" }
              
              # Extract parameter description: prefer HelpMessage attribute, fallback to .PARAMETER docblock
              $pDesc = ""
              foreach ($attr in $p.Attributes) {
                if ($attr.TypeName.Name -eq 'Parameter') {
                  if ($attr.NamedArguments) {
                    foreach ($arg in $attr.NamedArguments) {
                      if ($arg.ArgumentName -eq 'HelpMessage' -and $arg.Argument) {
                        $pDesc = $arg.Argument.Extent.Text.Trim('"', "'")
                      }
                    }
                  }
                }
              }
              if ([string]::IsNullOrWhiteSpace($pDesc) -and $fileContent -match "(?ms)\.PARAMETER\s+$pName\s*\r?\n\s*(.*?)(?=\r?\n\s*\.[A-Z]+|\r?\n\s*#>)") {
                $pDesc = ($Matches[1].Trim() -replace '\s+', ' ')
              }

              $paramsList += [PSCustomObject]@{
                Name        = $pName
                Type        = $pType
                Mandatory   = $isMandatory
                Default     = $pDefault
                Description = $pDesc
              }
            }
          }
        } catch {}
      }

      # Extract Dependencies
      $depsList = Get-LcmToolDependencies -FilePath $targetCanonical

      # NoExit heuristic
      $noExitRequired = $true
      if ($meta.ContainsKey('NoExit')) {
        $noExitRequired = [bool]$meta.NoExit
      } else {
        if ($baseStem -in @('Show-ToolsExplorer', 'ToolsExplorer', 'Show-Tools', 'ShowTools', 'Show-ToolIndex', 'Show-HaInventory', 'ShowHaInventory', 'Show-HaInventoryApp', 'Build-HaInventoryViewer', 'Update-ToolCatalog', 'Sync-ToolSymlinks', 'Show-WorkspaceInventoryApp', 'Show-LCM_InventoryApp', 'Update-HaInventory') -or
            $roleVal -in @('DesktopGUI', 'SubsystemGUI', 'GUI') -or
            ($roleVal -in @('QualityGate', 'InventoryTelemetry', 'SubsystemTelemetry', 'ReviewCommit') -and $adminLevel -ne 1 -and $audVal -eq 'Developer')) {
          $noExitRequired = $false
        }
      }

      $toolEntry = [PSCustomObject]@{
        Name        = $fileName
        ShortName   = $finalShortName
        Aliases     = if ($meta.ContainsKey('Aliases')) { @($meta.Aliases) } else { @() }
        Role        = $roleVal
        Audience    = $audVal
        Admin       = $adminLevel
      AllowedAtoms = if ($meta.ContainsKey('AllowedAtoms')) { ,[string[]]@($meta.AllowedAtoms) } else { $null }  # keep an array for one atom
        NoExit      = $noExitRequired
        Group       = if ($meta.ContainsKey('Group')) { $meta.Group } elseif ($meta.ContainsKey('Subsystem')) { $meta.Subsystem } elseif ($meta.ContainsKey('Domain')) { $meta.Domain } else { $sd.Group }
        Domain      = if ($meta.ContainsKey('Domain')) { $meta.Domain } elseif ($meta.ContainsKey('Subsystem')) { $meta.Subsystem } elseif ($meta.ContainsKey('Group')) { $meta.Group } else { $sd.Domain }
        Type        = $lang
        Category    = $catVal
        Description = $descVal
        Example     = $exampleCmd
        RelativePath= $relPath
        Parameters  = $paramsList
        Dependencies= $depsList
        IntentElevated = if ($meta.ContainsKey('IntentElevated')) { [bool]$meta.IntentElevated } else { $null }  # CRP-345: declared atom elevation
      }

      $toolsList.Add($toolEntry)
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Scanned: $fileName [ShortName: $finalShortName] ($roleVal - $($audVal) - Admin: $adminLevel - NoExit: $noExitRequired)" -Level DEBUG
    }
  }

  # BUG-391: hand-written gateways are rows of type Gateway; no scan finds them, so they are carried over
  $gateways = @(@(Get-LcmToolStoreDocument -Store catalog) | Where-Object { $_.Type -eq 'Gateway' -and
      (Test-Path -LiteralPath (Join-Path $workspaceRoot $_.RelativePath)) })
  foreach ($gateway in $gateways) {
    # CRP-428: carried-over rows follow the same audience rules
    $gateway.Audience = Resolve-LcmToolAudience -Audience $gateway.Audience -RelativePath $gateway.RelativePath -FileName (Split-Path $gateway.RelativePath -Leaf) -Role $gateway.Role -OperatorEdit $false
    $toolsList.Add($gateway)
  }

  # Sort tools: Group, Audience (User first), Role, ShortName ascending
  $sortedTools = @($toolsList | Sort-Object Group, @{Expression={if ($_.Audience -eq 'User') { 0 } else { 1 }}}, Role, ShortName)

  # Write the catalog into tools.db (CRP-358; same document shape as the retired JSON file)
  $utf8NoBom = [System.Text.UTF8Encoding]::new($false)
  $jsonContent = ConvertTo-Json -InputObject @($sortedTools) -Depth 5
  Save-LcmToolStoreDocument -Store catalog -Document $jsonContent
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Persisted canonical catalog: $catalogStoreLabel (tools)" -Level ACTION

  # ----------------------------------------------------------------------------
  # 5. Generate Short-Name Command Trampolines in LCM_Inventory/Cmd/
  # ----------------------------------------------------------------------------
  $createdCmdCount = 0
  $preservedCmdCount = 0
  $generatedLauncherMarker = ':: Generated by Update-ToolCatalog'
  $distinctShortNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)

  $gatewayNames = @($gateways | ForEach-Object { [System.IO.Path]::GetFileName($_.RelativePath) })
  foreach ($gatewayName in $gatewayNames) { $null = $distinctShortNames.Add([System.IO.Path]::GetFileNameWithoutExtension($gatewayName)) }

  foreach ($t in $sortedTools) {
    if ($t.Type -eq 'Gateway') { continue }
    if ($t.Type -eq 'AutoHotkey') { continue }  # CRP-345: AHK atoms run only through Invoke-LcmAhkAtom
    if ($t.Role -eq 'Internal') { continue }  # CRP-392: internal helpers are listed, without launcher
    if ($t.Type -eq 'Instruction') { continue }  # BUG-391: manual instructions are listed, never launched
    $namesToGenerate = [System.Collections.Generic.List[string]]::new()
    if (-not [string]::IsNullOrWhiteSpace($t.ShortName)) {
      $namesToGenerate.Add($t.ShortName.Trim())
    }
    if ($null -ne $t.Aliases) {
      foreach ($a in @($t.Aliases)) {
        if (-not [string]::IsNullOrWhiteSpace($a)) {
          foreach ($subA in ($a -split '[,;]')) {
            $trimmed = $subA.Trim()
            if (-not [string]::IsNullOrWhiteSpace($trimmed)) {
              $namesToGenerate.Add($trimmed)
            }
          }
        }
      }
    }

    foreach ($sn in $namesToGenerate) {
      if ([string]::IsNullOrWhiteSpace($sn)) { continue }
      if ($distinctShortNames.Contains($sn)) { continue }
      $distinctShortNames.Add($sn) | Out-Null

      $targetCmdPath = Join-Path $cmdDir "$sn.cmd"
      if (Test-Path -LiteralPath $targetCmdPath) {
        $existingContent = [System.IO.File]::ReadAllText($targetCmdPath)
        $isManaged = $existingContent.Contains($generatedLauncherMarker) -or $existingContent.Contains('Git_Root') -or $existingContent.Contains('GitRoot')
        if (-not $isManaged) {
          $preservedCmdCount++
          Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Preserved unmanaged launcher: $($targetCmdPath)" -Level INFO
          continue
        }
      }
      
      # Format target relative path anchored to trampoline location (%~dp0..\..)
      $relPathBackslash = $t.RelativePath.Replace('/', '\')
      $targetRef = "%~dp0..\..\$relPathBackslash"
      # BUG-388 (operator 2026-11-20): trampolines hold no logic that needs debugging; never -NoExit (the NoExit
      # catalog field is kept as metadata).
      $noExitFlag = ''

      $cleanGoal = if (-not [string]::IsNullOrWhiteSpace($t.Description)) {
        ($t.Description -split "`r?`n")[0].Trim()
      } elseif (-not [string]::IsNullOrWhiteSpace($t.Name)) {
        $t.Name.Trim()
      } else {
        $sn
      }
      $cleanGoal = $cleanGoal.Replace('^', '^^').Replace('&', '^&').Replace('|', '^|').Replace('<', '^<').Replace('>', '^>').Replace('%', '%%')
      $commentBanner = "echo # [LCM Launcher] %~nx0 - Goal: $cleanGoal`r`n"

      # BUG-421: the elevation branch dispatches the tool itself (the elevated atom the daemon grants, CRP-343),
      # never this trampoline: a dispatched trampoline ran non-elevated and dispatched itself again in an endless
      # loop. The tool path is quoted with \" (do.exe argument parsing), since tool paths may contain spaces.
      $atomLaunch = switch ($t.Type) {
        'Python' { $script:LcmPythonExe + ' \"%~dp0..\..\' + $relPathBackslash + '\" %*' }
        'Batch' { '\"%~dp0..\..\' + $relPathBackslash + '\" %*' }
        'Executable' { '\"%~dp0..\..\' + $relPathBackslash + '\" %*' }
        default { 'pwsh.exe -NoProfile -ExecutionPolicy Bypass -File \"%~dp0..\..\' + $relPathBackslash + '\" %*' }
      }
      # The branch sits after the body as a label: an exit code set inside a parenthesized block or kept through
      # goto :eof is lost under cmd /c; exit /b %errorlevel% outside a block keeps it (tested 2026-12-21).
      # CRP-427: the launcher elevates only a tool that is eligible and lists its own action
      # BUG-391: a registry file or shortcut is opened by Windows, which asks for rights itself
      $isAdminLauncher = $t.Type -notin @('Registry', 'Shortcut') -and (Test-LcmToolOwnElevation -Tool $t)
      $elevationCheck = if ($isAdminLauncher) { "net session >nul 2>&1`r`nif %errorlevel% neq 0 goto :lcm_elevate`r`n" } else { "" }
      $elevationTail = if ($isAdminLauncher) {
        "exit /b %errorlevel%`r`n:lcm_elevate`r`ncall `"%~dp0do.cmd`" -elevated -noexit -command `"$atomLaunch`"`r`nexit /b %errorlevel%`r`n"
      } else { "" }

      $cmdBody = if ($sn -eq 'do') {
        "@echo off`r`n`"%~dp0do.exe`" %*`r`n"
      } elseif ($sn -eq 'run') {
        "@echo off`r`nrem ==============================================================================`r`nrem  LCM UNIVERSAL COMMAND GATEWAY (run do / run progress / run action)`r`nrem ==============================================================================`r`nsetlocal`r`npwsh.exe -NoProfile -ExecutionPolicy Bypass -File `"%~dp0..\tools\Invoke-LcmAction.ps1`" %*`r`nexit /b %ERRORLEVEL%`r`n"
      } elseif ($t.Type -eq 'Python') {
        "@echo off`r`n$generatedLauncherMarker`r`n${elevationCheck}${commentBanner}setlocal`r`n`"$script:LcmPythonExe`" `"$targetRef`" %*`r`nendlocal`r`nexit /b %errorlevel%`r`n${elevationTail}"
      } elseif ($t.Type -eq 'Batch') {
        "@echo off`r`n$generatedLauncherMarker`r`n${elevationCheck}${commentBanner}call `"$targetRef`" %*`r`n${elevationTail}"
      } elseif ($t.Type -eq 'Registry') {
        "@echo off`r`n$generatedLauncherMarker`r`n${commentBanner}regedit.exe `"$targetRef`"`r`n"
      } elseif ($t.Type -eq 'Shortcut') {
        "@echo off`r`n$generatedLauncherMarker`r`n${commentBanner}start `"`" `"$targetRef`" %*`r`n"
      } elseif ($t.Type -eq 'Executable') {
        "@echo off`r`n$generatedLauncherMarker`r`n${elevationCheck}${commentBanner}`"$targetRef`" %*`r`n${elevationTail}"
      } else {
        "@echo off`r`n$generatedLauncherMarker`r`n${elevationCheck}${commentBanner}pwsh.exe $noExitFlag-NoProfile -ExecutionPolicy Bypass -File `"$targetRef`" %*`r`n${elevationTail}"
      }

      [System.IO.File]::WriteAllText($targetCmdPath, $cmdBody, [System.Text.Encoding]::ASCII)
      $createdCmdCount++
    }
  }
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Generated $createdCmdCount short-name .cmd launchers in $cmdDir" -Level ACTION
  if ($preservedCmdCount -gt 0) {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Preserved $preservedCmdCount unmanaged .cmd launchers in $cmdDir" -Level INFO
  }

  # Purge only generator-owned orphaned .cmd files in LCM_Inventory/Cmd/
  $purgedCmdCount = 0
  $existingCmds = @(Get-ChildItem -Path $cmdDir -Filter "*.cmd" -File | Where-Object {
      [System.IO.File]::ReadAllText($_.FullName).Contains($generatedLauncherMarker)
    })
  foreach ($cf in $existingCmds) {
    $baseName = [System.IO.Path]::GetFileNameWithoutExtension($cf.Name)
    if (-not $distinctShortNames.Contains($baseName)) {
      try {
        Remove-Item -LiteralPath $cf.FullName -Force
        $purgedCmdCount++
        Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Purged orphaned launcher: $($cf.Name)" -Level DEBUG
      } catch {}
    }
  }
  if ($purgedCmdCount -gt 0) {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Purged $purgedCmdCount orphaned .cmd launchers from $cmdDir" -Level ACTION
  }

  # BUG-391: every run reports targets that do not exist and launchers the generator does not own
  Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmDotIntegrity.psm1')
  $integrity = Get-LcmDotIntegrity -DotDirectory $cmdDir -Marker $generatedLauncherMarker -Gateway $gatewayNames
  foreach ($item in $integrity.Dangling) { Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "DoT dangling target: $item" -Level WARN }
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "DoT integrity: $($integrity.Dangling.Count) dangling, $($integrity.Unowned.Count) unowned" -Level INFO

  # ----------------------------------------------------------------------------
  # 6. Purge Legacy Long .cmd Companion Files from tools/ Root
  # ----------------------------------------------------------------------------
  $purgedCount = 0
  $existingRootCmds = if (Test-Path -LiteralPath $toolsDir -PathType Container) {
    @(Get-ChildItem -LiteralPath $toolsDir -Filter "*.cmd" -File)
  } else {
    @()
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Legacy internal-tools directory is absent; no companion launchers require cleanup." -Level INFO
  }
  foreach ($rc in $existingRootCmds) {
    try {
      Remove-Item -LiteralPath $rc.FullName -Force
      $purgedCount++
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Cleaned redundant root trampoline: $($rc.Name)" -Level DEBUG
    } catch {}
  }
  if ($purgedCount -gt 0) {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Cleaned $purgedCount legacy companion .cmd files from tools/ root." -Level ACTION
  }

  # ----------------------------------------------------------------------------
  # 6.5 Synchronize LCM Tool Intents Ledger (tools.db table tool_intents, CRP-358)
  # ----------------------------------------------------------------------------
  $intentsDict = [ordered]@{}

  # Load existing telemetry metrics to preserve across catalog regenerations (CRP-315)
  $existingMetricsMap = @{}
  if (-not [string]::IsNullOrWhiteSpace($catalogStoreLabel)) {
    try {
      $existingRaw = Get-LcmToolStoreDocument -Store intents
      if ($existingRaw -and $existingRaw.intents) {
        foreach ($prop in $existingRaw.intents.PSObject.Properties) {
          $val = $prop.Value
          $existingMetricsMap[$prop.Name] = @{
            # CRP-343: intent elevation is its own decision (atom level), never derived from tools.admin.
            elevated          = if ($null -ne $val.PSObject.Properties['elevated'] -and $null -ne $val.elevated) { [bool]$val.elevated } else { $null }
            call_count        = if ($null -ne $val.call_count) { [int]$val.call_count } else { 0 }
            last_called_at    = if ($val.last_called_at) { [string]$val.last_called_at } else { $null }
            last_duration_ms  = if ($null -ne $val.last_duration_ms) { [double]$val.last_duration_ms } else { 0.0 }
            total_duration_ms = if ($null -ne $val.total_duration_ms) { [double]$val.total_duration_ms } else { 0.0 }
          }
        }
      }
    } catch {}
  }

  # Primary semantic aliases
  $primaryShortcuts = @{
    "bcr"             = @{ target = "Invoke-MacriumDailyBcrBaseline.ps1"; goal = "Open Beyond Compare 5 review comparing workspace against today daily Macrium baseline" }
    "mount"           = @{ target = "Mount-MacriumDailyBaseline.ps1"; goal = "Mount today daily Macrium backup image as a virtual drive for baseline review" }
    "dismount"        = @{ target = "Dismount-MacriumCurrentBaseline.ps1"; goal = "Dismount currently mounted Macrium virtual drive" }
    "goodmorning"     = @{ target = "Invoke-LCM_GoodMorning.ps1"; goal = "Execute morning workspace synchronization and environment verification" }
    "goodnight"       = @{ target = "Invoke-LCM_GoodNight.ps1"; goal = "Execute evening session archive and memory preservation" }
    "rules"           = @{ target = "Show-Rules.ps1"; goal = "Open LCM Rules and Governance Matrix dashboard" }
    "tools"           = @{ target = "Show-ToolsExplorer.ps1"; goal = "Open LCM Tool Explorer dashboard" }
    "showtools"       = @{ target = "Show-ToolsExplorer.ps1"; goal = "Open LCM Tool Explorer dashboard" }
    "toolintents"     = @{ target = "Show-ToolIntents.ps1"; goal = "Open LCM Tool Intents Explorer" }
    "showtoolintents" = @{ target = "Show-ToolIntents.ps1"; goal = "Open LCM Tool Intents Explorer" }
    "push"            = @{ target = "Invoke-LCM_Push.ps1"; goal = "Push all ahead workspace repositories to remote Git repositories in lockstep" }
    "readiness"       = @{ target = "Show-LCM_Readiness.ps1"; goal = "Open LCM Quality Gate and Subsystem Readiness Rollup dashboard" }
    "controlhub"      = @{ target = "Show-LcmControl.ps1"; goal = "Open Configuration Management Control Hub dashboard" }
    "showcm"          = @{ target = "Show-LcmControl.ps1"; goal = "Open Configuration Management Control Hub dashboard" }
    "hub"             = @{ target = "Show-LcmControl.ps1"; goal = "Open Configuration Management Control Hub dashboard" }
    "run"             = @{ target = "Invoke-LcmAction.ps1"; goal = "Universal command execution gateway (run do, run progress, run action)" }
  }

  foreach ($k in $primaryShortcuts.Keys) {
    $info = $primaryShortcuts[$k]
    $t = $sortedTools | Where-Object { $_.Name -eq $info.target } | Select-Object -First 1
    if ($t) {
      $trampoline = if ($t.ShortName -and (Test-Path (Join-Path $cmdDir "$($t.ShortName).cmd"))) { "$($t.ShortName).cmd" } else { $null }
      $m = if ($existingMetricsMap.ContainsKey($k)) { $existingMetricsMap[$k] } else { $null }
      $intentsDict[$k] = [ordered]@{
        goal              = $info.goal
        executable        = if ($t.Type -eq "Batch") { "cmd.exe /c" } elseif ($t.Type -eq "Python") { $script:LcmPythonExe } else { "pwsh.exe" }
        script            = $t.RelativePath.Replace("\", "/")
        parameters        = [ordered]@{}
        trampoline        = $trampoline
        elevated          = if ($m -and $null -ne $m.elevated) { [bool]$m.elevated } else { $false } # CRP-343: preserved; new intents non-elevated
        group             = $t.Group
        category          = $t.Category
        audience          = $t.Audience
        role              = $t.Role
        call_count        = if ($m) { $m.call_count } else { 0 }
        last_called_at    = if ($m) { $m.last_called_at } else { $null }
        last_duration_ms  = if ($m) { $m.last_duration_ms } else { 0.0 }
        total_duration_ms = if ($m) { $m.total_duration_ms } else { 0.0 }
        is_primary_intent = $true
      }
    }
  }

  foreach ($t in $sortedTools) {
    $stem = [System.IO.Path]::GetFileNameWithoutExtension($t.Name)
    $cleanStem = $stem.ToLowerInvariant()
    $trampoline = if ($t.ShortName -and (Test-Path (Join-Path $cmdDir "$($t.ShortName).cmd"))) { "$($t.ShortName).cmd" } else { $null }

    $params = [ordered]@{}
    if ($t.Parameters) {
      foreach ($p in $t.Parameters) {
        $params["-$($p.Name)"] = if ($p.Mandatory) { "{REQUIRED}" } else { if ($p.Default) { $p.Default } else { "{OPTIONAL}" } }
      }
    }

    $m = if ($existingMetricsMap.ContainsKey($cleanStem)) {
      $existingMetricsMap[$cleanStem]
    } elseif ($t.ShortName -and $existingMetricsMap.ContainsKey($t.ShortName.ToLowerInvariant())) {
      $existingMetricsMap[$t.ShortName.ToLowerInvariant()]
    } else {
      $null
    }

    $entry = [ordered]@{
      goal              = $t.Description
      executable        = if ($t.Type -eq "Batch") { "cmd.exe /c" } elseif ($t.Type -eq "AutoHotkey") { "AutoHotkey64.exe" } elseif ($t.Type -eq "Python") { $script:LcmPythonExe } else { "pwsh.exe" }
      script            = $t.RelativePath.Replace("\", "/")
      parameters        = $params
      trampoline        = $trampoline
      # CRP-343: preserved; new intents non-elevated unless the atom declares IntentElevated (CRP-345)
      elevated          = if ($m -and $null -ne $m.elevated) { [bool]$m.elevated } elseif ($t.PSObject.Properties['IntentElevated'] -and $null -ne $t.IntentElevated) { [bool]$t.IntentElevated } else { $false }
      group             = $t.Group
      category          = $t.Category
      audience          = $t.Audience
      role              = $t.Role
      call_count        = if ($m) { $m.call_count } else { 0 }
      last_called_at    = if ($m) { $m.last_called_at } else { $null }
      last_duration_ms  = if ($m) { $m.last_duration_ms } else { 0.0 }
      total_duration_ms = if ($m) { $m.total_duration_ms } else { 0.0 }
      is_primary_intent = $false
    }

    if (-not $intentsDict.Contains($cleanStem)) {
      $intentsDict[$cleanStem] = $entry
    }
    # Preserve exact @nn- formatting: do not strip hyphens for @ tools to prevent duplicates
    if (-not $cleanStem.StartsWith('@')) {
      $noDash = $cleanStem.Replace("-", "").Replace("_", "")
      if (-not $intentsDict.Contains($noDash)) {
        $intentsDict[$noDash] = $entry
      }
    }
    if ($t.ShortName) {
      $snLower = $t.ShortName.ToLowerInvariant()
      if (-not $intentsDict.Contains($snLower)) {
        $intentsDict[$snLower] = $entry
      }
    }
  }

  $intentsPayload = [ordered]@{
    version        = "1.0.0"
    description    = "Direct operational intents to executable commands ledger for AI pairs and operators"
    total_intents  = $intentsDict.Count
    updated_at     = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    intents        = $intentsDict
  }

  $intentsJsonContent = $intentsPayload | ConvertTo-Json -Depth 6
  Save-LcmToolStoreDocument -Store intents -Document $intentsJsonContent
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Synchronized tool intents ledger ($($intentsDict.Count) intents): $catalogStoreLabel (tool_intents)" -Level ACTION

  # ----------------------------------------------------------------------------
  # 6.6 Export the DO elevation policy (BUG-429): the daemon decides from data/tools/elevation_policy.json only, so the
  #     policy follows every catalog build; a failed export fails the build (a stale policy keeps old levels in force).
  # ----------------------------------------------------------------------------
  $policyArgs = @('-I', (Join-Path $toolsDir 'Export-LcmElevationPolicy.py'))
  if (-not [string]::IsNullOrWhiteSpace($env:LCM_TOOLS_DB_PATH)) {
    $policyArgs += @('--db', $env:LCM_TOOLS_DB_PATH, '--out', (Join-Path (Split-Path -Path $env:LCM_TOOLS_DB_PATH -Parent) 'elevation_policy.json'))
  }
  $policyOutput = @(& $script:LcmPythonExe @policyArgs 2>&1)
  if (0 -ne $LASTEXITCODE) {
    throw ('Elevation policy export failed (exit {0}): {1}' -f $LASTEXITCODE, ($policyOutput -join ' '))
  }
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message ('Exported DO elevation policy: {0}' -f [string]($policyOutput | Select-Object -First 1)) -Level ACTION

  # ----------------------------------------------------------------------------
  # 7. Generate README.md Reference
  # ----------------------------------------------------------------------------
  $sb = [System.Text.StringBuilder]::new()
  [void]$sb.AppendLine("# Workspace & Subsystem Tooling Index")
  [void]$sb.AppendLine("")
  [void]$sb.AppendLine("Module: LCM_Inventory/docs/README.md  ")
  [void]$sb.AppendLine("Purpose: Authoritative index of all Lifecycle Model (LCM) and Subsystem tools with Role, ShortName, and User vs Developer classification.  ")
  [void]$sb.AppendLine("Path: LCM_Inventory/docs/README.md  ")
  [void]$sb.AppendLine("Authors: Rolf, LCM_AI Engine  ")
  [void]$sb.AppendLine("Version: $scriptVersion  ")
  [void]$sb.AppendLine("Status: Authoritative Reference  ")
  $now = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  [void]$sb.AppendLine("Updated: $now  ")
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('---')
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('## Workspace Readiness')
  [void]$sb.AppendLine('`TestWorkspaceReadiness` is the required workspace quality gate, not an example')
  [void]$sb.AppendLine('command. Run it from any terminal before a governed handoff:')
  [void]$sb.AppendLine('```cmd')
  [void]$sb.AppendLine('TestWorkspaceReadiness')
  [void]$sb.AppendLine('```')
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('---')
  [void]$sb.AppendLine('')

  # Section 1: User-Exposed Tools
  [void]$sb.AppendLine('## 1. User & Operator Exposed Commands (Daily Operations)')
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('| Short Name | Source Tool | Role | Group | Type | Category | Description | Command |')
  [void]$sb.AppendLine('| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |')
  $userTools = @($sortedTools | Where-Object { $_.Audience -eq 'User' } | Sort-Object Role, ShortName)
  foreach ($t in $userTools) {
    $linkPath = $t.RelativePath.Replace('\', '/')
    [void]$sb.AppendLine("| **$($t.ShortName)** | [$($t.Name)](file:///$linkPath) | $($t.Role) | $($t.Group) | $($t.Type) | $($t.Category) | $($t.Description) | $($t.ShortName) |")
  }
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('---')
  [void]$sb.AppendLine('')

  # Section 2: Developer & Diagnostic Plumbing Tools
  [void]$sb.AppendLine('## 2. Developer and Internal Tools')
  [void]$sb.AppendLine('')
  [void]$sb.AppendLine('| Short Name | Source Tool | Role | Group | Type | Category | Description | Command |')
  [void]$sb.AppendLine('| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |')
  $devTools = @($sortedTools | Where-Object { $_.Audience -ne 'User' } | Sort-Object Role, ShortName)
  foreach ($t in $devTools) {
    $linkPath = $t.RelativePath.Replace('\', '/')
    [void]$sb.AppendLine("| **$($t.ShortName)** | [$($t.Name)](file:///$linkPath) | $($t.Role) | $($t.Group) | $($t.Type) | $($t.Category) | $($t.Description) | $($t.ShortName) |")
  }
  [void]$sb.AppendLine('')

  [System.IO.File]::WriteAllText($readmePath, $sb.ToString().Replace("`r`n", "`n"), $utf8NoBom)  # newline-lf

  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Tool catalog synchronized successfully: $($sortedTools.Count) tools ($($userTools.Count) User, $($devTools.Count) Developer or Internal)." -Level ACTION
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "  Manifest : $catalogStoreLabel" -Level INFO
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "  Reference: $readmePath" -Level INFO

} catch {
  $execStatus = "FAILED"
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "Catalog generation error: $_" -Level ERROR
  throw
} finally {
  $now = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss.fff")
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "" -Level INFO
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " [SUMMARY] $scriptName (v$($scriptVersion))" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Status    : $execStatus" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Tools     : $($toolsList.Count)" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Launchers : $createdCmdCount" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Purged    : $purgedCount" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Timestamp : $now" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message " Log File  : $LogFile" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle $(if ($Silent) { 'None' } else { 'Report' }) -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
}
