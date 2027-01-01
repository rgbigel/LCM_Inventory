<#
.SYNOPSIS
  Protocol handler for lcm:// URI execution from web browsers.
.DESCRIPTION
  Module: Invoke-LcmProtocol
  Purpose: Intercepts and parses lcm://run URI requests from HTML explorers and dispatches
           tools to the interactive desktop session (Session 1) with appropriate privilege elevation
           via the DO daemon.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: tools/Invoke-LcmProtocol.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 11.0.1
  Date: 2027-01-01 08:56:29
  Implementation Choices (CRP-524): -Uri is checked after -h, so that help needs no argument.
  Implementation Choices (CRP-366): .py targets start on the registered interpreter (RULE-PY-010).
.PARAMETER Uri
  The incoming lcm:// URI string (e.g. lcm://run?tool=Kill-LogitechUpdate.ps1&elevated=true).
.PARAMETER Help
  Displays parameter reference and usage instructions.
#>

[CmdletBinding()]
param(
  [Parameter(Position = 0)]
  [string]$Uri,

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "11.0.1"
$scriptName = "Invoke-LcmProtocol"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " LCM PROTOCOL HANDLER (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS: Dispatches URI requests to the interactive user desktop."
  return
}
if ([string]::IsNullOrWhiteSpace($Uri)) { throw 'Missing -Uri (lcm://...); see -h.' }

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
$lcdRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$toolsDir = Join-Path $lcdRoot 'tools'
$logDir = Join-Path $lcdRoot 'data\logs\lcm'
if (-not (Test-Path -Path $logDir)) { New-Item -Path $logDir -ItemType Directory -Force | Out-Null }
$timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
$logFile = Join-Path $logDir "$($scriptName)-$($timestampStr).log"

Import-Module -Name (Join-Path $PSScriptRoot '..\..\LCM_Shared\Modules\Logging.psm1')  # CRP-487

Write-LogMessage -LogFile $logFile -Message "Received URI: $Uri" -Level INFO

try {
  # Clean up protocol prefix and decode URL
  $raw = [System.Uri]::UnescapeDataString($Uri)
  $raw = $raw -replace '^lcm:///?', ''
  $raw = $raw -replace '^run/?', ''
  $raw = $raw.TrimStart('?')

  $toolName = ""
  $elevated = $false
  $noExit = $null

  if ($raw -match 'tool=([^&]+)') {
    $toolName = $Matches[1]
  } elseif ($raw -match '^([^&?]+)') {
    $toolName = $Matches[1]
  }

  if ($raw -match 'elevated=(true|1|yes)') {
    $elevated = $true
  }

  if ($raw -match 'noexit=(false|0|no)') {
    $noExit = $false
  } elseif ($raw -match 'noexit=(true|1|yes)') {
    $noExit = $true
  }

  if ([string]::IsNullOrWhiteSpace($toolName)) {
    throw "No tool specified in URI: $Uri"
  }

  $toolPath = Join-Path $toolsDir $toolName
  $catalogModule = Join-Path $lcdRoot 'modules\LcmToolCatalog.psm1'  # CRP-358: tools.db
  if (Test-Path -LiteralPath $catalogModule) {
    Import-Module -Name $catalogModule
    $catalog = @(Get-LcmToolStoreDocument -Store catalog)
    $item = $catalog | Where-Object { $_.Name -eq $toolName } | Select-Object -First 1
    if ($item) {
      if (-not (Test-Path -LiteralPath $toolPath)) {
        $toolPath = Join-Path $workspaceRoot $item.RelativePath
      }
      $X = $item; if (Test-LcmToolOwnElevation -Tool $X) { $elevated = $true }  # CRP-427: eligible tools only
      if ($null -eq $noExit -and $null -ne $item.NoExit) {
        $noExit = [bool]$item.NoExit
      }
    }
  }

  if ($null -eq $noExit) { $noExit = $true }

  Write-LogMessage -LogFile $logFile -Message "Parsed Tool: $toolName | Elevated: $elevated | NoExit: $noExit" -Level ACTION

  if (-not (Test-Path -LiteralPath $toolPath)) {
    throw "Target tool file not found: $toolName"
  }

  $ext = [System.IO.Path]::GetExtension($toolPath).ToLowerInvariant()
  $execCmd = ""

  # CRP-458: the program is sent itself; a `start "title"` wrapper loses its quotes in DO and opens nothing.
  if ($ext -eq '.ps1') {
    $noExitFlag = if ($noExit) { "-NoExit " } else { "" }
    $execCmd = "pwsh.exe $($noExitFlag)-ExecutionPolicy Bypass -File `"$toolPath`""
  } elseif ($ext -in @('.cmd', '.bat')) {
    $kFlag = if ($noExit) { "/k" } else { "/c" }
    $execCmd = "cmd.exe $kFlag `"$toolPath`""
  } elseif ($ext -eq '.py') {
    $kFlag = if ($noExit) { "/k" } else { "/c" }
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1') -Force
    $protocolPython = Get-LcmRuntimePath -Key 'python'
    $execCmd = "cmd.exe $kFlag `"$protocolPython`" `"$toolPath`""
  } else {
    $execCmd = "explorer.exe `"$toolPath`""
  }

  Write-LogMessage -LogFile $logFile -Message "Dispatch Command: $execCmd" -Level ACTION

  Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmDoClient.psm1')
  $null = Invoke-LcmDaemonCommand -Command $execCmd -Elevated:$elevated

  Write-LogMessage -LogFile $logFile -Message "Successfully dispatched $toolName." -Level SUMMARY
} catch {
  Write-LogMessage -LogFile $logFile -Message "Dispatch error: $_" -Level ERROR
}

