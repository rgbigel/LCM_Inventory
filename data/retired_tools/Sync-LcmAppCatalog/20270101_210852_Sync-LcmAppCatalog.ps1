<#
.SYNOPSIS
    Compiles and synchronizes the machine-readable LCM App Catalog (tables apps / app_constituents / app_contracts of
    LCM_Inventory proposals.db) across repositories.
.DESCRIPTION
    Module: tools/Sync-LcmAppCatalog.ps1
    Authors: Rolf, LCM_AI Engine, Claude
    Version: 11.0.0
    Date: 2026-12-29 18:45:17
    Implementation Choices (CRP-398 T4): the catalog functions live in modules/LcmAppCatalog.psm1; the store is the
    catalog table set of proposals.db (data/catalog/apps.json retired).
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Target repository to sync (defaults to all workspace repos)')]
    [string]$Repo = '',

    [Parameter(Mandatory = $false, HelpMessage = 'Workspace root directory')]
    [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))),

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " SYNC LCM APP CATALOG (Sync-LcmAppCatalog)" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "SYNOPSIS:" -ForegroundColor Yellow
    Write-Host "  Scans tripartite documentation (Architecture, Requirements, Implementation) and DOX"
    Write-Host "  headers across repositories to compile a zero-drift machine-readable catalog (tables apps,"
    Write-Host "  app_constituents, app_contracts of LCM_Inventory proposals.db)."
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor Yellow
    Write-Host "  pwsh LCM_Inventory/tools/Sync-LcmAppCatalog.ps1 [[-Repo] <str>] [-WorkspaceRoot <str>] [-h]"
    Write-Host ""
    Write-Host "PARAMETERS:" -ForegroundColor Yellow
    Write-Host "  -Repo          : Target repository to scan (optional, scans all if omitted)"
    Write-Host "  -WorkspaceRoot : Workspace root directory (default: $([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))"
    Write-Host "  -Help (-h, -?) : Displays this help screen"
    Write-Host "==========================================================================" -ForegroundColor Cyan
    return
}

$modulePath = Join-Path $PSScriptRoot '..\modules\LcmAppCatalog.psm1'
Import-Module -Name $modulePath -Force

$catalog = Sync-LcmAppCatalog -Repo $Repo -WorkspaceRoot $WorkspaceRoot
Format-LcmAppsTable -WorkspaceRoot $WorkspaceRoot
