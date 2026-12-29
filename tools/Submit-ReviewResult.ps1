[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Name or path of the repository')]
    [Alias('RepositoryName', 'Repo', 'Name')]
    [string]$RepositoryPath,

    [Parameter(Mandatory = $false, HelpMessage = 'Review outcome disposition (Completed, Complete, CompleteAll, CompleteStaged, CompleteWithEdits, Rejected, Deferred)')]
    [ValidateSet("Completed", "Complete", "CompleteAll", "CompleteStaged", "CompleteWithEdits", "Rejected", "Deferred", "ALL", "COMPLETE ALL")]
    [string]$Result,

    [Parameter(Mandatory = $false, HelpMessage = 'Review notes, rationale, or instructions for the audit receipt')]
    [string]$Notes,

    [Parameter(Mandatory = $false, HelpMessage = 'Legacy compatibility switch; accepted reviews commit the live working tree')]
    [switch]$All,

    [Parameter(Mandatory = $false, HelpMessage = 'Single-cycle minimal testing scope: fast syntax and AST validation only')]
    [switch]$MinimalTests,

    [Parameter(Mandatory = $false, HelpMessage = 'Authorized exception to interactive visual-review confirmation only; does not waive lifecycle or preflight checks')]
    [switch]$Force,

    [Parameter(Mandatory = $false, HelpMessage = 'Exact CRP or BUG identifier (e.g. CRP-257)')]
    [Alias('Cr', 'ChangeRequest', 'Proposal', 'ProposalId')]
    [ValidatePattern('^(CRP|BUG)-\d+$')]
    [string]$CRP = '',

    [Parameter(Mandatory = $false, HelpMessage = 'Commits and records review evidence without independently changing the proposal lifecycle; reserved for atomic cohort completion')]
    [switch]$SkipLifecycleSynchronization,

    [Parameter(Mandatory = $false, HelpMessage = 'Explicitly include durable unreviewed paths disclosed by the current BCR staging manifest')]
    [switch]$IncludeUnreviewed,

    [Alias('h', '?')]
    [switch]$Help
)

<#
.SYNOPSIS
    Interactive review acceptance recorder and exact-CRP commit gate for Beyond Compare and LCM governance.
.DESCRIPTION
    Module: tools/Submit-ReviewResult.ps1
    Purpose: Records operator review acceptance from Beyond Compare and commits the accepted live working tree
             through the exact-CRP review gate.
    Path: tools/Submit-ReviewResult.ps1
    Authors: Rolf, Claude, LCM_AI Engine
    Implementation Choices (CRP-400): an LCM_AI commit whose staged manifest touches .agents/rules/, .claude/rules/ or
    the adapter hash table runs tools/lcm_rule_drift.py first; any drift refuses the commit (staged manifest kept).
    All other commits skip it: drift can only arise where rule files change.
    Implementation Choices (CRP-406, operator 2026-12-13): the disk is the only state; the commit stages every committable
    path on disk itself (staged, changed, new, deleted), index leftovers of a failed attempt are neither required nor
    trusted (an excluded non-administrative leftover is taken back out); -StagedOnly is retired.
    Implementation Choices (BUG-399, staged-only part retired by CRP-406): a staged-only manifest may contain LCM administrative data
    (Test-LcmAdministrativePath, BUG-395 / RULE-EFF-002: committed with every commit); only the other review-excluded
    paths (virtual environments, build output, temporary files) still refuse the manifest. A completed item with
    -SkipLifecycleSynchronization commits a remaining repository without a lifecycle change (CRP-346 R1), also its
    origin repository, for which no cross-repository obligation can be registered.
    Implementation Choices (BUG-360): a tracked path under an ignored directory counts as staged when git add exits 1
    but leaves no unstaged change for it; an untracked ignored path still fails.
    Implementation Choices (BUG-352): the BCR exclusion rule comes from modules/LcmReviewCompletionAtoms.psm1.
    Version: 10.8.14
    Implementation Choices (CRP-405): the version gate (LcmPackageVersion.psm1) runs for every LCM core repository
      (LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision, LCM_Supervision_Inventory, General_Tools): each component declares the method version M.m.
    Implementation Choices (CRP-366): the line-ending tool runs on the registered interpreter (RULE-PY-010).
    Date: 2026-12-20
    Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
    Implementation Choices (CRP-358 step 5): no staging exception for data/proposals/proposals.json (retired).

    Implementation Choices (CRP-332): before staging, every committable or already staged path is normalized to the
    line-ending policy (byte level). This is the completion-time line-ending enforcement; a line-ending correction is not
    a review-relevant change, so it runs after the BCR disposition and adds no review candidate.
    Implementation Choices (BUG-365): the policy is LF, CRLF only for Windows-native types (*.cmd, *.bat, *.reg, VBA
    exports); it lives only in tools/Repair-LcmLineEndings.py, which replaces LcmLineEndingAtoms.psm1 and receives the
    paths on stdin (no command-line length limit).

    Implementation Choices (BUG-351): this script records one repository per call; -RepositoryPath is now
    required. Before, an omitted path silently targeted the workspace root and completed the item after that
    single commit (CRP-350, 2026-11-17). Item completion across all reviewed repositories is
    Invoke-ProposalAction.ps1 -Action complete <ID> (COMPLETE).
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmReviewCompletionAtoms.psm1') -Force  # BUG-352: shared BCR exclusion rule

function Get-StagedDiffSha256 {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [string]$Path
    )

    $diff = git -C $Path diff --cached --binary
    if ($LASTEXITCODE -ne 0) {
        throw "Unable to read the staged Git diff for '$Path'."
    }

    $bytes = [System.Text.Encoding]::UTF8.GetBytes(($diff -join "`n"))
    $hash = [System.Security.Cryptography.SHA256]::HashData($bytes)
    return [Convert]::ToHexString($hash).ToLowerInvariant()
}

function Get-ReviewAutomationAttribution {
    [CmdletBinding()]
    param()

    if (
        -not [string]::IsNullOrWhiteSpace($env:ANTIGRAVITY_AGENT) -or
        -not [string]::IsNullOrWhiteSpace($env:ANTIGRAVITY_CONVERSATION_ID)
    ) {
        return [pscustomobject]@{
            Runtime       = 'Antigravity'
            CommitTrailer = 'Co-authored-by: Antigravity <antigravity@local>'
        }
    }

    return [pscustomobject]@{
        Runtime       = 'Copilot'
        CommitTrailer = 'Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>'
    }
}

if ($Help) {
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " SUBMIT REVIEW RESULT (Submit-ReviewResult)" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "SYNOPSIS:" -ForegroundColor Yellow
    Write-Host "  Records an accepted Beyond Compare review and commits the reviewed live worktree."
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor Yellow
    Write-Host "  pwsh LCM_Inventory/tools/Submit-ReviewResult.ps1 -CRP <CRP-ID> -RepositoryPath <str> [-Result <str>] [-Notes <str>] [-All] [-MinimalTests] [-Force] [-h]"
    Write-Host ""
    Write-Host "PARAMETERS:" -ForegroundColor Yellow
    Write-Host "  -RepositoryPath  : Name or path of the repository (required; root = 'root')"
    Write-Host "  -Result          : Review disposition (Completed, CompleteAll, CompleteWithEdits, Rejected, Deferred)"
    Write-Host "  -Notes           : Review notes or rationale"
    Write-Host "  -All             : Legacy compatibility switch; accepted reviews commit the live worktree"
    Write-Host "  -MinimalTests    : Single-cycle minimal testing scope: fast syntax and AST validation only"
    Write-Host "  -Force           : Visual-review confirmation exception only; lifecycle and preflight rules still apply"
    Write-Host "  -CRP             : Exact CRP or BUG identifier required for completion"
    Write-Host "  -Help (-h, -?)   : Displays this help screen"
    Write-Host "==========================================================================" -ForegroundColor Cyan
    return
}

if ([string]::IsNullOrWhiteSpace($CRP)) {
    throw '-CRP is required. Repository-based proposal completion is not permitted.'
}

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
if (-not (Test-Path -LiteralPath $workspaceRoot)) {
    $workspaceRoot = Split-Path $PSScriptRoot -Parent
}
$adminModeModulePath = Join-Path $workspaceRoot 'LCM_Inventory\modules\AdminMode.psm1'
if (-not (Test-Path -LiteralPath $adminModeModulePath -PathType Leaf)) {
    throw "ADMINMODE module not found: $adminModeModulePath"
}
Import-Module -Name $adminModeModulePath -Force

$targetRepoPath = $null
if (-not [string]::IsNullOrWhiteSpace($RepositoryPath)) {
    $resolvedPath = $RepositoryPath.Trim('"', "'")
    if ($resolvedPath -in @('.', 'root', 'Git_Repositories', (Split-Path $workspaceRoot -Leaf))) {
        $targetRepoPath = $workspaceRoot
    } elseif (Test-Path -LiteralPath $resolvedPath) {
        $curr = $resolvedPath
        while ($curr -and $curr -ne (Split-Path $curr -Parent)) {
            if (Test-Path -LiteralPath (Join-Path $curr '.git')) {
                $targetRepoPath = $curr
                break
            }
            $curr = Split-Path $curr -Parent
        }
    }
    if (-not $targetRepoPath) {
        $candidatePath = Join-Path $workspaceRoot $resolvedPath
        if (Test-Path -LiteralPath $candidatePath) { $targetRepoPath = $candidatePath }
    }
} else {
    throw '-RepositoryPath is required: this tool records one repository. Complete an item across all reviewed repositories with Invoke-ProposalAction.ps1 -Action complete <ID> (COMPLETE).'
}

$repoName = Split-Path $targetRepoPath -Leaf
$reviewsDir = Join-Path $workspaceRoot "LCM_Inventory\data\reviews"
if (-not (Test-Path -LiteralPath $reviewsDir)) { New-Item -ItemType Directory -Path $reviewsDir -Force | Out-Null }
if ([string]::IsNullOrWhiteSpace($Result)) {
    $Result = "Completed"
}

if ($Result -eq "Rejected") {
    Write-Host "Review rejected." -ForegroundColor Gray
    return
}

$resolvedTargetPath = (Resolve-Path -LiteralPath $targetRepoPath).Path
$headOutput = @(git -C $targetRepoPath rev-parse --verify --quiet HEAD 2>$null)
$currentHead = if ($LASTEXITCODE -eq 0) {
    ($headOutput -join '').Trim()
} else {
    'INITIAL_UNCOMMITTED'
}

$proposalModulePath = Join-Path $workspaceRoot 'LCM_Inventory\modules\ProposalManager.psm1'
Import-Module $proposalModulePath -Force
$propStore = Get-ProposalStore
$matchingProposals = @($propStore.proposals | Where-Object {
    $proposalCrpId = if ($_.PSObject.Properties['crp_id']) { [string]$_.crp_id } else { '' }
    $proposalCrId = if ($_.PSObject.Properties['cr_id']) { [string]$_.cr_id } else { '' }
    $proposalCrpId -eq $CRP -or $proposalCrId -eq $CRP -or ("CRP-$($_.id)" -eq $CRP)
})
if ($matchingProposals.Count -ne 1) {
    throw "Review result for $CRP must resolve to exactly one proposal; found $($matchingProposals.Count)."
}
$crossRepositoryObligation = @(Get-LcmProposalReviewObligations -Proposal $matchingProposals[0] -UnresolvedOnly | Where-Object {
    ([string]$_.repository).Equals($repoName, [System.StringComparison]::OrdinalIgnoreCase)
}) | Select-Object -First 1
$unresolvedCrossRepositoryObligations = @(Get-LcmProposalReviewObligations -Proposal $matchingProposals[0] -UnresolvedOnly)
if ($matchingProposals[0].state -ne 'in_review' -and $null -eq $crossRepositoryObligation) {
    if ($matchingProposals[0].state -in @('verified', 'in_progress')) {
        Write-Host "Auto-transitioning '$CRP' from '$($matchingProposals[0].state)' to 'in_review' for review completion..." -ForegroundColor DarkCyan
        if ($matchingProposals[0].state -eq 'in_progress') {
            Move-LcmProposalLifecycleState -Id $matchingProposals[0].id -State 'verified' -Details "Auto-transitioned to verified for review submission" | Out-Null
        }
        Move-LcmProposalLifecycleState -Id $matchingProposals[0].id -State 'in_review' -Details "Auto-transitioned to in_review for review submission" | Out-Null
        $matchingProposals = @(Get-ProposalStore | ForEach-Object { @($_.proposals | Where-Object { $_.id -eq $matchingProposals[0].id })[0] })
    } elseif ('completed' -eq $matchingProposals[0].state -and $SkipLifecycleSynchronization) {
        # BUG-399: remaining repository of a completed item (CRP-346 R1); the lifecycle stays completed
        Write-Host "Committing a remaining repository of completed '$CRP' without a lifecycle change." -ForegroundColor DarkCyan
    } else {
        throw "Review result for $CRP requires lifecycle state 'in_review'; found '$($matchingProposals[0].state)'."
    }
}
if ($null -eq $crossRepositoryObligation -and $unresolvedCrossRepositoryObligations.Count -gt 0) {
    $blockingComponents = @($unresolvedCrossRepositoryObligations | ForEach-Object {
        "COH-$($matchingProposals[0].id) — 1 - REVIEW ($($_.repository))"
    } | Sort-Object -Unique)
    throw "Review result for $CRP cannot be recorded in '$repoName' while blocking 1 - REVIEW component(s) remain: $($blockingComponents -join ', '). Review and accept those component(s) first; no commit or lifecycle state was changed."
}

# ------------------------------------------------------------------------------
# Record Accepted Review
# ------------------------------------------------------------------------------
$actionsExecuted = [System.Collections.Generic.List[string]]::new()
$actionsExecuted.Add("Accepted live worktree through BCR disposition '$Result'.")

# ------------------------------------------------------------------------------
# Git Staging & Commit
# ------------------------------------------------------------------------------
# CRP-406 (operator 2026-12-13): the disk is the only state. The commit takes every committable path on disk; whatever the
# Git index already held (leftovers of a failed attempt, manual git add) is neither required nor trusted.
$existingStagedPaths = @(git -C $targetRepoPath diff --cached --name-only)
# CRP-332 / BUG-365: completion-time line-ending normalization of the live files that this completion commits.
$eolCandidatePaths = @(
    $existingStagedPaths
    git -C $targetRepoPath diff --name-only
    git -C $targetRepoPath ls-files --others --exclude-standard
) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) } | Sort-Object -Unique
$eolConverted = 0
$eolFullPaths = @(foreach ($eolRelativePath in $eolCandidatePaths) {
        $eolFullPath = Join-Path $targetRepoPath $eolRelativePath
        if (Test-Path -LiteralPath $eolFullPath -PathType Leaf) { $eolFullPath }
    })
if ($eolFullPaths.Count -gt 0) {
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1') -Force
    $eolPython = try { Get-LcmRuntimePath -Key 'python' } catch { '' }
    $eolTool = Join-Path $PSScriptRoot 'Repair-LcmLineEndings.py'
    if ([string]::IsNullOrWhiteSpace($eolPython)) {
        Write-Warning 'Line-ending normalization skipped: no Python interpreter found.'
    } else {
        $eolLines = @($eolFullPaths | & $eolPython -I $eolTool --apply --no-recurse --json --stdin)
        foreach ($eolLine in $eolLines) {
            if (-not ([string]$eolLine).StartsWith('{')) { continue }
            $eolResult = $eolLine | ConvertFrom-Json
            if ('converted' -eq $eolResult.status) { $eolConverted++ }
            if ('failed' -eq $eolResult.status) { Write-Warning ('Line-ending normalization failed for {0}: {1}' -f $eolResult.path, $eolResult.reason) }
        }
    }
}
if ($eolConverted -gt 0) {
    $actionsExecuted.Add("Normalized line endings of $eolConverted file(s) before staging (BUG-365).")
}

git -C $targetRepoPath reset -q  # the index is no input (CRP-406)
$commitPathSet = Get-LcmCommitPathSet -RepositoryPath $targetRepoPath
# BUG-480: the index reset above must not bring back a submodule reference that .gitignore excludes
$droppedLinks = @(foreach ($entry in @(git -C $targetRepoPath ls-files -s)) {
        if (-not ([string]$entry).StartsWith('160000')) { continue }
        $linkPath = ([string]$entry -split "`t", 2)[1]
        git -C $targetRepoPath check-ignore --no-index -q -- $linkPath
        if (0 -ne $LASTEXITCODE) { continue }
        git -C $targetRepoPath rm --cached -q -- $linkPath
        if (0 -ne $LASTEXITCODE) { throw "Unable to remove the ignored submodule reference '$linkPath'." }
        $linkPath
    })
$committablePaths = @($commitPathSet.Committable | Where-Object { $_ -notin $droppedLinks })
if ($committablePaths.Count -eq 0 -and $droppedLinks.Count -eq 0 -and $null -eq $crossRepositoryObligation) {
    throw "The accepted review for '$repoName' has no committable changes on disk."
}
foreach ($relativePath in $committablePaths) {
    git -C $targetRepoPath add -A -- $relativePath 2>$null
    if ($LASTEXITCODE -ne 0) {
        # BUG-360: git exits 1 for a tracked path under an ignored directory (e.g. "logs/" matching docs/Logs
        # case-insensitively) although it staged the change; accept when nothing unstaged is left for the path.
        $unstaged = @(git -C $targetRepoPath diff --name-only -- $relativePath)
        $tracked = @(git -C $targetRepoPath ls-files -- $relativePath)
        if ($unstaged.Count -gt 0 -or $tracked.Count -eq 0) { throw "Unable to stage reviewed RHS path '$relativePath'." }
        $actionsExecuted.Add("Staged tracked path '$relativePath' under an ignored directory (git add exit 1 tolerated, BUG-360).")
    }
}

$stagedPaths = @(git -C $targetRepoPath diff --cached --name-only)
Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmPackageVersion.psm1') -Force
if (Test-LcmCoreRepository -RepositoryName $repoName) {
    Assert-LcmPackageVersion -RepositoryPath $targetRepoPath | Out-Null
}
$ruleChangePaths = @(
    if ($stagedPaths.Count -gt 0) {
        Get-RuleChangePaths -Paths $stagedPaths
    }
)
if ($ruleChangePaths.Count -gt 0) {
    Assert-AdminModeForRuleChange -Paths $ruleChangePaths -CRP $CRP -WorkspaceRoot $workspaceRoot
}
# CRP-400: rule drift check only where drift can arise (LCM_AI rule files or the adapter hash table staged)
if ('LCM_AI' -eq $repoName) {
    $driftPaths = @($stagedPaths | Where-Object {
        $stagedPath = [string]$_
        $stagedPath -match '^\.(agents|claude)/rules/' -or '.claude/translation/CANONICAL_HASHES.md' -eq $stagedPath
    })
    if ($driftPaths.Count -gt 0) {
        Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1') -Force
        $driftPython = Get-LcmRuntimePath -Key 'python'
        $driftOutput = @(& $driftPython -I (Join-Path $PSScriptRoot 'lcm_rule_drift.py') 2>&1)
        if (0 -ne $LASTEXITCODE) {
            throw ('Rule drift check failed for {0} staged rule path(s); nothing committed (staged manifest kept): {1}' -f $driftPaths.Count, ($driftOutput -join ' | '))
        }
        $actionsExecuted.Add(('Rule drift check passed for {0} staged rule path(s) (CRP-400).' -f $driftPaths.Count))
    }
}

$commitCreated = $false
$reviewAccepted = $false
$automationAttribution = Get-ReviewAutomationAttribution
git -C $targetRepoPath diff --cached --quiet
if ($LASTEXITCODE -ne 0) {
    $commitMsg = if (-not [string]::IsNullOrWhiteSpace($Notes)) { $Notes } else { "feat(review): review completion by $env:USERNAME" }
    $authorizationFile = Join-Path $reviewsDir "pending_commit_${repoName}.json"
    $authorization = [ordered]@{
        RepositoryName      = $repoName
        RepositoryPath      = $resolvedTargetPath
        BaselineCommit      = $currentHead
        ReviewResult        = $Result
        Reviewer            = $env:USERNAME
        CreatedAt           = [DateTimeOffset]::UtcNow.ToString('O')
        ExpiresAt           = [DateTimeOffset]::UtcNow.AddHours(2).ToString('O')
        StagedDiffSha256    = Get-StagedDiffSha256 -Path $targetRepoPath
    }
    $authorization | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $authorizationFile -Encoding UTF8

    git -C $targetRepoPath commit -m "$commitMsg" -m $automationAttribution.CommitTrailer
    if ($LASTEXITCODE -ne 0) {
        throw "Git commit failed for '$repoName'. The review authorization remains available only until its expiry."
    }

    Remove-Item -LiteralPath $authorizationFile -Force -ErrorAction Stop
    $newCommitSha = (git -C $targetRepoPath rev-parse --short HEAD).Trim()
    $commitCreated = $true
    $reviewAccepted = $true

    # Save Permanent Review Record
    $timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    $testScopeVal = if ($MinimalTests) { "minimal" } else { "full" }
    $reviewRecord = [ordered]@{
        RepositoryName   = $repoName
        RepositoryPath   = $targetRepoPath
        CommitSha        = $newCommitSha
        ReviewResult     = $Result
        Reviewer         = $env:USERNAME
        AutomationRuntime = $automationAttribution.Runtime
        Timestamp        = $timestamp
        Message          = $commitMsg
        ActionsExecuted  = $actionsExecuted
        TestScope        = $testScopeVal
    }
    $timeTag = (Get-Date).ToString('yyyyMMdd_HHmmss')
    $finalReviewFile = Join-Path $reviewsDir "review_${repoName}_${timeTag}.json"
    $reviewRecord | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $finalReviewFile -Encoding UTF8

    # Append to active CM activity ledger
    # CRP-357: the log line carries the workspace version (was a fixed 10.0.0).
    $lcmLogVersion = try { [string](Get-Content -LiteralPath (Join-Path $workspaceRoot 'LCM_AI\.agents\version.json') -Raw | ConvertFrom-Json).version } catch { 'unknown' }
    $cmLogFile = Join-Path $workspaceRoot "LCM_Inventory\logs\cm_activity.log"
    if (Test-Path -LiteralPath (Split-Path $cmLogFile -Parent)) {
        $cmLogEntry = "[$timestamp] [REVIEW_SUBMITTED] [Target: $repoName] [Version: $lcmLogVersion] [PushDate: $timestamp] [AffectedRepos: $repoName, LCM_Inventory] [TestScope: $testScopeVal] REVIEW_COMPLETED - Committed review completion ($newCommitSha): $commitMsg"
        Add-Content -LiteralPath $cmLogFile -Value $cmLogEntry -Encoding UTF8
    }

    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " REVIEW COMPLETED AND COMMITTED ($newCommitSha)" -ForegroundColor Green
    Write-Host " Repository : $repoName"
    Write-Host " Message    : $commitMsg"
    Write-Host " Receipt    : $finalReviewFile" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
} else {
    if ($null -eq $crossRepositoryObligation) {
        throw "The accepted review for '$repoName' has no live working-tree changes to commit."
    }

    $newCommitSha = $currentHead
    $reviewAccepted = $true
    $actionsExecuted.Add("Accepted the cross-repository BCR obligation without a new commit; reviewed content is already at $newCommitSha.")
    $timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
    $testScopeVal = if ($MinimalTests) { "minimal" } else { "full" }
    $reviewRecord = [ordered]@{
        RepositoryName  = $repoName
        RepositoryPath  = $targetRepoPath
        CommitSha       = $newCommitSha
        ReviewResult    = $Result
        Reviewer        = $env:USERNAME
        AutomationRuntime = $automationAttribution.Runtime
        Timestamp       = $timestamp
        Message         = $Notes
        ActionsExecuted = $actionsExecuted
        TestScope       = $testScopeVal
    }
    $timeTag = (Get-Date).ToString('yyyyMMdd_HHmmss')
    $finalReviewFile = Join-Path $reviewsDir "review_${repoName}_${timeTag}.json"
    $reviewRecord | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $finalReviewFile -Encoding UTF8

    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " REVIEW ACCEPTED WITHOUT NEW COMMIT ($($newCommitSha.Substring(0, 7)))" -ForegroundColor Green
    Write-Host " Repository : $repoName"
    Write-Host " Reason     : Reviewed content is already committed; no duplicate commit was created."
    Write-Host " Receipt    : $finalReviewFile" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
}

# ------------------------------------------------------------------------------
# Auto-Synchronize Proposals Ledger (RULE-LCM-002: Dual-State Alignment)
# ------------------------------------------------------------------------------
try {
    if ($reviewAccepted -and -not $SkipLifecycleSynchronization) {
        if ($crossRepositoryObligation) {
            $completedObligation = Complete-LcmCrossRepositoryReviewObligation -Id $matchingProposals[0].id `
                -Repository $repoName -ReviewReceiptPath $finalReviewFile -CommitSha $newCommitSha
            Write-Host "Resolved cross-repository BCR obligation '$($completedObligation.id)'. Primary proposal remains in '$($matchingProposals[0].state)'." -ForegroundColor Green
        } else {
            $propStore = Get-ProposalStore
            $reviewedProposal = @($propStore.proposals | Where-Object { $_.id -eq $matchingProposals[0].id })[0]
            $reviewedProposal | Add-Member -NotePropertyName 'bcr_disposition' -NotePropertyValue $Result -Force
            $reviewedProposal | Add-Member -NotePropertyName 'bcr_disposition_at' -NotePropertyValue (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') -Force
            $reviewedProposal | Add-Member -NotePropertyName 'bcr_disposition_notes' -NotePropertyValue $Notes -Force
            Set-ProposalStore -Store $propStore
            $proposal = Move-LcmProposalLifecycleState -Id $matchingProposals[0].id -State 'completed' -Details "Review completed and committed ($newCommitSha)."
            if ($MinimalTests) {
                $propStore = Get-ProposalStore
                $proposal = @($propStore.proposals | Where-Object { $_.id -eq $proposal.id })[0]
                $proposal | Add-Member -NotePropertyName 'test_scope' -NotePropertyValue 'minimal' -Force
                $proposal | Add-Member -NotePropertyName 'minimal_tests' -NotePropertyValue $true -Force
                Set-ProposalStore -Store $propStore
            }
            Write-Host "Auto-synchronized proposals ledger to 'completed'." -ForegroundColor Green
        }
    }
} catch {
    throw "Review result was committed, but the CRP lifecycle ledger could not be updated: $($_.Exception.Message)"
}

# CRP-406 revision 2: also when the reviewed content was already committed (no new commit), so the caller can
# resolve the repository's review obligation with the existing HEAD
if ($reviewAccepted -and $SkipLifecycleSynchronization) {
    [PSCustomObject]@{
        RepositoryName = $repoName
        ReviewReceiptPath = $finalReviewFile
        CommitSha = $newCommitSha
    }
}
