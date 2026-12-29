[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [string]$RepositoryPath,

  [Parameter(Mandatory = $false)]
  [string]$BaseCommit = 'HEAD',

  [Parameter(Mandatory = $true)]
  [string]$InclusionManifest,

  [Parameter(Mandatory = $false)]
  [string]$ScratchRoot = (Join-Path (Split-Path $PSScriptRoot -Parent) 'scratch\Compact_BC_Review'),

  [switch]$Launch,

  [Alias('h', '?')]
  [switch]$Help
)

<#
.SYNOPSIS
    Prepares an explicit, read-only compact Beyond Compare review.
.DESCRIPTION
    Module: Invoke-CompactBCompareReview.ps1
    Purpose: Projects only manifest-selected files into scratch Baseline and Working roots,
             preserving each repository-relative path and never staging or editing live files.
    Path: tools/Invoke-CompactBCompareReview.ps1
    Authors: Rolf, GitHub Copilot
    Version: 10.8.0
    Date: 2026-10-13 00:00:00
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
  Get-Help -LiteralPath $PSCommandPath -Detailed
  return
}

$modulePath = Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\CompactBCompareReview.psm1'
Import-Module -Name $modulePath -Force
$reviewTree = New-CompactBCompareReviewTree -RepositoryPath $RepositoryPath -BaseCommit $BaseCommit -InclusionManifest $InclusionManifest -ScratchRoot $ScratchRoot
$reviewTree

if ($Launch) {
  $bcompare = 'D:\Tools\Beyond Compare 5\BCompare.exe'
  if (-not (Test-Path -LiteralPath $bcompare)) {
    throw "Beyond Compare executable not found: $bcompare"
  }
  Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmDoClient.psm1')
  Open-LcmDesktopTarget -Target $bcompare -Arguments ('"{0}" "{1}" /ro1 /ro2' -f $reviewTree.BaselinePath, $reviewTree.WorkingPath)
}
