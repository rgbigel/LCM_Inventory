<#
.SYNOPSIS
  Synchronizes in-process NTFS symbolic links for all LCM tools into General_Tools dynamically from the tool catalog.
.DESCRIPTION
  Module: Sync-ToolSymlinks
  Purpose: Dynamically discovers all child repository tools via the tool catalog in tools.db (and tools/modules/LcmToolCatalog.psm1),
           and creates/maintains direct NTFS symbolic links in General_Tools pointing to their canonical locations.
           Automatically purges orphaned or stale symlinks, and keeps LCM_Inventory/Cmd/ trampolines synchronized.
           Zero static precompiled tables — fully dynamic, self-healing, and 100% catalog-driven.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: LCM_Inventory/tools/Sync-ToolSymlinks.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 11.0.1
  Date: 2027-01-01 21:10:00
  Implementation Choices (BUG, operator 2027-01-01): the links are made in General_Tools (they were made in
  LCM_Inventory/tools), with relative targets; a file that is not a link is never replaced, and only links
  pointing below the git root are removed. -DryRun changes nothing (replaces -WhatIf, RULE-PS-024).
.PARAMETER Force
  Overwrites or replaces existing symbolic links without confirmation.
.PARAMETER DryRun
  Logs what would be linked and removed; changes nothing.
.PARAMETER ShowAll
  Displays detailed diagnostic inspection for every evaluated link.
.PARAMETER LogFile
  Custom log file destination. Defaults to General_Tools\logs\Sync-ToolSymlinks-yyyyMMdd_HHmmss.log.
.PARAMETER Help
  Displays comprehensive parameter reference and usage instructions (Aliases: -h, -?).
.EXAMPLE
  pwsh tools/Sync-ToolSymlinks.ps1 -h
.EXAMPLE
  SyncSymlinks
.EXAMPLE
  pwsh tools/Sync-ToolSymlinks.ps1 -ShowAll
#>

[CmdletBinding()]
param(
  [switch]$Force,
  [switch]$DryRun,
  [switch]$ShowAll,
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "10.0.0"
$scriptName = "Sync-ToolSymlinks"

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " DYNAMIC TOOL SYMLINK SYNCHRONIZER (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Dynamically discovers child repository tools via the tool catalog (tools.db) and synchronizes"
  Write-Host "  NTFS symbolic links directly into $([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))\General_Tools for instant shell access."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  SyncSymlinks [-Force] [-DryRun] [-ShowAll] [-h]"
  Write-Host "  pwsh tools/Sync-ToolSymlinks.ps1 [-Force] [-ShowAll] [-LogFile <path>] [-h]"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -Force         : Forces re-creation of all symbolic links."
  Write-Host "  -DryRun        : Reports links to make and remove; changes nothing."
  Write-Host "  -ShowAll       : Exposes verbose evaluation logs for every link target."
  Write-Host "  -LogFile <str> : Custom log file destination."
  Write-Host "  -h, -Help, -?  : Displays this comprehensive parameter reference."
  Write-Host ""
  Write-Host "EXAMPLES:" -ForegroundColor Yellow
  Write-Host "  SyncSymlinks"
  Write-Host "  pwsh tools/Sync-ToolSymlinks.ps1 -ShowAll"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

# ------------------------------------------------------------------------------
# 1. Initialize Logging Context per RULE-PS-009
# ------------------------------------------------------------------------------
$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
$inventoryRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$internalDir = Join-Path $inventoryRoot 'tools'
$linksDir = Join-Path $workspaceRoot 'General_Tools'
$modulesDir = Join-Path $inventoryRoot 'modules'
$logDir = Join-Path $inventoryRoot 'data\logs\lcm'
$configDir = Join-Path $inventoryRoot 'config'

if (-not (Test-Path -LiteralPath $logDir)) { New-Item -Path $logDir -ItemType Directory -Force | Out-Null }

if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
  $LogFile = Join-Path $logDir "$($scriptName)-$($timestampStr).log"
}
$script:ActiveLogFile = $LogFile
$script:ShowDetails = $ShowAll

Import-Module -Name (Join-Path $PSScriptRoot '..\..\LCM_Shared\Modules\Logging.psm1')  # CRP-487

Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " DYNAMIC TOOL SYMLINK SYNCHRONIZER (v$($scriptVersion))" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Workspace Root: $workspaceRoot" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Links Hub     : $linksDir" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Internal Hub  : $internalDir" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Audit Log     : $LogFile" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Mode          : Dynamic Catalog Discovery (Zero Static Tables)" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO

# ------------------------------------------------------------------------------
# 2. Dynamic Catalog Discovery
# ------------------------------------------------------------------------------
$modulePath = Join-Path $modulesDir 'LcmToolCatalog.psm1'
$catalogData = $null

if (Test-Path -LiteralPath $modulePath) {
  Import-Module -Name $modulePath -Force
  $catalogData = (Get-LcmToolCatalogData -ToolsDir $internalDir).Catalog
}

if (-not $catalogData -or $catalogData.Count -eq 0) {
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Error: Unable to load tool catalog data. Running Update-ToolCatalog..." -Level WARN
  $updateScript = Join-Path $internalDir 'Update-ToolCatalog.ps1'
  if (Test-Path -LiteralPath $updateScript) {
    & $updateScript -Silent
    $catalogData = (Get-LcmToolCatalogData -ToolsDir $internalDir).Catalog  # CRP-358: tools.db
  }
}

if (-not $catalogData) {
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Failed to obtain tool catalog. Aborting." -Level ERROR
  return
}

# ------------------------------------------------------------------------------
# 3. Process Dynamic Symlink Synchronization
# ------------------------------------------------------------------------------
$createdCount = 0
$skippedCount = 0
$purgedCount = 0
$execStatus = "COMPLETED"
$activeLinkNames = [System.Collections.Generic.HashSet[string]]::new([System.StringComparer]::OrdinalIgnoreCase)

try {
  foreach ($tool in $catalogData) {
    if ([string]::IsNullOrWhiteSpace($tool.RelativePath) -or [string]::IsNullOrWhiteSpace($tool.Name)) { continue }

    $targetFullPath = [System.IO.Path]::GetFullPath((Join-Path $workspaceRoot $tool.RelativePath))
    $linkPath = Join-Path $linksDir $tool.Name

    # General_Tools' own tools need no link
    if ($targetFullPath.StartsWith($linksDir + [System.IO.Path]::DirectorySeparatorChar, [System.StringComparison]::OrdinalIgnoreCase)) {
      continue
    }
    if (-not (Test-Path -LiteralPath $targetFullPath)) {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Target does not exist on disk: $targetFullPath (skipping $($tool.Name))" -Level WARN
      continue
    }
    if (-not $activeLinkNames.Add($tool.Name)) {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Name used twice, first one linked: $($tool.Name) ($($tool.RelativePath))" -Level WARN
      continue
    }

    $relativeTarget = [System.IO.Path]::GetRelativePath($linksDir, $targetFullPath)
    $item = Get-Item -LiteralPath $linkPath -Force -ErrorAction SilentlyContinue
    if ($null -ne $item) {
      if ($item.LinkType -ne 'SymbolicLink') {
        Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Not a link, left as it is: $linkPath" -Level WARN
        continue
      }
      if (-not $Force -and $item.Target -eq $relativeTarget) {
        $skippedCount++
        continue
      }
    }

    if ($DryRun) {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$true -Message "Would link: $($tool.Name) -> $relativeTarget" -Level ACTION
    } else {
      if ($null -ne $item) { $item.Delete() }
      $null = [System.IO.File]::CreateSymbolicLink($linkPath, $relativeTarget)
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Linked: $($tool.Name) -> $($tool.RelativePath)" -Level ACTION
    }
    $createdCount++
  }

  # ----------------------------------------------------------------------------
  # 4. Remove orphaned links in General_Tools (only links into the git root)
  # ----------------------------------------------------------------------------
  $existingSymlinks = @(Get-ChildItem -LiteralPath $linksDir -File -Force | Where-Object { $_.LinkType -eq 'SymbolicLink' })
  foreach ($symlink in $existingSymlinks) {
    if ($activeLinkNames.Contains($symlink.Name)) { continue }
    $targetPath = [System.IO.Path]::GetFullPath([string]$symlink.Target, $linksDir)
    if (-not $targetPath.StartsWith($workspaceRoot.TrimEnd('\') + '\', [System.StringComparison]::OrdinalIgnoreCase)) { continue }
    if ($DryRun) {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$true -Message "Would remove: $($symlink.Name) (Target: $targetPath)" -Level ACTION
    } else {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Removing orphaned link: $($symlink.Name) (Target: $targetPath)" -Level ACTION
      $symlink.Delete()
    }
    $purgedCount++
  }

  # ----------------------------------------------------------------------------
  # 5. Synchronize LCM_Inventory/Cmd/ Short-Name Trampolines
  # ----------------------------------------------------------------------------
  $updateScript = Join-Path $internalDir 'Update-ToolCatalog.ps1'
  if (-not $DryRun -and (Test-Path -LiteralPath $updateScript)) {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Synchronizing LCM_Inventory/Cmd/ command trampolines and catalog metadata..." -Level ACTION
    & $updateScript -Silent
  }
} catch {
  $execStatus = "FAILED"
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "Execution encountered an error: $_" -Level ERROR
} finally {
  $now = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss.fff")
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "" -Level INFO
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " [SUMMARY] $scriptName (v$($scriptVersion))" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Status    : $execStatus" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Created   : $createdCount" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Unchanged : $skippedCount" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Purged    : $purgedCount" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Timestamp : $now" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message " Log File  : $LogFile" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Marks -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
}



