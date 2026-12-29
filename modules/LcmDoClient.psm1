<#
.SYNOPSIS
  Shared client atoms for PowerShell tools that call the DO daemon directly (CRP-343).
.DESCRIPTION
  Module: modules/LcmDoClient.psm1
  Purpose: Sends the per-boot daemon key (X-LCM-Key, %LOCALAPPDATA%\LCM\do.key) with direct
           /execute calls, after verifying that the listener on 127.0.0.1:<port> is the
           LCM_Inventory\DoT\do.exe daemon (port-squatting guard).
  Path: LCM_Inventory/modules/LcmDoClient.psm1
  Authors: Rolf, Claude
  Version: 10.8.5
  Date: 2026-11-17 00:00:00
  Rule: RULE-ELEV-006, RULE-PS-025 (CRP-343 D2)
  Implementation Choices (CRP-343): the key is never logged or returned to callers; a listener
           that is not the expected do.exe gets no key (the request is still sent, unauthenticated,
           so the daemon decides: never elevated).
.NOTES
  Caveats: the key file is readable by every process of the operator account (by design).
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if (-not ('LcmDoClientNative2' -as [type])) {
  Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
using System.Text;
public static class LcmDoClientNative2
{
    [DllImport("kernel32.dll", SetLastError = true)]
    private static extern IntPtr OpenProcess(uint access, bool inherit, uint pid);
    [DllImport("kernel32.dll", SetLastError = true, CharSet = CharSet.Unicode)]
    private static extern bool QueryFullProcessImageName(IntPtr process, uint flags, StringBuilder name, ref uint size);
    [DllImport("kernel32.dll")]
    private static extern bool CloseHandle(IntPtr handle);
    [DllImport("kernel32.dll", CharSet = CharSet.Unicode)]
    private static extern uint QueryDosDevice(string name, StringBuilder target, uint size);
    public static string Device(string drive)
    {
        var sb = new StringBuilder(1024);
        return QueryDosDevice(drive, sb, 1024) == 0 ? null : sb.ToString();
    }
    public static string ImagePath(uint pid)
    {
        IntPtr h = OpenProcess(0x1000, false, pid);
        if (h == IntPtr.Zero) { return null; }
        try
        {
            var sb = new StringBuilder(1024);
            uint n = 1024;
            return QueryFullProcessImageName(h, 0, sb, ref n) ? sb.ToString() : null;
        }
        finally { CloseHandle(h); }
    }
}
'@
}

function Get-LcmDaemonPort {
  [CmdletBinding()]
  param()
  if ($env:LCM_DAEMON_PORT -match '^\d+$') { return [int]$env:LCM_DAEMON_PORT }
  9876
}

function Test-LcmDaemonListener {
  [CmdletBinding()]
  param([int]$Port = (Get-LcmDaemonPort))
  $expected = Join-Path (Split-Path $PSScriptRoot -Parent) 'DoT\do.exe'
  try {
    $conn = @(Get-NetTCPConnection -LocalAddress '127.0.0.1', '0.0.0.0' -LocalPort $Port -State Listen -ErrorAction Stop)[0]
    # Get-Process / CIM cannot read the image of the elevated daemon from a non-elevated shell;
    # QueryFullProcessImageName with PROCESS_QUERY_LIMITED_INFORMATION can (same as do.exe serverid.go).
    $path = [LcmDoClientNative2]::ImagePath([uint32]$conn.OwningProcess)
  } catch {
    return $false
  }
  if ([string]::IsNullOrWhiteSpace($path)) { return $false }
  $expected = [System.IO.Path]::GetFullPath($expected)
  # CRP-452: a process of a mounted image is reported by its device path, not by the drive letter.
  if ($path.StartsWith('\Device\')) {
    return ($path -ieq ([LcmDoClientNative2]::Device($expected.Substring(0, 2)) + $expected.Substring(2)))
  }
  return ([System.IO.Path]::GetFullPath($path) -ieq $expected)
}

function Get-LcmDaemonHeaders {
  [CmdletBinding()]
  param([int]$Port = (Get-LcmDaemonPort))
  $headers = @{}
  $keyFile = Join-Path $env:LOCALAPPDATA 'LCM\do.key'
  if ((Test-Path -LiteralPath $keyFile -PathType Leaf) -and (Test-LcmDaemonListener -Port $Port)) {
    $headers['X-LCM-Key'] = ([System.IO.File]::ReadAllText($keyFile)).Trim()
  }
  $headers
}

function Invoke-LcmDaemonCommand {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][string]$Command,
    [switch]$Sync,
    [switch]$Elevated,
    [int]$TimeoutSeconds = 60
  )
  $port = Get-LcmDaemonPort
  $body = @{
    command   = $Command
    elevated  = [bool]$Elevated
    sync      = [bool]$Sync
    timeoutMs = $TimeoutSeconds * 1000
  } | ConvertTo-Json
  $params = @{
    Uri         = 'http://127.0.0.1:{0}/execute' -f $port
    Method      = 'Post'
    Body        = $body
    ContentType = 'application/json'
    Headers     = (Get-LcmDaemonHeaders -Port $port)
    TimeoutSec  = $TimeoutSeconds + 10
    ErrorAction = 'Stop'
  }
  $response = Invoke-RestMethod @params
  # BUG-457: the daemon answers a refusal as data (HTTP 200); raise it so no caller can overlook it.
  if ($response.status -in @('REFUSED', 'DENIED')) {
    throw ('DO {0}: {1}' -f $response.status, $response.stderr)
  }
  $response
}

function Start-LcmDaemon {
  # CRP-458: the DO daemon starts through its logon task (tools/Register-LcmDesktopDaemon.ps1).
  [CmdletBinding()]
  param([int]$Port = (Get-LcmDaemonPort), [int]$TimeoutSeconds = 15)
  Start-ScheduledTask -TaskName "LCM_DesktopDaemon_$env:USERNAME" -ErrorAction Stop
  $deadline = [datetime]::UtcNow.AddSeconds($TimeoutSeconds)
  while ($true) {
    try { return Invoke-RestMethod -Uri "http://127.0.0.1:$Port/ping" -TimeoutSec 2 -ErrorAction Stop }
    catch {
      if ([datetime]::UtcNow -ge $deadline) { throw "The DO daemon did not start: $($_.Exception.Message)" }
      Start-Sleep -Milliseconds 250
    }
  }
}

function Open-LcmDesktopTarget {
  # CRP-458: opens a URL, a page or a program on the user desktop through the DO daemon (RULE-DSP-008). /open takes
  # no arguments, so a program with its arguments is run as a command (/execute) and its window brought to the front.
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][string]$Target,
    [string]$Arguments = '',
    [switch]$Pane
  )
  $url = $null; $filePath = $null
  if ($Target -match '^(https?|file):') { $url = $Target }
  elseif ($Target -match '(?i)\.html?$') { $url = [Uri]::new([IO.Path]::GetFullPath($Target)).AbsoluteUri }
  else { $filePath = $Target }
  $port = Get-LcmDaemonPort
  if ($filePath) {
    $command = ('"{0}" {1}' -f $filePath, $Arguments).TrimEnd()
    $result = Invoke-LcmDaemonCommand -Command $command
    if ($result.status -ne 'DISPATCHED') { throw "DO did not start '$filePath': $($result | ConvertTo-Json -Compress)" }
    $title = if ($filePath -match '(?i)bcompare') { 'Beyond Compare' }
    elseif ($Arguments -match '([^\\/"]+)"?\s*$') { $Matches[1] }
    else { [IO.Path]::GetFileNameWithoutExtension($filePath) }
    $body = @{ title = $title; waitMs = 3000 } | ConvertTo-Json -Compress
    $null = Invoke-RestMethod -Uri "http://127.0.0.1:$port/foreground" -Method Post -Body $body -ContentType 'application/json' -Headers (Get-LcmDaemonHeaders -Port $port) -TimeoutSec 8 -ErrorAction Stop
    return
  }
  $params = @{
    Uri         = "http://127.0.0.1:$port/open"
    Method      = 'Post'
    Body        = (@{ url = $url; foreground = $true; pane = [bool]$Pane } | ConvertTo-Json -Compress)
    ContentType = 'application/json'
    TimeoutSec  = 5
    ErrorAction = 'Stop'
  }
  try { $response = Invoke-RestMethod @params -Headers (Get-LcmDaemonHeaders -Port $port) }
  catch [System.Net.Http.HttpRequestException] {
    if ($_.Exception.PSObject.Properties['StatusCode'] -and $_.Exception.StatusCode) { throw }
    $null = Start-LcmDaemon -Port $port
    $response = Invoke-RestMethod @params -Headers (Get-LcmDaemonHeaders -Port $port)
  }
  if ($response.status -ne 'OPENED') { throw "DO did not open '$Target': $($response | ConvertTo-Json -Compress)" }
}

Export-ModuleMember -Function Start-LcmDaemon, Open-LcmDesktopTarget, Get-LcmDaemonPort, Test-LcmDaemonListener, Get-LcmDaemonHeaders, Invoke-LcmDaemonCommand
