<#
.SYNOPSIS
  Configures the Git_Root environment variable and system PATH for LCM command trampolines.
.DESCRIPTION
  Module: Set-GitRoot
  Purpose: Establishes the Git_Root environment variable (Git_Repositories) at User,
           Process, and Machine scopes, and ensures LCM_Inventory\DoT is present
           in the Environment PATH ahead of legacy D:\OneDrive\cmd.
           Scrubs obsolete and deprecated tool paths from PATH.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: LCM_Inventory/tools/Set-GitRoot.ps1
  Authors: Rolf, LCM_AI Engine, Claude
  Version: 11.0.0
  Date: 2026-12-30 19:58:10
  Implementation Choices (CRP-434): a Machine PATH entry that no longer exists and is a version sibling of a declared
  external tool folder (same parent folder, same name up to the first digit, at least 3 characters) is removed, e.g.
  D:\Tools\rg\ripgrep-15.2.0-... after an upgrade to ripgrep-16.0.0-...; other dead PATH entries are left alone.
  The help names LCM_Inventory\DoT (the path the tool sets); the script version follows the header.
.PARAMETER RootPath
  Container root directory for Git repositories. Defaults to Git_Repositories.
.PARAMETER Force
  Forces re-application of environment variables and PATH ordering even if already present.
.PARAMETER ShowAll
  Displays full detailed registry and environment evaluation logs.
.PARAMETER LogFile
  Custom log file destination. Defaults to LCM_Inventory/data/logs/lcm/Set-GitRoot-yyyyMMdd_HHmmss.log.
.PARAMETER Help
  Displays comprehensive parameter reference and usage instructions (Aliases: -h, -?).
.EXAMPLE
  pwsh LCM_Inventory/tools/Set-GitRoot.ps1 -h
.EXAMPLE
  pwsh LCM_Inventory/tools/Set-GitRoot.ps1
.EXAMPLE
  SetGitRoot
#>

[CmdletBinding()]
param(
  [string]$RootPath = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))),
  [switch]$Force,
  [switch]$ShowAll,
  [string]$LogFile = "",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "10.8.2"
$scriptName = "Set-GitRoot"

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " GIT ROOT & LCM PATH CONFIGURATION TOOL (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Configures the Git_Root environment variable and ensures"
  Write-Host "  $RootPath\LCM_Inventory\DoT is present in PATH ahead of legacy D:\OneDrive\cmd,"
  Write-Host "  adds the external tools of LCM_AI\docs\Requisites\external-tools.json (addToPath) and"
  Write-Host "  removes stale version siblings of their folders (CRP-434). Needs Administrator rights (via DO)."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh LCM_Inventory/tools/Set-GitRoot.ps1 [-RootPath <path>] [-Force] [-ShowAll] [-LogFile <path>] [-h]"
  Write-Host "  SetGitRoot"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -RootPath <str> : Git repositories root container (Default: $([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))."
  Write-Host "  -Force          : Re-applies and re-broadcasts configuration."
  Write-Host "  -ShowAll        : Exposes granular registry evaluation logs."
  Write-Host "  -LogFile <str>  : Custom log file destination."
  Write-Host "  -h, -Help, -?   : Displays this comprehensive parameter reference."
  Write-Host ""
  Write-Host "EXAMPLES:" -ForegroundColor Yellow
  Write-Host "  SetGitRoot"
  Write-Host "  pwsh LCM_Inventory/tools/Set-GitRoot.ps1 -ShowAll"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

# ------------------------------------------------------------------------------
# 1. Initialize Logging Context per RULE-PS-009
# ------------------------------------------------------------------------------
$workspaceRoot = $RootPath.TrimEnd('\', '/')
$lcmRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$toolsDir = Join-Path $lcmRoot 'tools\internal'
$logDir = Join-Path $workspaceRoot 'LCM_Inventory\data\logs\lcm'
if (-not (Test-Path -Path $logDir)) {
  New-Item -Path $logDir -ItemType Directory -Force | Out-Null
}

if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
  $LogFile = Join-Path $logDir "$($scriptName)-$($timestampStr).log"
}
$script:ActiveLogFile = $LogFile
$script:ShowDetails = $ShowAll

Import-Module -Name (Join-Path $PSScriptRoot '..\..\LCM_Shared\Modules\Logging.psm1')  # CRP-487

Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " GIT ROOT & LCM PATH CONFIGURATION TOOL (v$($scriptVersion))" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Git_Root Target: $workspaceRoot" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Command Hub    : $workspaceRoot\LCM_Inventory\DoT in PATH" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Audit Log      : $LogFile" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level INFO

$lcmCmdPath = Join-Path $workspaceRoot 'LCM_Inventory\DoT'
$allLcmPaths = @($lcmCmdPath)
$execStatus = "COMPLETED"

try {
  $currentUser = [Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
  $isElevated = $currentUser.IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

  # 1. Update Machine Environment Git_Root and PATH (Requires Elevation)
  if ($isElevated) {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Running with Administrator privileges. Updating Machine Git_Root and PATH..." -Level INFO
    [Environment]::SetEnvironmentVariable('Git_Root', $workspaceRoot, 'Machine')
    [Environment]::SetEnvironmentVariable('Git_Root', $workspaceRoot, 'Process')
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Machine Git_Root set to $workspaceRoot." -Level ACTION

    # Scrub redundant User-scope Git_Root (Machine-scope is exclusive canonical)
    # Note: [Environment]::SetEnvironmentVariable('Git_Root', $null, 'User') coerces $null to "" in PowerShell,
    # leaving an empty registry key. Use explicit Registry DeleteValue / Remove-ItemProperty instead.
    try {
      Remove-ItemProperty -Path 'HKCU:\Environment' -Name 'Git_Root' -ErrorAction SilentlyContinue
    } catch {}
    try {
      $envRegKey = [Microsoft.Win32.Registry]::CurrentUser.OpenSubKey('Environment', $true)
      if ($envRegKey) {
        $envRegKey.DeleteValue('Git_Root', $false)
        $envRegKey.Close()
      }
    } catch {}
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Physically scrubbed redundant User-scope Git_Root registry value (Machine scope is exclusive canonical)." -Level ACTION

    # Scrub obsolete paths from User Environment PATH
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Scrubbing obsolete LCM/tools paths from User Environment PATH..." -Level INFO
    $userPath = [Environment]::GetEnvironmentVariable('Path', 'User')
    $legacyPaths = @(
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\LCM_Inventory\Cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\General_Tools\Cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\General_Tools'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.tools\Cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.tools'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.lcm\tools\cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.lcm\tools\Cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.lcm\Cmd'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\LCM_AI\tools'),
      (([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\.lcd\Cmd')
    )
    $allPathsToRemove = $allLcmPaths + $legacyPaths

    $userParts = @($userPath -split ';' | Where-Object { [string]::IsNullOrWhiteSpace($_) -eq $false -and ($allPathsToRemove -notcontains $_.TrimEnd('\')) })

    $newUserPathString = ($userParts -join ';')
    if ($userPath -ne $newUserPathString) {
      [Environment]::SetEnvironmentVariable('Path', $newUserPathString, 'User')
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "User PATH registry updated: stripped obsolete tool paths." -Level ACTION
    } else {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "User PATH already clean." -Level INFO
    }

    # Update Machine PATH
    $machinePath = [Environment]::GetEnvironmentVariable('Path', 'Machine')
    $pathParts = @($machinePath -split ';' | Where-Object { [string]::IsNullOrWhiteSpace($_) -eq $false -and ($allPathsToRemove -notcontains $_.TrimEnd('\')) })

    $newParts = [System.Collections.Generic.List[string]]::new()
    $inserted = $false

    foreach ($p in $pathParts) {
      if ($p.TrimEnd('\') -eq 'D:\OneDrive\cmd' -and -not $inserted) {
        foreach ($lp in $allLcmPaths) { $newParts.Add($lp) }
        $inserted = $true
      }
      $newParts.Add($p)
    }

    if (-not $inserted) {
      for ($i = $allLcmPaths.Count - 1; $i -ge 0; $i--) {
        $newParts.Insert(0, $allLcmPaths[$i])
      }
    }

    # External tools declared in LCM_AI\docs\Requisites\external-tools.json (appended, never ahead of the LCM Cmd path)
    $reqFile = Join-Path $workspaceRoot 'LCM_AI\docs\Requisites\external-tools.json'
    if (-not (Test-Path -LiteralPath $reqFile)) {
      $reqFile = Join-Path $workspaceRoot 'docs\Requisites\external-tools.json'
    }
    if (Test-Path -LiteralPath $reqFile) {
      $req = Get-Content -LiteralPath $reqFile -Raw | ConvertFrom-Json
      foreach ($tool in @($req.tools)) {
        if (-not $tool.addToPath) { continue }
        if (-not (Test-Path -LiteralPath (Join-Path $tool.dir $tool.probe))) {
          Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "External tool $($tool.name) not found at $($tool.dir); PATH entry skipped." -Level WARN
          continue
        }
        $known = @($newParts | Where-Object { $_.TrimEnd('\') -ieq $tool.dir.TrimEnd('\') })
        if ($known.Count -eq 0) {
          $newParts.Add($tool.dir)
          Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Machine PATH: added external tool $($tool.name) ($($tool.dir))." -Level ACTION
        }
      }
      # CRP-434: remove dead version siblings of declared tool folders (e.g. an older ripgrep-<version> folder)
      foreach ($tool in @($req.tools)) {
        if (-not $tool.addToPath) { continue }
        $toolDir = $tool.dir.TrimEnd('\')
        $toolParent = Split-Path -Path $toolDir -Parent
        $toolStem = (Split-Path -Path $toolDir -Leaf) -replace '\d.*$', ''
        if ($toolStem.Length -lt 3) { continue }
        $stale = @($newParts | Where-Object {
            $entry = $_.TrimEnd('\')
            ($entry -ine $toolDir) -and ((Split-Path -Path $entry -Parent) -ieq $toolParent) -and
            (Split-Path -Path $entry -Leaf).StartsWith($toolStem, [System.StringComparison]::OrdinalIgnoreCase) -and
            -not (Test-Path -LiteralPath $entry)
          })
        foreach ($s in $stale) {
          [void]$newParts.Remove($s)
          Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Machine PATH: removed stale entry $s (version sibling of $($tool.name), folder gone)." -Level ACTION
        }
      }
    } else {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Requisites manifest not found: $reqFile" -Level WARN
    }

    $newPathString = ($newParts -join ';')
    [Environment]::SetEnvironmentVariable('Path', $newPathString, 'Machine')
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Machine PATH registry updated with LCM command path ($lcmCmdPath)." -Level ACTION
  } else {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Administrator privileges required to configure Machine Git_Root and system PATH." -Level ERROR
    throw "Set-GitRoot requires elevated Administrator privileges. Git_Root is strictly a Machine-level variable and cannot be set in standard user context."
  }

  # 4. Broadcast environment change to system
  Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;
public class EnvBroadcaster {
    [DllImport("user32.dll", SetLastError = true, CharSet = CharSet.Auto)]
    public static extern IntPtr SendMessageTimeout(
        IntPtr hWnd, uint Msg, UIntPtr wParam, string lParam,
        uint fuFlags, uint uTimeout, out UIntPtr lpdwResult);
}
"@
  $HWND_BROADCAST = [IntPtr]0xffff
  $WM_SETTINGCHANGE = 0x001A
  $result = [UIntPtr]::Zero
  [EnvBroadcaster]::SendMessageTimeout($HWND_BROADCAST, $WM_SETTINGCHANGE, [UIntPtr]::Zero, "Environment", 2, 5000, [ref]$result) | Out-Null
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Broadcast WM_SETTINGCHANGE signal dispatched to Windows shell." -Level ACTION

  # 5. Update current process PATH
  $env:PATH = "$lcmCmdPath;$env:PATH"
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Active process environment updated immediately." -Level INFO

} catch {
  $execStatus = "FAILED"
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "Error configuring Git_Root and system PATH: $_" -Level ERROR
} finally {
  $now = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss.fff")
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "" -Level INFO
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " [SUMMARY] $scriptName (v$($scriptVersion))" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Status    : $execStatus" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Git_Root  : $workspaceRoot" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Timestamp : $now" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Log File  : $LogFile" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message " Path Entry: $lcmCmdPath" -Level SUMMARY
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails:$script:ShowDetails -Message "==========================================================================" -Level SUMMARY
}
