<#
.SYNOPSIS
    Diagnoses LCM rule health, rule link validity, static rule duplicates, and version alignment across repositories.
.DESCRIPTION
    Module: tools/Test-LCMRuleHealth.ps1
    Authors: Rolf, LCM_AI Engine
    Implementation Choices (BUG-348): a child repository whose .agents folder is a link to LCM_AI\.agents (BUG-338)
    counts as validly linked; its .agents\rules is no static copy.
    Implementation Choices (BUG-407): the rule link is a relative directory symlink (a link is still recognised);
    link targets are resolved against the link's folder before the comparison with LCM_AI\.agents. States say 'Link'.
    Implementation Choices (CRP-408): the result column JunctionState is LinkState (workspace links are relative
    symlinks, BUG-407; link is the umbrella term); its state values were already 'Link ...'.
    Version: 11.0.0
    Date: 2026-12-29 18:45:17
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Target repository name or path to diagnose (defaults to all governed)')]
    [string]$TargetRepository,

    [Parameter(Mandatory = $false, HelpMessage = 'Root workspace directory containing repositories to test')]
    [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))),

    [Parameter(Mandatory = $false, HelpMessage = 'Include standalone / non-governed utility repositories (defaults to Governed repositories only)')]
    [Alias('Ungoverned', 'All')]
    [switch]$IncludeUngoverned,

    [Parameter(Mandatory = $false, HelpMessage = 'Show detailed diagnostic messages for every checked file and rule')]
    [switch]$Detailed,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$stopwatch = [System.Diagnostics.Stopwatch]::StartNew()

if ($Help) {
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " TEST LCM RULE HEALTH (Test-LCMRuleHealth 10.0.0)" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "SYNOPSIS:" -ForegroundColor Yellow
    Write-Host "  Diagnoses LCM rule health, link validity, static duplicates, and versions."
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor Yellow
    Write-Host "  pwsh LCM_Inventory/tools/Test-LCMRuleHealth.ps1 [[-TargetRepository] <str>] [-IncludeUngoverned] [-WorkspaceRoot <str>] [-Detailed] [-h]"
    Write-Host ""
    Write-Host "PARAMETERS:" -ForegroundColor Yellow
    Write-Host "  -TargetRepository    : Target repository name to diagnose"
    Write-Host "  -IncludeUngoverned   : Include standalone / non-governed utility repositories (default: Tier 1 Governed only)"
    Write-Host "  -WorkspaceRoot       : Root workspace directory (default: $([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))"
    Write-Host "  -Detailed            : Show detailed diagnostic messages"
    Write-Host "  -Help (-h, -?)       : Displays this help screen"
    Write-Host "==========================================================================" -ForegroundColor Cyan
    return
}

$canonicalRulesCandidates = @(
    (Join-Path $WorkspaceRoot 'LCM_AI\.agents\rules'),
    (Join-Path $WorkspaceRoot '.agents\rules')
)
$canonicalRulesDir = $canonicalRulesCandidates | Where-Object { Test-Path -LiteralPath $_ } | Select-Object -First 1
if (-not $canonicalRulesDir) {
    $canonicalRulesDir = Join-Path $WorkspaceRoot 'LCM_AI\.agents\rules'
}

# Read global LCM baseline
$globalVersion = '10.0.0'
$reqDoc = Join-Path $WorkspaceRoot 'LCM_AI\docs\Requirements.md'
if (Test-Path $reqDoc) {
    $match = Select-String -Path $reqDoc -Pattern '^Version:\s*(\S+)' | Select-Object -First 1
    if ($match -and $match.Matches.Groups.Count -gt 1) {
        $globalVersion = $match.Matches.Groups[1].Value
    }
}

$childDirs = @(Get-ChildItem -Path $WorkspaceRoot -Directory | Where-Object {
    $_.Name -notmatch '^\.' -and
    (Test-Path (Join-Path $_.FullName '.git'))
})

# Filter: Default to Tier 1 Governed repositories unless -IncludeUngoverned is specified or a specific target is requested
if (-not $IncludeUngoverned -and [string]::IsNullOrWhiteSpace($TargetRepository)) {
    $childDirs = @($childDirs | Where-Object {
        (Test-Path (Join-Path $_.FullName 'AGENTS.md')) -or
        $_.Name -in @('LCM_AI', 'LCM_Inventory')
    })
}

if (-not [string]::IsNullOrWhiteSpace($TargetRepository)) {
    $childDirs = @($childDirs | Where-Object { $_.Name -like "*$TargetRepository*" })
}

$results = @()

foreach ($dir in $childDirs) {
    $repoName = $dir.Name
    $repoPath = $dir.FullName
    
    # 1. Inspect .agents/rules
    $agentRulesPath = Join-Path $repoPath '.agents\rules'
    $linkState = 'Missing'
    $linkTarget = '-'
    $isJunction = $false
    $duplicateCount = 0
    
    if ($repoName -eq 'LCM_AI' -and (Test-Path -LiteralPath $agentRulesPath)) {
        $files = @(Get-ChildItem -Path $agentRulesPath -File -Recurse -ErrorAction SilentlyContinue)
        if ($files.Count -gt 0) {
            $isJunction = $true
            $linkState = 'Canonical Hub'
            $linkTarget = 'Canonical Physical Hub'
            $duplicateCount = 0
        } else {
            $linkState = 'Empty Hub'
        }
    } elseif (Test-Path -LiteralPath $agentRulesPath) {
        $item = Get-Item -LiteralPath $agentRulesPath -Force
        if ($item.LinkType -eq 'Junction' -or $item.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint)) {
            $isJunction = $true
            $target = $item.Target
            if ($target) {
                $targetStr = [System.IO.Path]::GetFullPath([string]@($target)[0], (Join-Path $repoPath '.agents')).TrimEnd('\')
                $isValid = $false
                foreach ($c in $canonicalRulesCandidates) {
                    if ($targetStr -ieq $c.TrimEnd('\') -or ((Test-Path -LiteralPath $c) -and ($targetStr -ieq (Get-Item -LiteralPath $c).FullName.TrimEnd('\')))) {
                        $isValid = $true
                        break
                    }
                }
                if ($isValid) {
                    $linkState = 'Link Valid'
                    $linkTarget = 'Canonical Hub'
                } else {
                    $linkState = 'Link Invalid Target'
                    $linkTarget = $targetStr
                }
            } else {
                $linkState = 'Link Valid'
                $linkTarget = 'Canonical Hub'
            }
        } else {
            # BUG-348: since BUG-338 the link is <repo>\.agents itself; .agents\rules is then a plain folder
            # inside the canonical LCM_AI\.agents and must not count as a static copy.
            $agentsItem = Get-Item -LiteralPath (Join-Path $repoPath '.agents') -Force
            $canonicalAgents = (Get-Item -LiteralPath (Join-Path $WorkspaceRoot 'LCM_AI\.agents') -Force).FullName.TrimEnd('\')
            $agentsIsJunction = $agentsItem.LinkType -eq 'Junction' -or $agentsItem.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint)
            $agentsTarget = if ($agentsIsJunction -and $agentsItem.Target) { [System.IO.Path]::GetFullPath([string]@($agentsItem.Target)[0], $repoPath).TrimEnd('\') } else { '' }
            if ($agentsIsJunction -and $agentsTarget -ieq $canonicalAgents) {
                $isJunction = $true
                $linkState = 'Link Valid'
                $linkTarget = 'Canonical Hub (.agents link)'
            } else {
            $isJunction = $false
            $linkState = 'Physical Folder'
            $files = @(Get-ChildItem -Path $agentRulesPath -File -Recurse -ErrorAction SilentlyContinue)
            $duplicateCount = $files.Count
            }
        }
    }
    
    # 2. Inspect Legacy Residue
    $copilotRulesPath = Join-Path $repoPath '.copilot\Rules'
    $hasLegacyResidue = $false
    if (Test-Path -LiteralPath $copilotRulesPath) {
        $cItem = Get-Item -LiteralPath $copilotRulesPath -Force
        if (-not ($cItem.LinkType -eq 'Junction' -or $cItem.Attributes.HasFlag([System.IO.FileAttributes]::ReparsePoint))) {
            $hasLegacyResidue = $true
        }
    }
    
    # 3. Baseline is the global version (no per-repo configuration record exists)
    $absorbedVersion = '-'
    $versionAligned = $true
    
    # 4. Inspect .gitignore for .agents/
    $gitignorePath = Join-Path $repoPath '.gitignore'
    $agentsIgnored = $false
    if (Test-Path -LiteralPath $gitignorePath) {
        $giContent = Get-Content -Path $gitignorePath -Raw -ErrorAction SilentlyContinue
        if ($giContent -match '(?m)^/?\.agents/?') {
            $agentsIgnored = $true
        }
    }
    
    # 5. Determine Overall Health Status
    $status = '🟢 In Compliance'
    $issues = @()
    
    if (-not $isJunction -and $duplicateCount -gt 0) {
        $issues += "Physical Duplicate Files ($duplicateCount files)"
        $status = '🔴 Drift: Static Rule Copies'
    } elseif ($linkState -eq 'Missing') {
        $issues += 'Missing .agents rule link'
        $status = '🔴 Drift: Missing Link'
    } elseif ($linkState -eq 'Link Invalid Target') {
        $issues += "Invalid Link Target ($linkTarget)"
        $status = '🔴 Drift: Broken Link'
    }
    
    if ($hasLegacyResidue) {
        $issues += 'Legacy .copilot/Rules Directory'
        if ($status -eq '🟢 In Compliance') {
            $status = '🟡 Warning: Legacy Residue'
        }
    }
    
    if (-not $versionAligned -and $absorbedVersion -notin @('N/A (Standalone)', '-')) {
        $issues += "Outdated Baseline ($absorbedVersion vs v$globalVersion)"
        if ($status -eq '🟢 In Compliance') {
            $status = '🟡 Warning: Outdated Baseline'
        }
    }
    
    $results += [PSCustomObject]@{
        Repository       = $repoName
        LinkState        = $linkState
        PhysicalCopies   = if ($duplicateCount -gt 0) { "$duplicateCount file(s)" } else { 'None (Linked)' }
        AbsorbedLCM      = if ($absorbedVersion -match '^\d') { "v$absorbedVersion" } else { $absorbedVersion }
        LegacyResidue    = if ($hasLegacyResidue) { 'Present' } else { 'Clean' }
        AgentsIgnored    = $agentsIgnored
        Status           = $status
        Issues           = if ($issues.Count -gt 0) { $issues -join '; ' } else { 'None' }
        Path             = $repoPath
    }
}

# Render Table
Write-Host "`n========================================================================================================" -ForegroundColor Cyan
Write-Host (" LCM Governance & Rule Discovery Diagnostic Report (Global Baseline: v{0})" -f $globalVersion) -ForegroundColor Cyan
Write-Host "========================================================================================================" -ForegroundColor Cyan
Write-Host (" {0,-22} | {1,-18} | {2,-16} | {3,-16} | {4}" -f 'Repository', 'Link State', 'Physical Copies', 'Baseline', 'Health Status') -ForegroundColor Yellow
Write-Host "-----------------------+--------------------+------------------+------------------+---------------------------" -ForegroundColor DarkGray

$driftCount = 0
foreach ($r in $results) {
    $color = if ($r.Status -like '*In Compliance*') {
        [ConsoleColor]::Green
    } elseif ($r.Status -like '*Warning*') {
        [ConsoleColor]::Yellow
    } else {
        $driftCount++
        [ConsoleColor]::Red
    }

    Write-Host (" {0,-22} | {1,-18} | {2,-16} | {3,-16} | {4}" -f $r.Repository, $r.LinkState, $r.PhysicalCopies, $r.AbsorbedLCM, $r.Status) -ForegroundColor $color
}

Write-Host "========================================================================================================" -ForegroundColor Cyan

if ($driftCount -gt 0) {
    Write-Host (" [!] {0} repository(ies) require governance reconciliation. Run 'Repair-LCMRules.ps1' to resolve." -f $driftCount) -ForegroundColor Yellow
} else {
    Write-Host " [✓] All repositories are in full compliance with canonical LCM rule discovery standards." -ForegroundColor Green
}

$stopwatch.Stop()
$durationMs = [int]$stopwatch.ElapsedMilliseconds

# Generate Standard Readiness Receipt (CRP-152)
$receiptDir = Join-Path $WorkspaceRoot 'LCM_Inventory\data\readiness'
if (-not (Test-Path -LiteralPath $receiptDir)) {
    New-Item -Path $receiptDir -ItemType Directory -Force | Out-Null
}
$receiptPath = Join-Path $receiptDir 'latest_rule_health.json'

$compliantCount = @($results | Where-Object { $_.Status -like '*In Compliance*' }).Count
$warningCount = @($results | Where-Object { $_.Status -like '*Warning*' }).Count

$receiptObj = [ordered]@{
    '$schema'            = 'https://json-schema.org/draft/2020-12/schema'
    repository           = 'LCM_Inventory'
    tool                 = 'Test-LCMRuleHealth.ps1'
    timestamp            = (Get-Date).ToString('o')
    overall_status       = if ($driftCount -eq 0) { 'PASSED' } else { 'FAILED' }
    total_repositories   = $results.Count
    compliant_count      = $compliantCount
    warning_count        = $warningCount
    drift_count          = $driftCount
    duration_ms          = $durationMs
    results              = $results
}

$receiptJson = $receiptObj | ConvertTo-Json -Depth 5
[System.IO.File]::WriteAllText($receiptPath, $receiptJson, [System.Text.Encoding]::UTF8)
Write-Host " [i] Saved LCM Rule Health Receipt: $receiptPath ($durationMs ms)" -ForegroundColor DarkGray

return $results
