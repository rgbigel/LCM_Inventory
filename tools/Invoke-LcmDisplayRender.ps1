<#
.SYNOPSIS
  Runs one allowlisted standard display renderer without launching a browser.
.NOTES
  Module: Invoke-LcmDisplayRender
  Purpose: Run an internal allowlisted display renderer with auditable completion.
  Path: tools/Invoke-LcmDisplayRender.ps1
  Authors: Rolf, Copilot
  Version: 10.8.3
  Date: 2026-12-14
  Implementation Choices (CRP-358, live review 2026-11-20): the tools display renders from the tool store
  (tools.db) and no longer regenerates the catalog first; the generator runs when tools change (Update-ToolCatalog,
  Create-LcmTool, catalog overrides) and at push. Before, every refresh ran the full scan (about 8 s) and the
  synchronous refresh POST exceeded the launcher's 5 s timeout.
#>
[CmdletBinding()]
param(
  [ValidateSet('tools','rules','inventory','hub','dates','tool_intents','intents')][string]$DisplayId,
  [string]$LogPath,
  [switch]$ShowAll,
  [Alias('h','?')][switch]$Help
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
if ($Help) {
  Write-Host 'Invoke-LcmDisplayRender.ps1 - Internal Standard Display renderer'
  Write-Host 'Usage: Invoke-LcmDisplayRender.ps1 -DisplayId <tools|rules|inventory|hub|dates> -LogPath <absolute log file> [-ShowAll]'
  Write-Host 'DisplayId selects a fixed renderer; LogPath records its output. ShowAll prints the detailed operation log.'
  Write-Host ('Example: Invoke-LcmDisplayRender.ps1 -DisplayId rules -LogPath ' + ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) + '\LCM_Inventory\data\logs\lcm\rules-render.log')
  return
}
if (-not $DisplayId -or -not $LogPath) { throw 'DisplayId and LogPath are required. Use -Help for usage.' }
$root = Split-Path $PSScriptRoot -Parent
Import-Module -Name (Join-Path $root 'modules\LcmDisplayDependencies.psm1') -Force
$status = 'FAILED'
try {
  & {
    $definitions = Get-LcmDisplayDefinitions -WorkspaceRoot (Split-Path $root -Parent)
    $arguments = @{ NoLaunch = $true }
    if ($DisplayId -eq 'dates') { $arguments.DatesMode = $true }
    & $definitions[$DisplayId].Renderer @arguments
    if (-not $?) { throw "Renderer '$DisplayId' reported an unsuccessful exit." }
  } *> $LogPath
  $status = 'COMPLETED'
} catch {
  $_ | Out-String | Add-Content -LiteralPath $LogPath -Encoding UTF8
  exit 1
} finally {
  $summary = "[SUMMARY] Invoke-LcmDisplayRender.ps1 v10.0.1 Status=$status Log=$LogPath Time=$([datetime]::Now.ToString('yyyy-MM-dd HH:mm:ss'))"
  Add-Content -LiteralPath $LogPath -Value $summary -Encoding UTF8
  if ($ShowAll) { Get-Content -LiteralPath $LogPath | Write-Output }
  Write-Output $summary
}
