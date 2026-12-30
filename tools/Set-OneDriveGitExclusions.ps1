<#
.SYNOPSIS
  Marks .git folders inside OneDrive as system folders to prevent sync conflicts.
.DESCRIPTION
  Module: Set-OneDriveGitExclusions.ps1
  Purpose: Applies system attributes (+s) to repository folders inside OneDrive to keep them ignored by sync.
  Path: LCM_Inventory/tools/Set-OneDriveGitExclusions.ps1
  Authors: Rolf, Workspace_AI Engine
  Version: 11.0.0
  Date: 2026-08-25 00:00:00
.PARAMETER OneDriveRoot
  Path to OneDrive root. Defaults to D:\OneDrive.
.PARAMETER Help
  Displays parameter reference.
.EXAMPLE
  pwsh tools/Set-OneDriveGitExclusions.ps1 -h
.EXAMPLE
  pwsh tools/Set-OneDriveGitExclusions.ps1
#>

[CmdletBinding()]
param(
  [string]$OneDriveRoot = "D:\OneDrive",
  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " ONEDRIVE GIT EXCLUSION SETTER (v1.1.0)" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS: Marks .git folders as system files to prevent OneDrive locking."
  return
}

$patterns = @(".git", ".editorconfig", ".gitattributes", ".gitignore")
$count = 0

if (Test-Path $OneDriveRoot) {
  Get-ChildItem -Path $OneDriveRoot -Recurse -Force -ErrorAction SilentlyContinue |
    Where-Object { $patterns -contains $_.Name } |
    ForEach-Object {
      attrib +s "$($_.FullName)" 2>$null
      $count++
    }
}

Write-Host "✓ Applied system exclusions to $count git items in $OneDriveRoot." -ForegroundColor Green
