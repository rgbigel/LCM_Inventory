<#
Module: LcmPackageVersion
Purpose: Validate that every versioned component of an LCM core repository declares the LCM method version (major.minor).
Path: modules/LcmPackageVersion.psm1
Authors: Rolf, Copilot, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
Implementation Choices (CRP-405): the LCM method version is major.minor (authority LCM_AI/.agents/version.json);
  every component header (Version line within the first 30 lines) of LCM_AI, LCM_Inventory, LCM_Shared,
  LCM_Supervision and General_Tools declares M.m.p with the method M.m; the patch digit is the component's own.
  Replaces the CRP-342/BUG-342 rule that the LCM_AI main documents declare the maximum component version.
  Exempt: scratch, administrative data and logs, proposal bundles, templates (versions of scaffolded repositories),
  historical snapshots, the authority file itself, the session state .agents/ACTIVE_SESSION.md, and top-level JSON "version" keys (format versions such as the
  VS Code tasks schema 2.0.0; component versions of JSON files live in their meta block).
Implementation Choices (CRP-398 / BUG-407 completion): the document templates under docs/DataDesign-Proposals/blobs/templates/ are
  templates too (their Version line is the placeholder {{LcmVersion}}) and exempt.
Caveats: the workspace root is the parent folder of the resolved repository path (relative paths resolve against the current location); the method version is read from the working
  tree of LCM_AI also when the index of another repository is checked.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$script:LcmCoreRepositories = @('LCM_AI', 'LCM_Inventory', 'LCM_Shared', 'LCM_Supervision', 'LCM_Supervision_Inventory', 'General_Tools')
$script:LcmVersionExemptPaths = @(
  ':!data', ':!scratch', ':!logs', ':!templates', ':!docs/Proposals', ':!docs/Optimizations', ':!docs/Logs',
  ':!docs/LCM_Rules*', ':!docs/DataDesign-Proposals/blobs/templates', ':!.copilot/History', ':!.copilot/Logs', ':!.agents/version.json', ':!.agents/ACTIVE_SESSION.md'
)

function Test-LcmCoreRepository {
  [CmdletBinding()]
  param([Parameter(Mandatory)][string]$RepositoryName)
  return ($script:LcmCoreRepositories -contains $RepositoryName)
}

function Get-LcmMethodVersion {
  [CmdletBinding()]
  param([Parameter(Mandatory)][string]$WorkspaceRoot)
  $path = Join-Path $WorkspaceRoot 'LCM_AI\.agents\version.json'
  if (-not (Test-Path -LiteralPath $path)) { throw "LCM method version authority not found: $path" }
  $raw = [string](Get-Content -LiteralPath $path -Raw | ConvertFrom-Json).version
  $match = [regex]::Match($raw, '^\s*v?(?<major>\d+)\.(?<minor>\d+)(?:\.\d+)?\s*$')
  if (-not $match.Success) { throw "Invalid LCM method version '$raw' in $path" }
  return ('{0}.{1}' -f $match.Groups['major'].Value, $match.Groups['minor'].Value)
}

function Get-LcmComponentVersion {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][string]$RepositoryPath,
    [switch]$WorkingTree
  )
  $arguments = @('-C', $RepositoryPath, 'grep', '-n', '-I', '-E')
  if (-not $WorkingTree) { $arguments += '--cached' }
  $arguments += @('^[[:space:]#*]*"?[Vv]ersion"?[[:space:]]*:', '--', '.')
  $arguments += $script:LcmVersionExemptPaths
  $lines = @(& git @arguments)
  if ($LASTEXITCODE -gt 1) { throw "Unable to scan component versions in '$RepositoryPath'." }
  foreach ($line in $lines) {
    if ($line -notmatch '^(?<path>.+?):(?<line>\d+):(?<text>.*)$') { continue }
    $path = $Matches.path
    $lineNumber = [int]$Matches.line
    $text = $Matches.text
    if ($lineNumber -gt 30) { continue }
    if ($path -like '*.json' -and $text -match '^\s{0,2}"version"\s*:') { continue }
    $parsed = [regex]::Match($text, '^\s*(?:[#*]+\s*)?["*]*[Vv]ersion["*]*\s*:\s*["''`vV]*(?<version>\d+\.\d+\.\d+)(?:-[A-Za-z0-9.]+)?(?:["''`]*\s*,?\s*)$')
    if (-not $parsed.Success) { throw "Invalid component version metadata: $line" }
    [pscustomobject]@{ Path = $path; Line = $lineNumber; Version = $parsed.Groups['version'].Value }
  }
}

function Assert-LcmPackageVersion {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][string]$RepositoryPath,
    [switch]$WorkingTree,
    [string]$MethodVersion = ''
  )
  # Callers pass relative repository names (Submit-ReviewResult: 'LCM_AI'); resolve before deriving the workspace root.
  $RepositoryPath = (Resolve-Path -LiteralPath $RepositoryPath).Path
  if (-not $MethodVersion) { $MethodVersion = Get-LcmMethodVersion -WorkspaceRoot (Split-Path $RepositoryPath -Parent) }
  $components = @(Get-LcmComponentVersion -RepositoryPath $RepositoryPath -WorkingTree:$WorkingTree)
  if (-not $components.Count) { throw "No component version metadata found in '$RepositoryPath'." }
  $outside = @($components | Where-Object { -not $_.Version.StartsWith("$MethodVersion.") })
  if ($outside.Count) {
    $sample = @($outside | Select-Object -First 10 | ForEach-Object { '{0}:{1} ({2})' -f $_.Path, $_.Line, $_.Version }) -join ', '
    throw "LCM VERSION GATE BLOCKED: $($outside.Count) component(s) of '$(Split-Path $RepositoryPath -Leaf)' declare a version outside the LCM method version $MethodVersion (RULE-REV-007): $sample. Align them to $MethodVersion.<patch> before review."
  }
  $maximum = @($components | ForEach-Object { [version]$_.Version } | Sort-Object -Descending)[0]
  [pscustomobject]@{
    MethodVersion  = $MethodVersion
    Version        = $maximum.ToString()
    ComponentCount = $components.Count
    Source         = if ($WorkingTree) { 'WorkingTree' } else { 'Index' }
  }
}

Export-ModuleMember -Function Assert-LcmPackageVersion, Get-LcmComponentVersion, Get-LcmMethodVersion, Test-LcmCoreRepository
