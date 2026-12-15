<#
.SYNOPSIS
  Declares and fingerprints standard display inputs.
.NOTES
  Module: LcmDisplayDependencies
  Purpose: Declare and fingerprint the inputs of each live Standard Display.
  Path: modules/LcmDisplayDependencies.psm1
  Authors: Rolf, Copilot
  Version: 10.8.6
  Date: 2026-12-15 17:41:09
  Implementation Choices (CRP-410): renderer, artifact and render arguments of every display come from the display
  registry (export data/tools/standard_displays.json of tools.db table standard_displays, Get-LcmDisplayRegistry);
  the map below only names the freshness inputs of displays that have more than the registry export.
  Implementation Choices (CRP-363 T3): display atoms (ShowAtoms) renders from tools.db with the Python renderer
  tools/Show-Atoms.py; its call scan reads the tool sources, so the data input is the store (rewritten by every store write).
  Implementation Choices (CRP-398 T4): the App catalog of the hub is part of proposals.db (apps.json retired), so the
  ledger input covers it.
  Implementation Choices (CRP-358 step 4): the ledger input of hub and dates is proposals.db (every ledger write and its
  item texts change it); proposals.json is no longer an input.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module -Name (Join-Path $PSScriptRoot 'LcmToolScanLocations.psm1')

function Get-LcmDisplayDefinitions {
  [CmdletBinding()]
  param([string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))
  $root = Join-Path $WorkspaceRoot 'LCM_Inventory'
  $assets = Join-Path $root 'assets'
  $common = @(
    (Join-Path $assets 'StandardTableDisplay.css'),
    (Join-Path $assets 'lcm-table-engine.js'),
    (Join-Path $assets 'lcm-table-print-atom.js'),
    (Join-Path $assets 'lcm-display-freshness.js')
    (Join-Path $root 'modules\LcmDisplayVersion.psm1')
  )
  $definitions = @{
    tools = @{
      Data = @('modules\*.psm1', 'Cmd\*.cmd', 'data\tools\tools.db', 'config\tool_catalog_overrides.json', 'config\tool_explorer_options.json')
      Presentation = @('tools\Show-ToolsExplorer.ps1', 'modules\LcmToolCatalog.psm1', 'assets\lcm-tool-explorer.js', 'assets\LCMToolCatalog.css')
    }
    rules = @{
      Data = @('.agents\rules\*.md')
      Presentation = @('tools\Show-Rules.ps1')
    }
    inventory = @{
      Data = @('data\inventory.json')
      Presentation = @('tools\Show-LCM_InventoryApp.ps1', 'assets\LCM_INVENTORY_VIEWER.html')
    }
    hub = @{
      Data = @('data\proposals\proposals.db', 'docs\Proposals\*\*.md', 'data\reviews\*.json', 'data\tools\tools.db', 'logs\cm_activity.log', 'logs\history\cm_activity_v5_v6_history.log')
      Presentation = @('tools\Show-LcmControl.ps1', 'assets\CM_CONTROL_HUB.html')
    }
    dates = @{
      Data = @('data\proposals\proposals.db')
      Presentation = @('tools\Show-LcmControl.ps1', 'assets\CM_CRP_DATES_READONLY.html', 'assets\CM_CONTROL_HUB.html')
    }
    tool_intents = @{
      Data = @('data\tools\tools.db')
      Presentation = @('tools\Show-ToolIntents.ps1')
    }
    atoms = @{
      Data = @('data\tools\tools.db')
      Presentation = @('tools\Show-Atoms.py')
    }
    intents = @{
      Data = @('data\tools\tools.db')
      Presentation = @('tools\Show-ToolIntents.ps1')
    }
  }
  # CRP-410: renderer, artifact and render arguments come from the display registry
  foreach ($display in @(Get-LcmDisplayRegistry -WorkspaceRoot $WorkspaceRoot)) {
    if (-not $display.renderable) { continue }
    foreach ($displayId in @(@($display.display_id) + @($display.display_aliases))) {
      if (-not $definitions.ContainsKey($displayId)) { $definitions[$displayId] = @{ Data = @('data\tools\standard_displays.json'); Presentation = @() } }
      $definitions[$displayId].Renderer = Join-Path $WorkspaceRoot ($display.renderer_path -replace '/', '\')
      $definitions[$displayId].Artifact = Join-Path $WorkspaceRoot ($display.artifact_path -replace '/', '\')
      $definitions[$displayId].RenderArguments = [string]$display.render_arguments
    }
  }
  foreach ($stale in @($definitions.Keys | Where-Object { -not $definitions[$_].ContainsKey('Renderer') })) { $definitions.Remove($stale) }
  foreach ($id in @($definitions.Keys)) {
    $definition = $definitions[$id]
    $definition.Data = @($definition.Data | ForEach-Object { Join-Path $root $_ })
    if ($id -eq 'rules') {
      $definition.Data += @(
        (Join-Path $WorkspaceRoot '.agents\rules\*.md'),
        (Join-Path $WorkspaceRoot 'AGENTS.md'),
        (Join-Path $WorkspaceRoot 'GEMINI.md'),
        (Join-Path $WorkspaceRoot 'LCM_AI\docs\LCM-Rules-Cross-Reference.md')
      )
    }
    if ($id -in @('hub','dates')) {
      $definition.Data += Join-Path $root 'data\proposals\plans\*.md'
      $definition.Data += Join-Path $root 'data\reviews\*.json'
      $definition.Data += Join-Path $WorkspaceRoot '.agents\ACTIVE_SESSION.md'
      foreach ($repository in @(Get-ChildItem -LiteralPath $WorkspaceRoot -Directory | Where-Object { $_.Name -notmatch '^\.' -and $_.Name -notin @('tools','scratch','data','logs') })) {
        foreach ($doc in @('Architecture.md','Requirements.md','Implementation.md','install\Installation.md','README.md','docs\Architecture.md','docs\Requirements.md','docs\Implementation.md','docs\CM_POLICIES.md','docs\Proposals\*.md')) {
          $definition.Data += Join-Path $repository.FullName $doc
        }
      }
    }
    if ($id -eq 'tools') {
      foreach ($location in @(Get-LcmToolScanLocations)) {
        $definition.Data += Join-Path (Join-Path $WorkspaceRoot $location.Path) $location.Filter
      }
      $definition.Data += Join-Path $WorkspaceRoot 'LCM_AI\docs\Requirements.md'
    }
    $definition.Presentation = $common + @($definition.Presentation | ForEach-Object { Join-Path $root $_ }) + @($definition.Renderer)
    if ($id -eq 'inventory') {
      # These are the same documents cached by the existing inventory renderer.
      foreach ($repo in @('LCM_Inventory','Installation_LCD','LCM_AI','SystemConfiguration','BackgroundModifier','VolumeInventory','HaSSD06','HaSSD06_Inventory','AuthorizeMasterUser','LCM_Shared','Git_Repositories')) {
        $repoRoot = if ($repo -eq 'Git_Repositories') { $WorkspaceRoot } else { Join-Path $WorkspaceRoot $repo }
        foreach ($doc in @('Architecture.md','Requirements.md','Implementation.md','install\Installation.md','Installation.md','README.md','docs\Architecture.md','docs\Requirements.md','docs\Implementation.md','docs\CM_POLICIES.md')) {
          $definition.Data += Join-Path $repoRoot $doc
        }
      }
    }
    $definition.Source = if ($id -eq 'tools') { @($definition.Data | Where-Object { $_ -notlike '*\data\tools\tools.db' }) } else { $definition.Data }
  }
  return $definitions
}

function Get-LcmDisplayRegistry {
  <#
  .SYNOPSIS
    CRP-410: the standard displays of the registry export (data/tools/standard_displays.json; generated from tools.db
    table standard_displays by tools/lcm_display_registry.py on every store write).
  #>
  [CmdletBinding()]
  param([string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))
  $path = Join-Path $WorkspaceRoot 'LCM_Inventory\data\tools\standard_displays.json'
  if (-not (Test-Path -LiteralPath $path -PathType Leaf)) {
    # a workspace without its own export (e.g. a test fixture) uses the registry of this module's workspace
    $path = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\data\tools\standard_displays.json'))
  }
  if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { throw "Display registry export missing: $path (run sync_tool_catalog_db.py --action sync)." }
  return @((Get-Content -LiteralPath $path -Raw -Encoding utf8 | ConvertFrom-Json).displays)
}

function Test-LcmDisplayId {
  <#
  .SYNOPSIS
    CRP-410: true when the id (or display alias) is registered.
  #>
  [CmdletBinding()]
  param([Parameter(Mandatory)][string]$DisplayId, [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))
  foreach ($display in @(Get-LcmDisplayRegistry -WorkspaceRoot $WorkspaceRoot)) {
    if ($display.display_id -eq $DisplayId -or $DisplayId -in @($display.display_aliases)) { return $true }
  }
  return $false
}

function Get-LcmDisplayFingerprint {
  [CmdletBinding()]
  param([string[]]$Paths)
  $records = foreach ($path in $Paths) {
    $recursive = $path -match '\\(?:docs\\Proposals|data\\proposals\\plans)\\\*\.md$'
    $directory = [IO.Path]::GetDirectoryName($path)
    $leaf = [IO.Path]::GetFileName($path)
    $files = @(
      if ($leaf.Contains('*') -or $leaf.Contains('?')) {
        if ([IO.Directory]::Exists($directory)) {
          $search = if ($recursive) { [IO.SearchOption]::AllDirectories } else { [IO.SearchOption]::TopDirectoryOnly }
          [IO.Directory]::EnumerateFiles($directory, $leaf, $search)
        }
      } elseif ([IO.File]::Exists($path)) {
        $path
      }
    )
    if (-not $files.Count) { "MISSING:$path"; continue }
    foreach ($file in $files | Sort-Object) {
      $hash = [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData([IO.File]::ReadAllBytes($file)))
      "${file}:$hash"
    }
  }
  $bytes = [Text.Encoding]::UTF8.GetBytes(($records -join "`n"))
  [Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)).ToLowerInvariant()
}

Export-ModuleMember -Function Get-LcmDisplayDefinitions, Get-LcmDisplayFingerprint, Get-LcmDisplayRegistry, Test-LcmDisplayId
