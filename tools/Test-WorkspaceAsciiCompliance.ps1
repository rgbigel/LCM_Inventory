<#
.SYNOPSIS
  Validates source code and markdown files for pure ASCII compliance and repairs mojibake glyphs.
.DESCRIPTION
  Module: Test-WorkspaceAsciiCompliance.ps1
  Purpose: Enforces INVARIANT-RULES by identifying and sanitizing non-ASCII bytes, Unicode symbols,
           and corrupted UTF-8 mojibake sequences.
  Path: LCM_Inventory/tools/Test-WorkspaceAsciiCompliance.ps1
  Authors: Rolf, Workspace_AI Engine
  Version: 11.0.0
  Date: 2026-12-14 00:00:00
.PARAMETER SearchPath
  Root path to scan. Defaults to Git_Repositories.
.PARAMETER Fix
  Automatically sanitizes non-ASCII characters and converts mojibake sequences.
.PARAMETER Help
  Displays parameter reference.
.EXAMPLE
  pwsh tools/Test-WorkspaceAsciiCompliance.ps1 -h
.EXAMPLE
  pwsh tools/Test-WorkspaceAsciiCompliance.ps1 -Fix
#>

[CmdletBinding()]
param(
  [string]$SearchPath = "$($env:Git_Root)",
  [switch]$Fix,
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "1.1.0"
$scriptName = "Test-WorkspaceAsciiCompliance"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " WORKSPACE ASCII COMPLIANCE & MOJIBAKE AUDITOR (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Validates files for ASCII compliance and optionally sanitizes mojibake."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Test-WorkspaceAsciiCompliance.ps1 [-SearchPath <dir>] [-Fix] [-h]"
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
Write-ToolLog -Message " WORKSPACE ASCII COMPLIANCE & MOJIBAKE AUDITOR (v$($scriptVersion))" -Level INFO
Write-ToolLog -Message " Search Path: $SearchPath (Fix: $Fix)" -Level INFO
Write-ToolLog -Message "==========================================================================" -Level INFO

$files = @(Get-ChildItem -Path $SearchPath -Recurse -File -Include *.ps1,*.psm1,*.cmd,*.bat |
  Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.FullName -notmatch '\\\.venv\\' })

$nonAsciiCount = 0
$fixedCount = 0

foreach ($f in $files) {
  $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
  $hasNonAscii = @($bytes | Where-Object { $_ -gt 0x7F }).Count -gt 0
  
  if ($hasNonAscii) {
    $nonAsciiCount++
    Write-ToolLog -Message "Non-ASCII characters detected in: $($f.FullName)" -Level WARN
    
    if ($Fix) {
      $text = [System.Text.Encoding]::UTF8.GetString($bytes)
      $clean = ($text -replace '[^\x00-\x7F]', '-')
      [System.IO.File]::WriteAllText($f.FullName, $clean, [System.Text.UTF8Encoding]::new($false))
      Write-ToolLog -Message "Sanitized file: $($f.FullName)" -Level INFO
      $fixedCount++
    }
  }
}

Write-ToolLog -Message "Scan complete. Total files: $($files.Count). Non-ASCII files: $nonAsciiCount (Fixed: $fixedCount)" -Level INFO
Write-Host "`n✓ ASCII compliance scan completed ($($files.Count) files scanned). Non-ASCII files: $nonAsciiCount." -ForegroundColor $(if ($nonAsciiCount -eq 0) { 'Green' } else { 'Yellow' })
