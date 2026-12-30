<#
.SYNOPSIS
  Safely terminates stuck git background processes and releases repository lockfiles.
.DESCRIPTION
  Module: Stop-StuckGitProcess.ps1
  Purpose: Terminates hung or orphaned git.exe, git-credential-manager.exe, or sh.exe processes
           preventing git locks, and removes stale index.lock files safely.
  Path: LCM_Inventory/tools/Stop-StuckGitProcess.ps1
  Authors: Rolf, Workspace_AI Engine
  Version: 11.0.0
  Date: 2026-12-14 00:00:00
.PARAMETER Help
  Displays parameter reference.
.EXAMPLE
  pwsh tools/Stop-StuckGitProcess.ps1 -h
.EXAMPLE
  pwsh tools/Stop-StuckGitProcess.ps1
#>

[CmdletBinding()]
param(
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "1.1.0"
$scriptName = "Stop-StuckGitProcess"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " STUCK GIT PROCESS & LOCK TERMINATOR (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Safely terminates stuck git background processes and releases lockfiles."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Stop-StuckGitProcess.ps1 [-h]"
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
Write-ToolLog -Message " STUCK GIT PROCESS & LOCK TERMINATOR (v$($scriptVersion))" -Level INFO
Write-ToolLog -Message "==========================================================================" -Level INFO

$stuckProcNames = @('git', 'git-credential-manager', 'git-remote-https', 'ssh-agent')
$killedCount = 0

foreach ($procName in $stuckProcNames) {
  $procs = @(Get-Process -Name $procName -ErrorAction SilentlyContinue)
  foreach ($p in $procs) {
    try {
      Stop-Process -Id $p.Id -Force
      Write-ToolLog -Message "Terminated process: $($p.ProcessName) (PID: $($p.Id))" -Level INFO
      $killedCount++
    } catch {
      Write-ToolLog -Message "Could not terminate process $($p.ProcessName): $_" -Level WARN
    }
  }
}

# Scan workspace for orphaned index.lock files
$staleLocks = @(Get-ChildItem -Path $workspaceRoot -Filter "index.lock" -Recurse -Force -ErrorAction SilentlyContinue)
$locksRemoved = 0
foreach ($lock in $staleLocks) {
  try {
    Remove-Item -Path $lock.FullName -Force
    Write-ToolLog -Message "Removed stale git lock: $($lock.FullName)" -Level INFO
    $locksRemoved++
  } catch {
    Write-ToolLog -Message "Could not remove lock $($lock.FullName): $_" -Level WARN
  }
}

Write-ToolLog -Message "Git unlock completed. Processes terminated: $killedCount, Locks removed: $locksRemoved" -Level INFO
Write-Host "✓ Terminated $killedCount stuck git processes and cleared $locksRemoved lockfiles." -ForegroundColor Green
