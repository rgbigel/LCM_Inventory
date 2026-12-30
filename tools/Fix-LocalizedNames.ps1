<#
.SYNOPSIS
  Removes localized desktop.ini attributes forcing German folder names in File Explorer.
.DESCRIPTION
  Module: Fix-LocalizedNames.ps1
  Purpose: Enforces LCM LanguagePolicy (English-always invariant) by stripping desktop.ini localized string
           mappings that cause Windows Explorer to display German folder names (e.g. Benutzer, Programme).
  Path: LCM_Inventory/tools/Fix-LocalizedNames.ps1
  Authors: Rolf, Workspace_AI Engine
  Version: 11.0.0
  Date: 2026-12-14 00:00:00
.PARAMETER TargetDrive
  Drive letter or root directory to clean. Defaults to C:\.
.PARAMETER Help
  Displays parameter reference.
.EXAMPLE
  pwsh tools/Fix-LocalizedNames.ps1 -h
.EXAMPLE
  pwsh tools/Fix-LocalizedNames.ps1 -TargetDrive "C:\"
#>

[CmdletBinding()]
param(
  [string]$TargetDrive = "C:\",
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "1.1.0"
$scriptName = "Fix-LocalizedNames"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " EXPLORER LOCALIZED NAMES PURGER (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Removes localized desktop.ini overrides forcing German folder names in Explorer."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Fix-LocalizedNames.ps1 [-TargetDrive <str>] [-h]"
  return
}

$workspaceRoot = ($env:Git_Root)
if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $logDir = Join-Path $workspaceRoot 'tools\logs'
  if (-not (Test-Path $logDir)) { New-Item -Path $logDir -ItemType Directory -Force | Out-Null }
  $LogFile = Join-Path $logDir ("{0}-{1}.log" -f $scriptName, (Get-Date -Format 'yyyyMMdd_HHmmss'))
}

function Write-ToolLog {
  param([string]$Message, [string]$Level = 'INFO')
  $ts = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss.fff')
  $entry = "[{0}] [{1}] {2}" -f $ts, $Level, $Message
  Add-Content -Path $LogFile -Value $entry -Encoding UTF8
  switch ($Level) {
    'ERROR' { Write-Host $Message -ForegroundColor Red }
    'WARN'  { Write-Host $Message -ForegroundColor Yellow }
    default { Write-Host $Message }
  }
}

Write-ToolLog -Message "==========================================================================" -Level INFO
Write-ToolLog -Message " EXPLORER LOCALIZED NAMES PURGER (v$($scriptVersion))" -Level INFO
Write-ToolLog -Message " Target Root: $TargetDrive" -Level INFO
Write-ToolLog -Message "==========================================================================" -Level INFO

$targetDirs = @(
  "$TargetDrive\Users",
  "$TargetDrive\Program Files",
  "$TargetDrive\Program Files (x86)",
  "$TargetDrive\ProgramData"
)

$purgedCount = 0
foreach ($dir in $targetDirs) {
  if (Test-Path $dir) {
    $iniFile = Join-Path $dir "desktop.ini"
    if (Test-Path $iniFile) {
      try {
        attrib -h -s -r $iniFile 2>$null
        Remove-Item -Path $iniFile -Force
        Write-ToolLog -Message "Removed localized string definition: $iniFile" -Level INFO
        $purgedCount++
      } catch {
        Write-ToolLog -Message "Could not remove $iniFile : $_" -Level WARN
      }
    }
  }
}

Write-ToolLog -Message "Completed localized names purge. Total desktop.ini removed: $purgedCount" -Level INFO
Write-Host "✓ Localized name mappings purged ($purgedCount items). English folder names restored." -ForegroundColor Green
