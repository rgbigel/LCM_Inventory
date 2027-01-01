<#
.SYNOPSIS
    Launches a governed BCR review from the writable Macrium Reflect baseline.
.DESCRIPTION
    Prepares the F: Macrium image baseline, validates the operator-owned _LCM
    profile, records exact lifecycle review metadata, and opens _LCM.

    Module: Invoke-MacriumBcrReview
    Purpose: Opens or reuses the governed Macrium BCR window and records the exact lifecycle review state.
    Path: LCM_Inventory/tools/Invoke-MacriumBcrReview.ps1
    Authors: Rolf, LCM_AI Engine, Claude
    Version: 11.0.1
    Date: 2027-01-01 09:12:53
    Implementation Choices (CRP-397): BCR runs at any time, with or without an item; the ID is only the window
    title (a bare number is accepted like CRP-/BUG-nnn); the refusal of items outside verified/in_review is removed
    (operator 2026-12-10); the ledger moves verified -> in_review only when a verified item is reviewed. -Drive,
    -Image, -UseDrive (CRP-461, replaced -Unpin) and -ListBaselines select the baseline (Invoke-MacriumDailyBcrBaseline.ps1).
.PARAMETER CRP
    Optional identifier of the CRP or BUG under review (CRP-309, BUG-402 or a bare number); only the window title.
.PARAMETER RepositoryName
    Target repository containing the review changes (Default: LCM_Inventory).
.PARAMETER BaseCommit
    Base commit to compare against (Default: HEAD).
.PARAMETER NoLaunch
    Mounts baseline and records metadata without launching Beyond Compare.
.PARAMETER LifecycleManaged
    Indicates the invocation is dispatched through proposal lifecycle gating.
.PARAMETER NewBaseline
    Mounts the selected image again even if it is already mounted (nothing is dismounted, CRP-397).
.PARAMETER Drive
    Uses and pins the baseline mounted on this drive (e.g. G:) until -Unpin.
.PARAMETER Image
    Uses and pins this image (full path, file name or backup date yyyy-MM-dd).
.PARAMETER Unpin
    Clears the baseline pin.
.PARAMETER ListBaselines
    Lists the mounted baselines and exits.
.PARAMETER CandidateDrives
    Acceptable drive letters for mounting baseline partition (Default: F, G, H, I).
.PARAMETER MountTimeoutSeconds
    Timeout in seconds for drive mount operations (Default: 120).
.PARAMETER Help
    Displays this parameter documentation and usage syntax.
.EXAMPLE
    pwsh tools/Invoke-MacriumBcrReview.ps1 -CRP CRP-309
#>

[CmdletBinding()]
param(
  [Parameter(Mandatory = $false)]
  [ValidatePattern('^(?:(?:CRP|BUG)-\d+|\d+)?$')]
  [string]$CRP = '',

  [Parameter(Mandatory = $false)]
  [string]$RepositoryName = 'LCM_Inventory',

  [Parameter(Mandatory = $false)]
  [string]$BaseCommit = 'HEAD',

  [Parameter(Mandatory = $false)]
  [switch]$NoLaunch,

  [Parameter(Mandatory = $false)]
  [switch]$LifecycleManaged,

  [Parameter(Mandatory = $false)]
  [switch]$NewBaseline,

  [Parameter(Mandatory = $false)]
  [string]$Drive = '',

  [Parameter(Mandatory = $false)]
  [string]$Image = '',

  [Parameter(Mandatory = $false)]
  [string]$UseDrive = '',

  [Parameter(Mandatory = $false)]
  [switch]$ListBaselines,

  [Parameter(Mandatory = $false)]
  [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

  [Parameter(Mandatory = $false)]
  [int]$MountTimeoutSeconds = 120,

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " INVOKE MACRIUM BCR REVIEW (Invoke-MacriumBcrReview)" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "Usage: pwsh tools/Invoke-MacriumBcrReview.ps1 [-CRP <CRP-ID|BUG-ID|nnn>]" -ForegroundColor Yellow
  Write-Host "            [-Drive <X:> | -Image <path|file|yyyy-MM-dd>] [-UseDrive <X:>] [-ListBaselines]" -ForegroundColor Yellow
  Write-Host "            [-RepositoryName <Repo>] [-BaseCommit <Commit>] [-NewBaseline]" -ForegroundColor Yellow
  Write-Host "            [-CandidateDrives <Drives>] [-MountTimeoutSeconds <Sec>]" -ForegroundColor Yellow
  Write-Host "            [-LifecycleManaged] [-NoLaunch] [-Help]" -ForegroundColor Yellow
  Write-Host "       MacriumBcrReview.cmd -CRP <CRP-ID|BUG-ID>" -ForegroundColor Yellow
  Write-Host "Uses the pinned or newest Macrium baseline (mounted on a free F:-I: drive when needed) and opens only the _LCM BCR profile."
  Write-Host "Examples: bcr | bcr 402 | bcr -Drive G: | bcr -Image 2026-12-09 | bcr -UseDrive F: | bcr -ListBaselines"
  return
}

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
$inventoryRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$proposalManagerPath = Join-Path $inventoryRoot 'modules\ProposalManager.psm1'
Import-Module -Name $proposalManagerPath -Force

# CRP-397: the item is optional and only names the review; a bare number resolves to its CRP-/BUG-nnn identity
$proposal = $null
if (-not [string]::IsNullOrWhiteSpace($CRP)) {
  $store = Get-ProposalStore
  $numericId = 0
  if ([int]::TryParse(($CRP -replace '^(?:CRP|BUG)-', ''), [ref]$numericId)) {
    $proposal = @($store.proposals | Where-Object { [int]$_.id -eq $numericId }) | Select-Object -First 1
  }
  if ($null -eq $proposal) {
    throw "No lifecycle proposal matches '$CRP'."
  }
  $kind = if ($proposal.PSObject.Properties['cr_id'] -and [string]$proposal.cr_id -like 'BUG*') { 'BUG' } else { 'CRP' }
  $CRP = '{0}-{1:D3}' -f $kind, [int]$proposal.id
}
$reviewName = if ([string]::IsNullOrWhiteSpace($CRP)) { 'BCR' } else { $CRP }

# CRP-524: the root repository is the workspace root itself, not a folder below it.
$repositoryPath = if ($RepositoryName -eq (Split-Path -Leaf $workspaceRoot)) { $workspaceRoot } else { Join-Path $workspaceRoot $RepositoryName }
if (-not (Test-Path -LiteralPath (Join-Path $repositoryPath '.git'))) {
  throw "Repository '$RepositoryName' is not available for BCR review."
}

$commitOutput = @(git -C $repositoryPath rev-parse --verify $BaseCommit 2>$null)
$commit = if ($commitOutput.Count -gt 0) { [string]$commitOutput[0] } else { '' }
if ([string]::IsNullOrWhiteSpace($commit)) {
  if ($BaseCommit -ne 'HEAD') {
    throw "Base commit '$BaseCommit' cannot be resolved in '$RepositoryName'."
  }
  $commit = 'INITIAL_UNCOMMITTED'
  Write-Host "Repository '$RepositoryName' has no HEAD commit; opening initial-repository BCR against the absent baseline scope." -ForegroundColor Yellow
}

$baselineTool = Join-Path $PSScriptRoot 'Invoke-MacriumDailyBcrBaseline.ps1'
$baselineArgs = @{
  ReviewScope = $reviewName
  NewBaseline = $NewBaseline
  Drive = $Drive
  Image = $Image
  UseDrive = $UseDrive
  ListBaselines = $ListBaselines
  CandidateDrives = $CandidateDrives
  MountTimeoutSeconds = $MountTimeoutSeconds
  Confirm = $false
}
if ($NoLaunch) {
  $baselineArgs.NoLaunchReview = $true
}
$baseline = & $baselineTool @baselineArgs
if ($ListBaselines) {
  return $baseline
}

$metadataDirectory = Join-Path $inventoryRoot "scratch\BC_Review\$reviewName"
if (-not (Test-Path -LiteralPath $metadataDirectory)) {
  New-Item -ItemType Directory -Path $metadataDirectory -Force | Out-Null
}
$metadataPath = Join-Path $metadataDirectory '.lcm_review.json'
$existingMetadata = if (Test-Path -LiteralPath $metadataPath) {
  Get-Content -LiteralPath $metadataPath -Raw -Encoding utf8 | ConvertFrom-Json
} else {
  $null
}
$baselineImage = if (-not [string]::IsNullOrWhiteSpace([string]$baseline.ImagePath)) {
  [string]$baseline.ImagePath
} elseif ($null -ne $existingMetadata -and $existingMetadata.PSObject.Properties['BaselineImage']) {
  [string]$existingMetadata.BaselineImage
} else {
  ''
}
[ordered]@{
  RepositoryName = $RepositoryName
  RepositoryPath = $repositoryPath
  BaseCommit = $commit
  BaselineKind = 'MacriumReflect'
  BaselineImage = $baselineImage
  BaselineIdentity = if ($baseline.PSObject.Properties['BaselineIdentity']) { [string]$baseline.BaselineIdentity } else { '' }
  MountedDrive = $baseline.MountedDrive
  Profile = '_LCM'
  ReviewIdentity = $reviewName
  ReviewType = if ($null -ne $proposal) { 'Lifecycle' } else { 'Adhoc' }
  CRP = $CRP
  ReusedExistingReviewWindow = $baseline.ReusedExistingReviewWindow -eq $true
  SessionStartedAt = (Get-Date).ToString('o')
} | ConvertTo-Json -Depth 4 | Set-Content -LiteralPath $metadataPath -Encoding UTF8

if (-not [string]::IsNullOrWhiteSpace($baselineImage)) {
  $imgLeaf = Split-Path $baselineImage -Leaf
  Write-Host "`n[BCR] Macrium Baseline Image: $imgLeaf" -ForegroundColor Green
  Write-Host "      Full Path             : $baselineImage" -ForegroundColor Green
  Write-Host "      Mounted Drive         : $($baseline.MountedDrive)`n" -ForegroundColor Green
}

if ($null -ne $proposal -and -not $LifecycleManaged -and -not $NoLaunch -and [string]$proposal.state -eq 'verified') {
  $store = Get-ProposalStore
  $reviewedProposal = Move-LcmProposalLifecycleState -Id $proposal.id -State 'in_review' `
    -Details "Macrium BCR review reused for $CRP." -Store $store -SkipPersist
  $reviewedProposal | Add-Member -NotePropertyName 'bcr_initiated_at' -NotePropertyValue (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') -Force
  $reviewedProposal | Add-Member -NotePropertyName 'bcr_disposition' -NotePropertyValue $null -Force
  $reviewedProposal | Add-Member -NotePropertyName 'bcr_scope' -NotePropertyValue $CRP -Force
  Set-ProposalStore -Store $store
}

[PSCustomObject]@{
  CRP = $reviewName
  RepositoryName = $RepositoryName
  BaseCommit = $commit
  BaselineKind = 'MacriumReflect'
  BaselineImage = $baselineImage
  BaselineImageFileName = if (-not [string]::IsNullOrWhiteSpace($baselineImage)) { Split-Path $baselineImage -Leaf } else { '' }
  MountedDrive = $baseline.MountedDrive
  Profile = '_LCM'
  ReviewMetadataPath = $metadataPath
  Launched = $baseline.Launched
  ReusedExistingReviewWindow = $baseline.ReusedExistingReviewWindow -eq $true
}
