<#
.SYNOPSIS
  Opens Standard Displays exclusively through the existing local HTTP daemon.
.NOTES
  Module: LcmStandardDisplay
  Purpose: Recover the existing daemon and open verified HTTP displays without file fallbacks.
  Path: modules/LcmStandardDisplay.psm1
  Authors: Rolf, Copilot
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
  Implementation Choices (CRP-414): first the daemon asks the LCM Display Tabs browser extension (POST
  /displays/activate): an open tab of the display, also a background tab, comes to the front and loads the asked URL
  when it differs; without the extension (or when no tab is open) the window lookup and the new tab follow as before.
  Implementation Choices (CRP-410): any display id of the registry is accepted (the daemon answers an unknown id with
  "Unknown display identity"); failure-analysis and snapshot open a retained snapshot.
  Implementation Choices (CRP-363 T3): display identity atoms (ShowAtoms).
  Implementation Choices (CRP-410 live test O6): before a browser window is opened, a visible window whose title
  starts with the page title (without its version part) is brought to the front through the daemon (/foreground);
  only when none is found a new window opens. A display open in a background tab of a browser window is not found
  (the window title shows the active tab only).
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Open-LcmStandardDisplay {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][ValidatePattern('^[a-z0-9_-]+$')][string]$DisplayId,
    [ValidatePattern('^[a-f0-9]{32}$')][string]$SnapshotId,
    [hashtable]$Parameters = @{},
    [ValidateRange(1,300)][int]$TimeoutSeconds = 120,
    [Alias('Panel')]
    [switch]$Pane
  )
  $origin = 'http://127.0.0.1:9876'
  $root = Split-Path $PSScriptRoot -Parent
  if ($DisplayId -in @('failure-analysis','snapshot') -and -not $SnapshotId) { throw 'A retained snapshot ID is required for evidence viewing.' }
  try {
    $daemon = Invoke-RestMethod -Uri "$origin/ping" -TimeoutSec 2 -ErrorAction Stop
  } catch {
    Write-Warning "Port 9876 is unavailable; attempting existing daemon recovery: $($_.Exception.Message)"
    Import-Module -Name (Join-Path $PSScriptRoot 'LcmDoClient.psm1')
    try { $null = Start-LcmDaemon -Port 9876 } catch { Write-Warning $_.Exception.Message }
    $recoveryDeadline = [datetime]::UtcNow.AddSeconds(15)
    do {
      try {
        $daemon = Invoke-RestMethod -Uri "$origin/ping" -TimeoutSec 2 -ErrorAction Stop
        break
      } catch {
        if ([datetime]::UtcNow -ge $recoveryDeadline) { throw "Port 9876 daemon recovery failed: $($_.Exception.Message). No file fallback is permitted." }
        Start-Sleep -Milliseconds 250
      }
    } while ($true)
  }
  if (-not $daemon.PSObject.Properties['standardDisplays'] -or $daemon.standardDisplays -ne 1) {
    throw 'The port 9876 daemon must be restarted to load Standard Display delivery support. No file fallback is permitted.'
  }
  if ($DisplayId -in @('failure-analysis','snapshot')) {
    $prefix = if ($DisplayId -eq 'snapshot') { 'snapshots' } else { 'failure-analysis' }
    $url = "$origin/$prefix/$SnapshotId/index.html"
  } else {
    Import-Module -Name (Join-Path $PSScriptRoot 'LcmDoClient.psm1')
    $status = Invoke-RestMethod -Uri "$origin/displays/refresh/$DisplayId" -Method Post -Headers (Get-LcmDaemonHeaders -Port ([uri]$origin).Port) -TimeoutSec 5 -ErrorAction Stop
    $deadline = [datetime]::UtcNow.AddSeconds($TimeoutSeconds)
    while ($status.state -ne 'Current') {
      if ($status.state -eq 'Failed') { throw "Display publication failed: $($status.error)" }
      if ([datetime]::UtcNow -ge $deadline) { throw "Display '$DisplayId' publication timed out. No local-file fallback is permitted." }
      Start-Sleep -Milliseconds 250
      $status = Invoke-RestMethod -Uri "$origin/displays/status/$DisplayId" -TimeoutSec 5 -ErrorAction Stop
    }
    $url = "$origin/$DisplayId"
  }
  if ($Parameters.Count) {
    $query = foreach ($key in @($Parameters.Keys | Sort-Object)) {
      if ([string]$key -notmatch '^[a-zA-Z][a-zA-Z0-9_-]*$') { throw "Invalid display parameter name: $key" }
      '{0}={1}' -f [Uri]::EscapeDataString([string]$key), [Uri]::EscapeDataString([string]$Parameters[$key])
    }
    $url += '?' + ($query -join '&')
  }
  $page = Invoke-WebRequest -Uri $url -TimeoutSec 5 -ErrorAction Stop
  if ($page.StatusCode -ne 200 -or $page.Headers['Content-Type'] -notmatch 'text/html') { throw "Standard Display is unavailable: $url" }
  $titleMatch = [regex]::Match([string]$page.Content, '(?is)<title>\s*(.*?)\s*</title>')
  $windowTitle = ''
  if ($titleMatch.Success) { $windowTitle = ([System.Net.WebUtility]::HtmlDecode($titleMatch.Groups[1].Value) -split ' \(| - ')[0].Trim() }
  if (-not $Pane) {
    try {
      $activateBody = @{ url = $url; waitMs = 1500 } | ConvertTo-Json -Compress
      Import-Module -Name (Join-Path $PSScriptRoot 'LcmDoClient.psm1')
      $tab = Invoke-RestMethod -Uri "$origin/displays/activate" -Method Post -Headers (Get-LcmDaemonHeaders -Port ([uri]$origin).Port) -ContentType 'application/json' -Body $activateBody -TimeoutSec 5 -ErrorAction Stop
      if ($tab.found) {
        Write-Host "[ACTION] Standard Display already open in a browser tab, brought to the front: $url"
        return
      }
    } catch {
      Write-Warning ('Tab lookup through the browser extension failed, continuing: {0}' -f $_.Exception.Message)
    }
  }
  if (-not $Pane -and $windowTitle.Length -ge 6) {
    try {
      $body = @{ title = $windowTitle; waitMs = 0 } | ConvertTo-Json -Compress
      Import-Module -Name (Join-Path $PSScriptRoot 'LcmDoClient.psm1')
      $front = Invoke-RestMethod -Uri "$origin/foreground" -Method Post -Headers (Get-LcmDaemonHeaders -Port ([uri]$origin).Port) -ContentType 'application/json' -Body $body -TimeoutSec 5 -ErrorAction Stop
      if ($front.found) {
        Write-Host "[ACTION] Standard Display already open, brought to the front: $windowTitle ($url)"
        return
      }
    } catch {
      Write-Warning ('Window lookup failed, opening a new window: {0}' -f $_.Exception.Message)
    }
  }
  Import-Module -Name (Join-Path $PSScriptRoot 'LcmDoClient.psm1')
  Open-LcmDesktopTarget -Target $url -Pane:$Pane
  Write-Host "[ACTION] Standard Display: $url"
}

function Publish-LcmEvidenceSnapshot {
  [CmdletBinding()]
  param([Parameter(Mandatory)][string]$Path)
  $html = [IO.File]::ReadAllText($Path)
  if ($html -notmatch '(?i)<html\b' -or $html -match '(?i)(?:src|href)\s*=\s*["'']file:') { throw 'Invalid evidence snapshot or browser-facing file dependency.' }
  $id = [guid]::NewGuid().ToString('N')
  $directory = Join-Path (Split-Path $PSScriptRoot -Parent) "data\artifacts\snapshots\$id"
  $null = [IO.Directory]::CreateDirectory($directory)
  [IO.File]::WriteAllText((Join-Path $directory 'index.html'), $html, [Text.UTF8Encoding]::new($false))
  $id
}

Export-ModuleMember -Function Open-LcmStandardDisplay, Publish-LcmEvidenceSnapshot
