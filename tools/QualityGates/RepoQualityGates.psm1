<#
Module: RepoQualityGates.psm1
Purpose: Backward-compatibility shim forwarding to LCM_QualityGates.psm1
Path: tools/QualityGates/RepoQualityGates.psm1
Authors: LCM Governance
Version: 11.0.0
Date: 2026-12-29 18:45:17
#>

$canonicalModule = Join-Path $PSScriptRoot 'LCM_QualityGates.psm1'
if (Test-Path -LiteralPath $canonicalModule) {
  . $canonicalModule
}
else {
  throw "Cannot locate canonical module: $canonicalModule"
}

