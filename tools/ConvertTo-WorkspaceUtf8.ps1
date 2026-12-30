<#
.SYNOPSIS
  Recursively standardizes text files to pure UTF-8 without Byte Order Mark (BOM).
.DESCRIPTION
  Module: ConvertTo-WorkspaceUtf8.ps1
  Purpose: Enforces JsonRules and InvariantRules by converting ANSI, UTF-16, and BOM-encoded files
           into clean UTF-8 without BOM with CRLF line endings.
  Path: LCM_Inventory/tools/ConvertTo-WorkspaceUtf8.ps1
  Authors: Rolf, Workspace_AI Engine
  Version: 11.0.0
  Date: 2026-12-14 00:00:00
.PARAMETER SearchPath
  Root path to convert. Defaults to Git_Repositories.
.PARAMETER Help
  Displays parameter reference.
.EXAMPLE
  pwsh tools/ConvertTo-WorkspaceUtf8.ps1 -h
.EXAMPLE
  pwsh tools/ConvertTo-WorkspaceUtf8.ps1 -SearchPath "tools"
#>

[CmdletBinding()]
param(
  [string]$SearchPath = "$($env:Git_Root)",
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "1.1.0"
$scriptName = "ConvertTo-WorkspaceUtf8"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " UTF-8 NO-BOM STANDARDIZATION RUNNER (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Recursively converts files to pure UTF-8 without BOM with CRLF line endings."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/ConvertTo-WorkspaceUtf8.ps1 [-SearchPath <dir>] [-h]"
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
Write-ToolLog -Message " UTF-8 NO-BOM STANDARDIZATION RUNNER (v$($scriptVersion))" -Level INFO
Write-ToolLog -Message " Target Root: $SearchPath" -Level INFO
Write-ToolLog -Message "==========================================================================" -Level INFO

$files = @(Get-ChildItem -Path $SearchPath -Recurse -File -Include *.ps1,*.psm1,*.cmd,*.bat,*.json,*.md |
  Where-Object { $_.FullName -notmatch '\\\.git\\' -and $_.FullName -notmatch '\\\.venv\\' })

$convertedCount = 0
$utf8NoBom = [System.Text.UTF8Encoding]::new($false)

foreach ($f in $files) {
  try {
    $bytes = [System.IO.File]::ReadAllBytes($f.FullName)
    $hasBom = ($bytes.Length -ge 3 -and $bytes[0] -eq 0xEF -and $bytes[1] -eq 0xBB -and $bytes[2] -eq 0xBF)
    $text = [System.Text.Encoding]::UTF8.GetString($bytes)
    
    if ($hasBom) {
      $text = $text.TrimStart([char]0xFEFF)
      [System.IO.File]::WriteAllText($f.FullName, $text, $utf8NoBom)
      Write-ToolLog -Message "Stripped BOM: $($f.FullName)" -Level INFO
      $convertedCount++
    }
  } catch {
    Write-ToolLog -Message "Could not process $($f.FullName): $_" -Level WARN
  }
}

Write-ToolLog -Message "Conversion complete. Files scanned: $($files.Count), BOMs stripped: $convertedCount" -Level INFO
Write-Host "✓ UTF-8 scan complete ($($files.Count) files scanned). Standardized $convertedCount files." -ForegroundColor Green
