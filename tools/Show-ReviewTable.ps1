<#
.SYNOPSIS
  Steps through the review table of an item (CRP-518).
.DESCRIPTION
  Module: Show-ReviewTable
  Purpose: Entry for ShowCM and the operator: runs tools/lcm_review_table.py with the registered Python.
  Path: LCM_Inventory/tools/Show-ReviewTable.ps1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2026-12-31 22:30:00
.EXAMPLE
  pwsh -File Show-ReviewTable.ps1 -Item CRP-518
.NOTES
  PREREQUISITES: runtime python in tools.db. No administrator rights.
#>
[CmdletBinding()]
param(
  [string]$Item,
  [Alias('h', '?')]
  [switch]$Help
)
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help -or -not $Item) {
  Get-Help $PSCommandPath -Full
  exit 0
}
Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
& (Get-LcmRuntimePath -Key 'python') -I (Join-Path $PSScriptRoot 'lcm_review_table.py') run --item $Item
$code = $LASTEXITCODE
if (-not [Console]::IsInputRedirected) { $null = Read-Host 'Press Enter to close' }
exit $code
