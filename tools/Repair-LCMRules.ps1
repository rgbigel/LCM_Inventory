<#
.SYNOPSIS
    Reconciles the LCM rule link (.agents -> LCM_AI/.agents, relative symlink) and its .gitignore entry across repositories.
.DESCRIPTION
    Module: tools/Repair-LCMRules.ps1
    Authors: Rolf, LCM_AI Engine, Claude (Anthropic)
    Version: 10.8.2
    Date: 2026-12-14 00:00:00
    Implementation Choices (BUG-407): the rule link of a repository is the whole '.agents' folder as a relative
             directory symlink '..\LCM_AI\.agents' (a mounted Macrium baseline resolves it inside the image). A
             link or a link with another target is replaced by that symlink; a physical '.agents' folder is
             reported and never deleted (the former '.agents\rules' layout deleted the physical folder, which now is
             LCM_AI's own rule source behind the link). The .gitignore entry is '.agents' without trailing slash:
             a trailing-slash pattern matches only directories, and git sees a symlink as a file.
.NOTES
    Caveats: creating a symlink needs Windows Developer Mode or the SeCreateSymbolicLinkPrivilege.
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Specific target repository name or path to repair rules in')]
    [string]$TargetRepository,

    [Parameter(Mandatory = $false, HelpMessage = 'Repair the rule link across all repositories in the workspace')]
    [switch]$All,

    [Parameter(Mandatory = $false, HelpMessage = 'Root workspace directory containing governed repositories')]
    [string]$WorkspaceRoot = (Split-Path -Path (Split-Path -Path $PSScriptRoot -Parent) -Parent),

    [Parameter(Mandatory = $false, HelpMessage = 'Simulate repair operations without making link or file changes')]
    [switch]$DryRun,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help) {
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host ' REPAIR LCM RULE LINKS (Repair-LCMRules)' -ForegroundColor Cyan
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host 'SYNOPSIS:' -ForegroundColor Yellow
    Write-Host '  Makes .agents of each repository the relative symlink ..\LCM_AI\.agents and keeps it git-ignored.'
    Write-Host ''
    Write-Host 'USAGE:' -ForegroundColor Yellow
    Write-Host '  pwsh LCM_Inventory/tools/Repair-LCMRules.ps1 [[-TargetRepository] <str>] [-All] [-WorkspaceRoot <str>] [-DryRun] [-h]'
    Write-Host ''
    Write-Host 'PARAMETERS:' -ForegroundColor Yellow
    Write-Host '  -TargetRepository : Specific target repository to repair'
    Write-Host '  -All              : Repair the rule link across all repositories'
    Write-Host '  -WorkspaceRoot    : Root workspace directory (default: parent of LCM_Inventory)'
    Write-Host '  -DryRun           : Simulate repair without making changes'
    Write-Host '  -Help (-h, -?)    : Displays this help screen'
    Write-Host '==========================================================================' -ForegroundColor Cyan
    return
}

$canonicalAgents = Join-Path $WorkspaceRoot 'LCM_AI\.agents'
if (-not (Test-Path -LiteralPath (Join-Path $canonicalAgents 'rules'))) {
    throw "Canonical rule source not found: $canonicalAgents\rules"
}
$canonicalFull = (Get-Item -LiteralPath $canonicalAgents -Force).FullName.TrimEnd('\')
$relativeTarget = '..\LCM_AI\.agents'

$childDirs = @(Get-ChildItem -Path $WorkspaceRoot -Directory | Where-Object {
    $_.Name -notmatch '^\.' -and
    $_.Name -ne 'LCM_AI' -and
    (Test-Path (Join-Path $_.FullName '.git'))
})

if (-not $All -and [string]::IsNullOrWhiteSpace($TargetRepository)) {
    Write-Host 'Please specify a -TargetRepository <Name> or pass -All to reconcile all governed repositories.' -ForegroundColor Yellow
    return
}

if (-not [string]::IsNullOrWhiteSpace($TargetRepository)) {
    $childDirs = @($childDirs | Where-Object { $_.Name -like "*$TargetRepository*" })
    if ($childDirs.Count -eq 0) {
        throw "Target repository '$TargetRepository' not found under $WorkspaceRoot."
    }
}

$modeText = if ($DryRun) { 'SIMULATION / DRY-RUN' } else { 'ACTIVE REPAIR' }
Write-Host '==========================================================================================' -ForegroundColor Cyan
Write-Host ' LCM Rule Link Reconciliation (.agents -> ..\LCM_AI\.agents)' -ForegroundColor Cyan
Write-Host (' Mode: {0}' -f $modeText) -ForegroundColor Cyan
Write-Host '==========================================================================================' -ForegroundColor Cyan

$repairedCount = 0
$refusedCount = 0

foreach ($dir in $childDirs) {
    $repoName = $dir.Name
    $repoPath = $dir.FullName
    $actionsTaken = @()

    Write-Host ''
    Write-Host ('--> Processing Repository: {0}' -f $repoName) -ForegroundColor Yellow

    # 1. The rule link .agents
    $linkPath = Join-Path $repoPath '.agents'
    $needsLink = $true
    if (Test-Path -LiteralPath $linkPath) {
        $item = Get-Item -LiteralPath $linkPath -Force
        $isLink = $item.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint)
        if ($isLink) {
            $rawTarget = [string](@($item.Target)[0])
            $resolved = [System.IO.Path]::GetFullPath($rawTarget, $repoPath).TrimEnd('\')
            if (('SymbolicLink' -eq $item.LinkType) -and ($resolved -ieq $canonicalFull) -and -not [System.IO.Path]::IsPathRooted($rawTarget)) {
                $needsLink = $false
            } else {
                Write-Host ('    [!] Replacing {0} -> {1}' -f $item.LinkType, $rawTarget) -ForegroundColor Yellow
                if (-not $DryRun) { $item.Delete() }
                $actionsTaken += ('Removed {0} {1}' -f $item.LinkType, $rawTarget)
            }
        } else {
            Write-Host '    [REFUSED] .agents is a physical folder; move its content into LCM_AI/.agents and rerun.' -ForegroundColor Red
            $refusedCount++
            $needsLink = $false
        }
    }
    if ($needsLink) {
        Write-Host ('    [+] Creating relative symlink .agents -> {0}' -f $relativeTarget) -ForegroundColor Green
        if (-not $DryRun) {
            $null = New-Item -ItemType SymbolicLink -Path $linkPath -Target $relativeTarget
        }
        $actionsTaken += 'Created .agents relative symlink'
    }

    # 2. .gitignore entry without trailing slash (matches the symlink)
    $gitignorePath = Join-Path $repoPath '.gitignore'
    $giContent = if (Test-Path -LiteralPath $gitignorePath) { [System.IO.File]::ReadAllText($gitignorePath) } else { '' }
    if ($giContent -match '(?m)^/?\.agents/[ \t]*\r?$') {
        if (-not $DryRun) {
            $giContent = [regex]::Replace($giContent, '(?m)^(/?)\.agents/([ \t]*\r?)$', '$1.agents$2')
            [System.IO.File]::WriteAllText($gitignorePath, $giContent, [System.Text.UTF8Encoding]::new($false))
        }
        $actionsTaken += 'Changed .gitignore entry .agents/ to .agents'
    } elseif ($giContent -notmatch '(?m)^/?\.agents[ \t]*\r?$') {
        if (-not $DryRun) {
            $lf = [string][char]10
            if ((0 -lt $giContent.Length) -and -not $giContent.EndsWith($lf)) { $giContent += $lf }
            $giContent += '# LCM Local Governance Link' + $lf + '.agents' + $lf
            [System.IO.File]::WriteAllText($gitignorePath, $giContent, [System.Text.UTF8Encoding]::new($false))
        }
        $actionsTaken += 'Added .agents to .gitignore'
    }

    if ($actionsTaken.Count -gt 0) {
        $repairedCount++
        Write-Host ('    Summary: {0}' -f ($actionsTaken -join ', ')) -ForegroundColor Cyan
    } else {
        Write-Host '    Status: Already in full compliance (no action required).' -ForegroundColor Green
    }
}

Write-Host ''
Write-Host '==========================================================================================' -ForegroundColor Cyan
Write-Host (' Reconciliation Complete. {0} repository(ies) updated, {1} refused.' -f $repairedCount, $refusedCount) -ForegroundColor Green
Write-Host '==========================================================================================' -ForegroundColor Cyan
if (0 -lt $refusedCount) { exit 1 }
