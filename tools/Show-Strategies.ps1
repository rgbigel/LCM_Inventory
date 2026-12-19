<#
.SYNOPSIS
    Renders and launches the LCM Strategy Engine UI.

.DESCRIPTION
    Compiles strategies from proposals.db (tables strategies / strategy_crps, CRP-358) and the proposals into
    data/artifacts/ShowStrategies.html and launches it on the interactive desktop.

.PARAMETER NoLaunch
    Suppresses browser launch and only renders the artifact.

.PARAMETER Help
    Displays parameter documentation and usage syntax.

.EXAMPLE
    pwsh -File tools/Show-Strategies.ps1

.NOTES
    Module: tools/Show-Strategies.ps1
    Purpose: Renders the Strategy Engine standard display (display id strategies) and opens it through the daemon.
    Path: LCM_Inventory/tools/Show-Strategies.ps1
    Authors: Rolf, Claude
    Version: 10.8.1
    Date: 2026-12-19 18:48:06
    Implementation Choices (CRP-382 S4): the page is a data-free template (render only on a format change); strategies
    and ledger come live from the data service (views strategies, proposals) through /displays/data/strategies. The
    display opens through the daemon (Open-LcmStandardDisplay) instead of the file.
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $false)]
    [switch]$NoLaunch,

    [Parameter(Mandatory = $false)]
    [Alias('h')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
    Get-Help -Detailed $PSCommandPath
    return
}

$repoRoot = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$templatePath = Join-Path $repoRoot 'assets\ShowStrategies.html'
$artifactDir = Join-Path $repoRoot 'data\artifacts'
$artifactPath = Join-Path $artifactDir 'ShowStrategies.html'

if (-not (Test-Path -LiteralPath $artifactDir)) {
    New-Item -Path $artifactDir -ItemType Directory -Force | Out-Null
}

# CRP-382 S4: data-free template; strategies and ledger come from the data service (views strategies, proposals)
$payloadJson = '{"strategies":[],"proposals":[]}'
$templateContent = Get-Content -LiteralPath $templatePath -Raw -Encoding utf8

$renderedHtml = $templateContent.Replace(
    '<script id="lcm-strategies-data" type="application/json">{}</script>',
    "<script id=`"lcm-strategies-data`" type=`"application/json`">$payloadJson</script>"
)

[System.IO.File]::WriteAllText($artifactPath, $renderedHtml, [System.Text.UTF8Encoding]::new($false))

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " LCM STRATEGY DASHBOARD COMPILED" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " Artifact : $artifactPath" -ForegroundColor Green
Write-Host " Data      : live (data service views strategies, proposals)" -ForegroundColor Gray

if (-not $NoLaunch) {
    # CRP-382 S4: through the daemon (live data needs the served page), not the file
    Import-Module -Name (Join-Path $repoRoot 'modules\LcmStandardDisplay.psm1') -Force
    Open-LcmStandardDisplay -DisplayId strategies
}

