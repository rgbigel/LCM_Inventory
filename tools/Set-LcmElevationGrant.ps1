<#
.SYNOPSIS
  Elevation permissions and agent activation (CRP-511): runs tools/lcm_elevation.py with the registered Python.
.DESCRIPTION
  Module: Set-LcmElevationGrant
  Purpose: Entry for the DO daemon and the operator; changes need an elevated process.
  Path: LCM_Inventory/tools/Set-LcmElevationGrant.ps1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2026-12-31 21:00:00
.EXAMPLE
  pwsh -File Set-LcmElevationGrant.ps1 activate --name 'Claude Code' --dialog --use
.NOTES
  PREREQUISITES: runtime python in tools.db; Administrator for every action except list.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
if ($args.Count -eq 0 -or $args[0] -in '-h', '-?', '-Help') { $forward = @('--help') } else { $forward = $args }
& (Get-LcmRuntimePath -Key 'python') -I (Join-Path $PSScriptRoot 'lcm_elevation.py') @forward
exit $LASTEXITCODE
