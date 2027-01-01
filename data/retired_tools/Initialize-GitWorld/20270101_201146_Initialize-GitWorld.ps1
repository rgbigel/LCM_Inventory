<#
.SYNOPSIS
  Configures and standardizes child repositories in Git World for LCM hybrid operation.
.DESCRIPTION
  Module: tools/Initialize-GitWorld.ps1
  Purpose: Prepares detached or offloaded child repositories in Git World (e.g. D:\Git_World)
           so they can operate seamlessly under LCM governance when mounted into Git Root.
           1. Discovers all Git child repositories in Git World.
           2. Establishes the canonical .agents/rules link (relative directory symlink) back to LCM_AI.
           3. Ensures .gitignore entries isolate local governance links.
           4. Configures Git safe.directory to prevent dubious ownership warnings.
           Does NOT alter or replace existing repositories in Git Root.
  Path: LCM_Inventory/tools/Initialize-GitWorld.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
  Rule: RULE-PS-001 - RULE-PS-021, RULE-LCM-020
  Implementation Choices (BUG-407): the rules link is a directory symlink with a target relative to the link's
           folder (absolute only when Git World and the rule hub are on different drives), no Link: a
           mounted image resolves a relative link inside the image.
  Caveats: creating a symlink needs Windows Developer Mode or the SeCreateSymbolicLinkPrivilege.
#>

[CmdletBinding(SupportsShouldProcess = $true)]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Root path to Git World containing child repositories')]
    [string]$GitWorldRoot = 'D:\Git_World',

    [Parameter(Mandatory = $false, HelpMessage = 'Explicit canonical rules hub directory (defaults to machine Git_Root\LCM_AI\.agents\rules)')]
    [string]$CanonicalRulesHub = '',

    [Parameter(Mandatory = $false, HelpMessage = 'Configure Git global safe.directory for Git World')]
    [switch]$ConfigureGitSafeDirectory = $true,

    [Parameter(Mandatory = $false, HelpMessage = 'Force recreation of existing links')]
    [switch]$Force,

    [Parameter(Mandatory = $false, HelpMessage = 'Simulate actions without modifying files or links')]
    [switch]$DryRun,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($PSVersionTable.PSEdition -ne 'Core' -or $PSVersionTable.PSVersion.Major -lt 7) {
    throw 'Initialize-GitWorld.ps1 requires PowerShell 7 (pwsh.exe). Windows PowerShell (powershell.exe) is not supported.'
}

$scriptVersion = '10.0.0'
$scriptName = 'Initialize-GitWorld'

if ($Help) {
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host " LCM GIT WORLD ADJUSTMENT & TOPOLOGY TOOL (v$($scriptVersion))" -ForegroundColor Cyan
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host 'SYNOPSIS:' -ForegroundColor Yellow
    Write-Host '  Adjusts and pre-links child repositories in Git World so they can operate'
    Write-Host '  seamlessly under LCM governance without altering live Git Root.'
    Write-Host ''
    Write-Host 'USAGE:' -ForegroundColor Yellow
    Write-Host '  pwsh LCM_Inventory/tools/Initialize-GitWorld.ps1 [[-GitWorldRoot] <path>] [-CanonicalRulesHub <path>] [-Force] [-DryRun] [-h]'
    Write-Host ''
    Write-Host 'PARAMETERS:' -ForegroundColor Yellow
    Write-Host '  -GitWorldRoot                : Root containing child repositories (default: D:\Git_World)'
    Write-Host '  -CanonicalRulesHub           : Canonical rules directory in Git Root'
    Write-Host '  -ConfigureGitSafeDirectory   : Ensure git config --global safe.directory includes Git World (default: true)'
    Write-Host '  -Force                       : Recreate existing links if present'
    Write-Host '  -DryRun                      : Report proposed adjustments without executing changes'
    Write-Host '  -h, -Help, -?                : Displays this parameter reference'
    Write-Host '==========================================================================' -ForegroundColor Cyan
    return
}

# ------------------------------------------------------------------------------
# 1. Resolve Canonical Rules Hub from Git Root
# ------------------------------------------------------------------------------
if ([string]::IsNullOrWhiteSpace($CanonicalRulesHub)) {
    $contextModule = Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LCM_Context.psm1'
    if (Test-Path -LiteralPath $contextModule) {
        Import-Module -Name $contextModule -Force
        $gitRoot = Get-LcmMachineGitRoot
    } else {
        $gitRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    }
    $CanonicalRulesHub = Join-Path $gitRoot 'LCM_AI\.agents\rules'
}

if (-not (Test-Path -LiteralPath $CanonicalRulesHub -PathType Container)) {
    throw "Canonical Rules Hub was not found at: $($CanonicalRulesHub)"
}

if (-not (Test-Path -LiteralPath $GitWorldRoot -PathType Container)) {
    throw "Git World root directory was not found at: $($GitWorldRoot)"
}

Write-Host '==========================================================================' -ForegroundColor Cyan
Write-Host " LCM GIT WORLD ADJUSTMENT ENGINE (v$($scriptVersion))" -ForegroundColor Cyan
Write-Host " Git World Root    : $($GitWorldRoot)" -ForegroundColor Cyan
Write-Host " Canonical Hub     : $($CanonicalRulesHub)" -ForegroundColor Cyan
Write-Host " Mode              : $(if ($DryRun) { 'DRY RUN (Simulation)' } else { 'ACTIVE' })" -ForegroundColor Yellow
Write-Host '==========================================================================' -ForegroundColor Cyan

# ------------------------------------------------------------------------------
# 2. Configure Git safe.directory if requested
# ------------------------------------------------------------------------------
if ($ConfigureGitSafeDirectory) {
    $safePattern = "$($GitWorldRoot.Replace('\', '/'))/*"
    $existingSafe = @(git config --global --get-all safe.directory 2>$null)
    if ($existingSafe -notcontains $safePattern -and $existingSafe -notcontains '*') {
        if ($DryRun) {
            Write-Host "`n[DRY RUN] Would configure Git safe.directory: $($safePattern)" -ForegroundColor Yellow
        } else {
            Write-Host "`nConfiguring Git global safe.directory for Git World..." -ForegroundColor Yellow
            git config --global --add safe.directory "$($safePattern)"
            Write-Host "  [OK] Added safe.directory: $($safePattern)" -ForegroundColor Green
        }
    } else {
        Write-Host "`n[OK] Git safe.directory already encompasses Git World." -ForegroundColor Green
    }
}

# ------------------------------------------------------------------------------
# 3. Discover and Adjust Child Repositories in Git World
# ------------------------------------------------------------------------------
$childEntries = @(Get-ChildItem -LiteralPath $GitWorldRoot -Directory | Where-Object {
    $_.Name -notmatch '^\.' -and
    (Test-Path -LiteralPath (Join-Path $_.FullName '.git'))
})

if ($childEntries.Count -eq 0) {
    Write-Warning "No Git child repositories were discovered in $($GitWorldRoot)."
    return
}

Write-Host "`nDiscovered $($childEntries.Count) child repository(ies) in $($GitWorldRoot):" -ForegroundColor Cyan

$adjustedCount = 0
$junctionsCreated = 0
$gitignoresUpdated = 0

foreach ($repoDir in $childEntries) {
    $repoName = $repoDir.Name
    $repoPath = $repoDir.FullName
    Write-Host "`n--> Processing Repository: $($repoName)" -ForegroundColor Yellow

    $agentDir = Join-Path $repoPath '.agents'
    $agentRulesPath = Join-Path $agentDir 'rules'
    $gitignorePath = Join-Path $repoPath '.gitignore'

    # Step A: Ensure .agents directory exists
    if (-not (Test-Path -LiteralPath $agentDir)) {
        if ($DryRun) {
            Write-Host "    [DRY RUN] Would create directory: $($agentDir)" -ForegroundColor Yellow
        } else {
            New-Item -ItemType Directory -Path $agentDir -Force | Out-Null
            Write-Host '    [+] Created .agents parent directory' -ForegroundColor Green
        }
    }

    # Step B: Manage .agents/rules link
    $needsJunction = $true
    if (Test-Path -LiteralPath $agentRulesPath) {
        $item = Get-Item -LiteralPath $agentRulesPath -Force
        $isJunction = ($item.LinkType -eq 'Junction' -or $item.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint))
        if ($isJunction) {
            $target = [System.IO.Path]::GetFullPath([string](@($item.Target)[0]), $agentDir).TrimEnd('\')  # BUG-407: relative symlink targets
            if ($target -ieq $CanonicalRulesHub.TrimEnd('\') -or $target -ieq (Get-Item -LiteralPath $CanonicalRulesHub).FullName.TrimEnd('\')) {
                Write-Host '    [OK] .agents/rules link already valid' -ForegroundColor Green
                $needsJunction = $false
            } else {
                Write-Host "    [!] Existing link points to mismatched target: $($target)" -ForegroundColor DarkYellow
                if ($Force) {
                    if ($DryRun) {
                        Write-Host "    [DRY RUN] Would remove invalid link: $($agentRulesPath)" -ForegroundColor Yellow
                    } else {
                        $item.Delete()
                        Write-Host '    [-] Removed invalid link' -ForegroundColor DarkYellow
                    }
                } else {
                    $needsJunction = $false
                }
            }
        } else {
            Write-Warning "    [!] Physical directory exists at $($agentRulesPath). Use -Force to replace with link."
            $needsJunction = $false
        }
    }

    if ($needsJunction) {
        if ($DryRun) {
            Write-Host "    [DRY RUN] Would create relative symlink: $($agentRulesPath) -> $($CanonicalRulesHub)" -ForegroundColor Yellow
            $junctionsCreated++
        } else {
            # BUG-407: relative directory symlink (absolute only across drives)
            $linkTarget = if ([System.IO.Path]::GetPathRoot($agentDir) -ieq [System.IO.Path]::GetPathRoot($CanonicalRulesHub)) { [System.IO.Path]::GetRelativePath($agentDir, $CanonicalRulesHub) } else { $CanonicalRulesHub }
            try {
                $null = New-Item -ItemType SymbolicLink -Path $agentRulesPath -Target $linkTarget -ErrorAction Stop
                Write-Host "    [+] Created .agents/rules symlink -> $($linkTarget)" -ForegroundColor Green
                $junctionsCreated++
            } catch {
                Write-Warning "    Failed to create symlink: $($_.Exception.Message)"
            }
        }
    }

    # Step C: Ensure .gitignore contains .agents/
    $needsGitignore = $true
    if (Test-Path -LiteralPath $gitignorePath) {
        $giContent = Get-Content -LiteralPath $gitignorePath -Raw -ErrorAction SilentlyContinue
        if ($giContent -match '(?m)^\.agents/?') {
            $needsGitignore = $false
        }
    }

    if ($needsGitignore) {
        if ($DryRun) {
            Write-Host '    [DRY RUN] Would add .agents/ to .gitignore' -ForegroundColor Yellow
            $gitignoresUpdated++
        } else {
            if ($PSCmdlet.ShouldProcess($gitignorePath, "Add .agents/ to .gitignore")) {
                Add-Content -LiteralPath $gitignorePath -Value "`n# LCM Local Governance Link`n.agents/" -Encoding UTF8
                Write-Host '    [+] Appended .agents/ to .gitignore' -ForegroundColor Green
                $gitignoresUpdated++
            }
        }
    }

    $adjustedCount++
}

Write-Host "`n==========================================================================" -ForegroundColor Cyan
Write-Host " GIT WORLD ADJUSTMENT COMPLETE" -ForegroundColor Green
Write-Host " Repositories Checked   : $($adjustedCount)" -ForegroundColor Cyan
Write-Host " Links Created      : $($junctionsCreated)" -ForegroundColor Cyan
Write-Host " Gitignores Updated     : $($gitignoresUpdated)" -ForegroundColor Cyan
Write-Host ' Live Git Root was untouched and remains operational as is.' -ForegroundColor Green
Write-Host '==========================================================================' -ForegroundColor Cyan
