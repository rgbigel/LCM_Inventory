<#
.SYNOPSIS
  Multi-repository push and remote synchronization engine for LCM governed workspace.
.DESCRIPTION
  Module: tools/Invoke-LCM_Push.ps1
  Purpose: Iterates across all governed and child repositories under Git_Repositories, detects if a Git remote exists and if local branch is ahead of remote tracking branch, and executes git push with structured audit logging.
  Path: LCM_Inventory/tools/Invoke-LCM_Push.ps1
  Implementation Choices (BUG-349): the SQL ledger projections (data/proposals/proposals.sql,
  data/tools/tools.sql) are bookkeeping artifacts (RULE-EFF-001); the push exports them in their final
  state and commits them (chore(ledger), path-limited, no hooks) before pushing, so the pre-push
  projection check never aborts a push (RULE-EFF-002, operator 2026-11-17).
  Authors: Rolf, LCM_AI Engine, Claude
    Implementation Choices (BUG-348): -DryRun skips every mutating pre-push step (Update-Gemini export commit,
    tool catalog snapshot commit, the second full maintenance run); before, a dry run committed and deleted
    186 script logs.
    Version: 11.0.0
    Date: 2026-12-29 18:45:17
    Implementation Choices (BUG-456, operator 2026-12-27): MRPushTimeStamp is written through DO by the elevated atom
    Set-LcmMachineRegistry.ps1; the post-push cleanup removes all BC_Review folders (Clear-BCReviewTemp -All), also
    while Beyond Compare runs.
    Implementation Choices (CRP-439, operator 2026-12-22): no held repositories; a governed repository is published when
    it passes readiness (step 4a); a failing gate with a known deterministic repair (gate 1 rules link: Repair-LCMRules.ps1,
    gate 2 UTF-8 BOM: Repair-LcmLineEndings.py --strip-bom) is repaired, re-checked and committed as a checkpoint
    (LCM_COMMIT_KIND=checkpoint, RULE-REV-001 item 7) before the push; other failures skip the repository with the
    proposed step. A repository that is not governed is not pushed; it is listed with its onboarding steps.
    Implementation Choices (BUG-438): an item stays completed while one of its repositories holds commits on no remote
    (a held repository with commits ahead, or a repository without a remote, e.g. the held SystemConfiguration); a held
    repository without a remote is reported with its local commit count (before: silent, and its item became pushed).
    Implementation Choices (CRP-406 revision 4, RULE-LCM-013 item 4): publish is not push - step 4a runs Test-GeneralReadiness.ps1
    for every repository to be published (also under -DryRun, it only reads); a failing repository is not published (LCM core:
    failed, so no item moves to pushed). -OverwriteRemote replaces the remote history of explicitly named
    repositories outside the LCM core (fetch, then push --force-with-lease); refused without -Repositories or for the LCM core.
    The remote step says 'linked' for an existing GitHub repository.
    Implementation Choices (CRP-406 revision 3): a repository without a remote gets a private GitHub remote (owner from
    the LCM_Inventory remote; an existing GitHub repository of that name is linked instead) and its first push sets the
    upstream; held repositories are excepted; -DryRun only reports. A single -Repositories name stays an array.
    Implementation Choices (CRP-406 revision 2): a completed item moves to pushed only when none of its repositories
    (origin plus completed review obligations) is still ahead after the push; a narrower -Repositories list widens to
    those repositories with a notice (lockstep, RULE-LCM-016).
    Implementation Choices (CRP-406 revision 1): the pre-push ledger projection commit is a checkpoint commit
    (LCM_COMMIT_KIND=checkpoint, RULE-REV-001 item 7) instead of git commit --no-verify; other hook checks run.
    Implementation Choices (CRP-358 proposals step, operator 2026-12-01): one generic dump of every store
    (tools/lcm_db_store.py --action dump), then the row/text-file link check (warning only, RULE-EFF-002); the item
    texts in docs/Proposals/_blobs/ are internal representations of ledger columns, exempt from review, and are
    committed here with the .sql projections. strategies.sql is retired (the strategies tables are in proposals.sql).
    Implementation Choices (BUG-383): no learned-advice gate; learned advice is administrative data and a push is
    maintenance and backup (RULE-CTX-005 item 7).
    Implementation Choices (CRP-366): the ledger dump runs on the registered interpreter (RULE-PY-010).
    Implementation Choices (BUG-380 B12): the push targets every workspace repository with commits ahead of its
    remote, governed or not (operator rule 2026-11-20); repositories that become ahead through the pre-push
    commits are added before the push; a remote without upstream tracking is reported, not pushed.
    Implementation Choices (operator review item 10 and its correction, 2026-11-20): governed = LCM core plus the
    repositories the inventory classifies as governed; a governed repository outside the core that is not converged
    to the active LCM version is held back and reported, never pushed. A non-governed repository is pushed as backup
    and never fails by LCM rules (an 'LCM Standard Pre-Push Hook' found there is not run); its failed push is reported
    without blocking the governed cohort or the pushed transition.
.DEPENDENCIES
  - Set-LcmMachineRegistry.ps1 (elevated, through DO; writes the push time)
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Commit reason and audit message for the push operation')]
    [string]$Reason = "feat(cm): sync completed workspace proposals and governance updates",

    [Parameter(Mandatory = $false, HelpMessage = 'Specific repositories to push (defaults to all ahead repositories)')]
    [string[]]$Repositories,

    [Parameter(Mandatory = $false, HelpMessage = 'Specific proposal IDs to transition to pushed state')]
    [object[]]$ProposalIds,

    [Parameter(Mandatory = $false, HelpMessage = 'Skip the pre-push Gemini export and knowledge base mirror pipeline')]
    [switch]$SkipGemini,

    [Parameter(Mandatory = $false, HelpMessage = 'Force git push even if validation warnings exist')]
    [switch]$Force,

    [Parameter(Mandatory = $false, HelpMessage = 'Replace the remote history of the named -Repositories (outside the LCM core) with the local one')]
    [switch]$OverwriteRemote,

    [Parameter(Mandatory = $false, HelpMessage = 'Automatically execute stepwise requalification without interactive prompt')]
    [switch]$ForceRequalify,

    [Parameter(Mandatory = $false, HelpMessage = 'Bypass the pre-push relief / minimal-tests gate and record an audit waiver')]
    [Alias('SkipReliefGate', 'ForceRelief')]
    [switch]$BypassReliefGate,

    [Parameter(Mandatory = $false, HelpMessage = 'Run in non-interactive mode; fail closed if triage decisions are required')]
    [switch]$NonInteractive,

    [Parameter(Mandatory = $false, HelpMessage = 'Simulate the push operation and show actions without modifying remotes')]
    [Alias('WhatIf')]
    [switch]$DryRun,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($PSVersionTable.PSEdition -ne 'Core' -or $PSVersionTable.PSVersion.Major -lt 7) {
    throw 'Invoke-LCM_Push.ps1 requires PowerShell 7 (pwsh.exe). Windows PowerShell (powershell.exe) is not supported.'
}

if ($Help) {
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " LCM MULTI-REPOSITORY PUSH & SYNC ENGINE (Invoke-LCM_Push)" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "SYNOPSIS:" -ForegroundColor Yellow
    Write-Host "  Pushes all ahead workspace repositories to remote Git repositories in lockstep."
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor Yellow
    Write-Host "  pwsh LCM_Inventory/tools/Invoke-LCM_Push.ps1 [[-Reason] <str>] [-Repositories <str[]>] [-SkipGemini] [-Force] [-OverwriteRemote] [-DryRun] [-h]"
    Write-Host ""
    Write-Host "PARAMETERS:" -ForegroundColor Yellow
    Write-Host "  -Reason          : Commit reason and audit message"
    Write-Host "  -Repositories    : Specific repositories to push"
    Write-Host "  -SkipGemini      : Skip pre-push Gemini export"
    Write-Host "  -Force           : Force git push"
    Write-Host "  -OverwriteRemote : Replace the remote history of the named -Repositories with the local one (forced push;"
    Write-Host "                     only repositories outside the LCM core, operator decision per case)"
    Write-Host "  -DryRun          : Simulate push without modifying remotes"
    Write-Host "  -Help (-h, -?)   : Displays this help screen"
    Write-Host ""
    Write-Host "ADMIN DEPENDENCIES:" -ForegroundColor Yellow
    Write-Host "  Set-LcmMachineRegistry.ps1 (elevated through DO) writes HKLM:\SOFTWARE\LCM\MRPushTimeStamp."
    Write-Host "==========================================================================" -ForegroundColor Cyan
    return
}

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
# CRP-535 (RULE-REV-016): an AI caller needs the operator's confirmation at the screen.
if (-not $DryRun) {
  Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmOperatorConfirm.psm1')
  Assert-LcmOperatorConfirmed -Text 'Publish: repositories leave this computer' -Root $workspaceRoot
}
$cmLogFile = Join-Path $workspaceRoot "LCM_Inventory\logs\cm_activity.log"
$proposalsFile = Join-Path $workspaceRoot "LCM_Inventory\data\proposals\proposals.db"
$eligibilityModule = Join-Path $workspaceRoot "LCM_Inventory\modules\LCM_PushEligibility.psm1"

$targetProposalSet = [System.Collections.Generic.HashSet[int]]::new()
if ($null -ne $ProposalIds) {
    foreach ($item in $ProposalIds) {
        foreach ($sub in "$item".Split(',', [System.StringSplitOptions]::RemoveEmptyEntries)) {
            if ($sub.Trim() -match '^\d+$') {
                [void]$targetProposalSet.Add([int]$sub.Trim())
            }
        }
    }
}

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " LCM MULTI-REPOSITORY PUSH & REMOTE SYNCHRONIZATION ENGINE" -ForegroundColor Green
Write-Host "==========================================================================" -ForegroundColor Cyan
$lastPushStr = try {
    (Get-ItemProperty -Path 'HKLM:\SOFTWARE\LCM' -Name 'MRPushTimeStamp' -ErrorAction SilentlyContinue).MRPushTimeStamp
} catch { $null }
$lastPushBanner = if (-not [string]::IsNullOrWhiteSpace($lastPushStr)) { " (Last Push: $lastPushStr)" } else { "" }
Write-Host " Push Reason : $Reason$lastPushBanner"
Write-Host " Timestamp   : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')"
Write-Host "==========================================================================" -ForegroundColor Cyan

# Learned advice never blocks a push (BUG-383, RULE-CTX-005 item 7); the former review gate is removed.

# ------------------------------------------------------------------------------
# 0. Read-only completion and lockstep preflight. This must precede all mutation.
# ------------------------------------------------------------------------------
Import-Module -Name (Join-Path $workspaceRoot 'LCM_Inventory\modules\ProposalManager.psm1')
if (-not (Test-LcmProposalDocument -Path $proposalsFile)) {  # CRP-358: the live ledger is proposals.db
    throw "PUSH cannot continue because the proposal ledger was not found: $proposalsFile"
}
if (-not (Test-Path -LiteralPath $eligibilityModule)) {
    throw "PUSH cannot continue because the eligibility module was not found: $eligibilityModule"
}

Import-Module -Name $eligibilityModule -Force
Import-Module -Name (Join-Path $workspaceRoot 'LCM_Inventory\modules\ProposalManager.psm1') -Force
$ledgerJson = Read-LcmProposalDocument -Path $proposalsFile  # CRP-358: the live ledger is proposals.db
$requestedProposalIds = @($targetProposalSet)
# CRP-406 revision 2: @() keeps a single name an array (an if expression unrolls it to a string; .Count failed under StrictMode)
$requestedRepositories = @(if ($null -eq $Repositories) { @() } else { @($Repositories | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }) })
# CRP-406 revision 4: -OverwriteRemote only for explicitly named repositories outside the LCM core (operator decision per case)
if ($OverwriteRemote) {
    if ($requestedRepositories.Count -eq 0) {
        throw '-OverwriteRemote needs -Repositories with the repositories whose remote history is replaced; nothing was changed.'
    }
    $coreNamed = @($requestedRepositories | Where-Object { Test-LCM_CorePushRepository -RepositoryName $_ })
    if ($coreNamed.Count -gt 0) {
        throw "-OverwriteRemote never applies to the LCM core: $($coreNamed -join ', '); nothing was changed."
    }
}
# BUG-380 B12: push targets are the repositories with commits ahead of their remote, governed or not.
$allRepositoryStates = @(Get-LCM_PushRepositoryStates -WorkspaceRoot $workspaceRoot)
# Operator 2026-11-20: governed repositories outside the LCM core are pushed only once converged to the active LCM version.
$inventoryRepositories = @()
$inventoryFile = Join-Path $workspaceRoot 'LCM_Inventory\data\inventory.json'
if (Test-Path -LiteralPath $inventoryFile) {
    $inventoryRepositories = @((Get-Content -LiteralPath $inventoryFile -Raw -Encoding UTF8 | ConvertFrom-Json).repositories)
}
$activeLcmVersion = [string](Get-Content -LiteralPath (Join-Path $workspaceRoot 'LCM_AI\.agents\version.json') -Raw | ConvertFrom-Json).version
# CRP-439 (operator 2026-12-22): no held repositories. A repository that is not governed is not pushed until it is
# governed; it is listed with the steps that bring it into the governed state.
$excludedNames = @(Get-LCM_UngovernedPushRepositories -RepositoryNames @($allRepositoryStates | Where-Object { $_.HasGit } | ForEach-Object { $_.Name }) -InventoryRepositories $inventoryRepositories)
foreach ($excluded in $excludedNames) {
    Write-Host "  [$excluded] not governed: not pushed (CRP-439). Onboarding: root AGENTS.md with an Elevation: line, .agents as relative symlink to LCM_AI\.agents (Repair-LCMRules.ps1), tripartite docs (docs/Architecture.md, Requirements.md, Implementation.md), then Invoke-LCM_Audit.ps1 classifies it lcm-governed." -ForegroundColor Yellow
}
# CRP-406 revision 3: a repository without a remote but with commits is a push target; its remote is created right
# before its push (step 4b). Held repositories stay local.
$heldNames = @($excludedNames)
foreach ($noRemoteState in @($allRepositoryStates | Where-Object { $_.HasGit -and -not $_.HasRemote -and $_.Name -notin $heldNames })) {
    $commitCount = [int](git -C $noRemoteState.Path rev-list --count HEAD 2>$null)
    if ($commitCount -gt 0) {
        $noRemoteState.AheadCount = $commitCount
        $noRemoteState | Add-Member -NotePropertyName 'NeedsRemote' -NotePropertyValue $true -Force
    }
}
# CRP-406 revision 4: a remote without upstream (e.g. a first push that failed) is a push target too; its push sets the upstream
foreach ($noUpstreamState in @($allRepositoryStates | Where-Object { $_.HasGit -and $_.HasRemote -and -not $_.HasUpstream -and $_.Name -notin $heldNames })) {
    $commitCount = [int](git -C $noUpstreamState.Path rev-list --count HEAD 2>$null)
    if ($commitCount -gt 0) {
        $noUpstreamState.AheadCount = $commitCount
        $noUpstreamState | Add-Member -NotePropertyName 'NewRemote' -NotePropertyValue $true -Force
    }
}
$aheadRepositories = @($allRepositoryStates | Where-Object { ($_.HasRemote -or ($_.PSObject.Properties['NeedsRemote'] -and $_.NeedsRemote)) -and $_.AheadCount -gt 0 } | ForEach-Object { $_.Name })
foreach ($noUpstream in @($allRepositoryStates | Where-Object { $_.HasRemote -and -not $_.HasUpstream })) {
    Write-Host "  [$($noUpstream.Name)] remote without upstream tracking branch: its push sets the upstream (CRP-406 revision 4)." -ForegroundColor Yellow
}
if (@($aheadRepositories).Count -eq 0 -and @($requestedRepositories).Count -eq 0) {
    # BUG-389: nothing ahead is no failure (a GoodNight -Push on a quiet day must not fail).
    Write-Host '  -> No repository has commits ahead of its remote; nothing to push.' -ForegroundColor Green
    return
}
# CRP-406 revision 2: review obligations name every repository holding an item's accepted commits.
$reviewObligations = @(if ($ledgerJson.PSObject.Properties['review_obligation_ledger'] -and $null -ne $ledgerJson.review_obligation_ledger -and $ledgerJson.review_obligation_ledger.PSObject.Properties['entries']) { $ledgerJson.review_obligation_ledger.entries })
$pushPlan = Resolve-WorkspacePushPlan -Proposals @($ledgerJson.proposals) -AheadRepositories $aheadRepositories -RequestedRepositories $requestedRepositories -ProposalIds $requestedProposalIds -ExcludedRepositories $excludedNames -ReviewObligations $reviewObligations
if (@($pushPlan.WidenedRepositories).Count -gt 0) {
    Write-Host ('  -> Push widened to the repositories of the completed items (CRP-406 revision 2): {0}' -f (@($pushPlan.WidenedRepositories) -join ', ')) -ForegroundColor Green
}

# ------------------------------------------------------------------------------
# RULE-DEC-005 Preflight: Stepwise Requalification & Dynamic Pre-Publish Triage
# ------------------------------------------------------------------------------
$requalModule = Join-Path $workspaceRoot 'LCM_Inventory\modules\LcmPushRequalification.psm1'
Import-Module -Name $requalModule -Force

$preflightCheck = Test-LcmPublishPreflight -PushPlan $pushPlan -WorkspaceRoot $workspaceRoot -ProposalsFile $proposalsFile

if ($preflightCheck.HasReliefOrDebt) {
    if ($BypassReliefGate -or $Force) {
        Write-Host "`n[RULE-DEC-005 PREFLIGHT] Bypass active (-BypassReliefGate / -Force). Proceeding with publish..." -ForegroundColor Yellow
        $waiverDir = Join-Path $workspaceRoot "LCM_Inventory\data\reviews\push_receipts"
        if (-not (Test-Path -LiteralPath $waiverDir)) { New-Item -ItemType Directory -Path $waiverDir -Force | Out-Null }
        $waiverFile = Join-Path $waiverDir ("bypass_waiver_{0:yyyyMMdd_HHmmss}.json" -f (Get-Date))
        $waiverPayload = @{
            Timestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
            Summary   = $preflightCheck.Summary
            Actor     = $env:USERNAME
            Bypass    = $true
        }
        [System.IO.File]::WriteAllText($waiverFile, ($waiverPayload | ConvertTo-Json), [System.Text.UTF8Encoding]::new($false))
    } elseif ($ForceRequalify) {
        Write-Host "`n[RULE-DEC-005 PREFLIGHT] -ForceRequalify specified. Initiating Stepwise Requalification..." -ForegroundColor Cyan
        $requalResult = Invoke-LcmStepwiseRequalification -PushPlan $pushPlan -WorkspaceRoot $workspaceRoot -ProposalsFile $proposalsFile -NonInteractive:$NonInteractive
        if (-not $requalResult.Success) {
            throw "Stepwise Requalification failed or was aborted by operator at Step $($requalResult.FailedStep)."
        }
    } elseif ($NonInteractive) {
        throw "PUSH refused by RULE-DEC-005: Workspace has active relief mode or test debt ($($preflightCheck.Summary)). Re-run with -ForceRequalify or -BypassReliefGate."
    } else {
        $triageChoice = Show-LcmPublishTriagePrompt -PreflightCheck $preflightCheck
        switch ($triageChoice) {
            'requalify' {
                $requalResult = Invoke-LcmStepwiseRequalification -PushPlan $pushPlan -WorkspaceRoot $workspaceRoot -ProposalsFile $proposalsFile
                if (-not $requalResult.Success) {
                    throw "Stepwise Requalification failed or was aborted by operator at Step $($requalResult.FailedStep)."
                }
            }
            'circumvent' {
                Write-Host "`n[RULE-DEC-005 PREFLIGHT] Operator selected Circumvent / Force Push. Proceeding with publish..." -ForegroundColor Yellow
            }
            'continue' {
                Write-Host "`n[RULE-DEC-005 PREFLIGHT] Continuing without requalification. Downstream checks may fail." -ForegroundColor Yellow
                if ($preflightCheck.DebtProposals.Count -gt 0) {
                    throw "PUSH refused by RULE-DEC-005: Proposal #$($preflightCheck.DebtProposals[0].id) is marked '[minimal-tests]' or has deferred quality checks. Full verification required before remote push."
                }
            }
            'cancel' {
                Write-Host "`n[PUBLISH] Cancelled by operator. Working tree and git remotes untouched." -ForegroundColor Yellow
                return
            }
        }
    }
}

$repositoryStates = @($allRepositoryStates | Where-Object { $_.Name -in $pushPlan.RequiredRepositories })

Test-WorkspacePushCohort -PushPlan $pushPlan -RepositoryStates $repositoryStates | Out-Null
Test-WorkspaceProposalBundlesInHead -PushPlan $pushPlan -RepositoryStates $repositoryStates | Out-Null
Write-Host "  -> Lockstep preflight passed for: $($pushPlan.RequiredRepositories -join ', ')" -ForegroundColor Green

# ------------------------------------------------------------------------------
# 0b. Bounded log maintenance after eligibility preflight and before publication.
# ------------------------------------------------------------------------------
$maintenanceScript = Join-Path $workspaceRoot 'LCM_Inventory\tools\Invoke-LCM_Maintenance.ps1'
if (-not (Test-Path -LiteralPath $maintenanceScript)) {
    throw "PUSH cannot continue because log maintenance was not found: $maintenanceScript"
}
Write-Host "`n[Pre-Push Pipeline] Maintaining active daemon and transient logs..." -ForegroundColor Yellow
$maintenanceArgs = @('-NoProfile', '-File', $maintenanceScript, '-LogOnly')
if ($DryRun) {
    $maintenanceArgs += '-DryRun'
}
& pwsh @maintenanceArgs
if ($LASTEXITCODE -ne 0) {
    throw "PUSH cannot continue because log maintenance failed with exit code $LASTEXITCODE."
}

# ------------------------------------------------------------------------------
# 1. Synchronize Gemini AI & Knowledge Base Mirror (RULE-LCM-013)
# ------------------------------------------------------------------------------
# BUG-348: a dry run never runs a mutating pre-push step (export commits, catalog commit, maintenance deletions).
if ($DryRun) {
    Write-Host "`n[Pre-Push Pipeline] DryRun: skipping Update-Gemini export, tool catalog snapshot commit and workspace maintenance (they would change or delete files)." -ForegroundColor Yellow
}
if (-not $SkipGemini -and -not $DryRun) {
    Write-Host "`n[Pre-Push Pipeline] Executing Update-Gemini Context & Knowledge Base Synchronization..." -ForegroundColor Yellow
    $updateGeminiScript = Join-Path $workspaceRoot "LCM_Inventory\tools\Update-Gemini.ps1"
    if (Test-Path -LiteralPath $updateGeminiScript) {
        & pwsh -File $updateGeminiScript
        # If LCM_AI updated export files, stage and commit them
        $aiStatus = git -C (Join-Path $workspaceRoot "LCM_AI") status --porcelain
        if ($aiStatus) {
            git -C (Join-Path $workspaceRoot "LCM_AI") add -A
            git -C (Join-Path $workspaceRoot "LCM_AI") commit -m "chore(gemini): pre-push synchronization of rules export and knowledge base" | Out-Null
        }
    } else {
        Write-Warning "Update-Gemini.ps1 not found at $updateGeminiScript"
    }
}

# ------------------------------------------------------------------------------
# 2. Synchronize Tool Catalog & CM Metadata Snapshot for Root Container
# ------------------------------------------------------------------------------
$updateCatalogScript = Join-Path $workspaceRoot "LCM_Inventory\tools\Update-ToolCatalog.ps1"
if (-not $DryRun -and (Test-Path -LiteralPath $updateCatalogScript)) {
    Write-Host "`n[Pre-Push Pipeline] Synchronizing Tool Catalog snapshot..." -ForegroundColor Yellow
    & pwsh -File $updateCatalogScript -Silent
    # CRP-358: the catalog lives in tools.db; its publish projection data/tools/tools.sql is written and committed in step 2a.
}

# ------------------------------------------------------------------------------
# 2a. Commit SQL Ledger Projections of LCM_Inventory (BUG-349, RULE-EFF-001/002)
# ------------------------------------------------------------------------------
$inventoryRepoPath = Join-Path $workspaceRoot 'LCM_Inventory'
$ledgerDumpScript = Join-Path $inventoryRepoPath 'tools\lcm_db_store.py'
if (-not $DryRun -and (Test-Path -LiteralPath $ledgerDumpScript)) {
    Write-Host "`n[Pre-Push Pipeline] Exporting and committing SQL ledger projections..." -ForegroundColor Yellow
    Push-Location -LiteralPath $inventoryRepoPath
    try {
        Import-Module -Name (Join-Path $inventoryRepoPath 'modules\LcmRuntimeAtoms.psm1') -Force
        # CRP-358: proposals.sql and tools.sql are the publish projections (written only here; restore after a pull)
        & (Get-LcmRuntimePath -Key 'python') -I $ledgerDumpScript --action dump --store all --silent
        & (Get-LcmRuntimePath -Key 'python') -I $ledgerDumpScript --action check --store all
        if (0 -ne $LASTEXITCODE) {
            Write-Warning 'Ledger text files and table rows disagree (see above); pushed as found (RULE-EFF-002).'
        }
    } finally {
        Pop-Location
    }
    $ledgerPaths = @('data/proposals/proposals.sql', 'data/tools/tools.sql', 'docs/Proposals/_blobs')
    $ledgerDirty = @(git -C $inventoryRepoPath status --porcelain -- $ledgerPaths)
    if ($ledgerDirty.Count -gt 0) {
        git -C $inventoryRepoPath add -- $ledgerPaths
        # CRP-406 revision 1 (RULE-REV-001 item 7): checkpoint commit, declared to the hook instead of --no-verify.
        $env:LCM_COMMIT_KIND = 'checkpoint'
        try {
            git -C $inventoryRepoPath commit -m 'chore(ledger): pre-push SQL projections of proposals.db and tools.db, ledger item texts' -- $ledgerPaths | Out-Null
        } finally {
            Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue
        }
        Write-Host '  -> Committed SQL ledger projections (bookkeeping, RULE-EFF-001).' -ForegroundColor Green
    }
}

# ------------------------------------------------------------------------------
# 3. Workspace Maintenance & Daemon Log Truncation
# ------------------------------------------------------------------------------
$maintenanceScript = Join-Path $workspaceRoot "LCM_Inventory\tools\Invoke-LCM_Maintenance.ps1"
if (-not $DryRun -and (Test-Path -LiteralPath $maintenanceScript)) {
    Write-Host "`n[Pre-Push Pipeline] Executing Workspace Maintenance & Daemon Log Truncation..." -ForegroundColor Yellow
    & pwsh -File $maintenanceScript -TailLines 100
}

# ------------------------------------------------------------------------------
# 4. Refresh the cohort after the pre-push commits (BUG-380 B12; LCM_AI authority included as before)
# ------------------------------------------------------------------------------
$refreshedStates = @(Get-LCM_PushRepositoryStates -WorkspaceRoot $workspaceRoot)
foreach ($refreshed in @($refreshedStates | Where-Object { $_.HasRemote -and $_.AheadCount -gt 0 })) {
    $existing = @($repositoryStates | Where-Object { $_.Name -eq $refreshed.Name })
    if ($existing.Count -gt 0) {
        $existing[0].AheadCount = $refreshed.AheadCount
        continue
    }
    if ($refreshed.Name -in $excludedNames) {  # CRP-439: not governed, not pushed
        continue
    }
    if ($requestedRepositories.Count -eq 0 -or $refreshed.Name -eq 'LCM_AI') {
        $repositoryStates += $refreshed
        Write-Host "  -> Included $($refreshed.Name) in push cohort ($($refreshed.AheadCount) ahead commit(s))." -ForegroundColor Green
    }
}

$pushedRepos = @()
$skippedRepos = @()
$failedRepos = @()
$failedNonGovernedRepos = @()

# ------------------------------------------------------------------------------
# 4a. Publish readiness (RULE-LCM-013 item 4, CRP-406 revision 4, operator 2026-12-15: publish is not push; every
#     published repository passes the general readiness check first; a failing repository is not published; no bypass)
# ------------------------------------------------------------------------------
$readinessScript = Join-Path $workspaceRoot 'LCM_Inventory\tools\Test-GeneralReadiness.ps1'
$readinessFailedRepos = @()
foreach ($publishState in @($repositoryStates)) {
    $readinessOutput = @()
    $readinessPassed = $true
    try {
        $readinessOutput = @(& $readinessScript -RepositoryPath $publishState.Path 6>&1 2>&1 3>&1)
    } catch {
        $readinessPassed = $false
        $readinessOutput += $_.Exception.Message
    }
    if ($readinessPassed) {
        Write-Host "  [PUBLISH CHECK] [$($publishState.Name)] general readiness passed." -ForegroundColor Green
        continue
    }
    $reason = [string]@($readinessOutput)[-1]
    $reason = $reason -replace "^General readiness quality gate failed for '[^']+': ", ''
    # CRP-439: known deterministic repairs (gate 1 rules link, gate 2 UTF-8 BOM) are applied, re-checked and committed
    # as a checkpoint; only a repository with no other pending change is repaired (the commit holds the repair only).
    $failedGates = @([regex]::Matches($reason, 'Gate (\d+):') | ForEach-Object { [int]$_.Groups[1].Value } | Select-Object -Unique)
    $repairable = ($failedGates.Count -gt 0) -and (@($failedGates | Where-Object { $_ -notin @(1, 2) }).Count -eq 0)
    $pendingBefore = @(git -C $publishState.Path status --porcelain 2>$null | Where-Object { $_ })
    if ($repairable -and $pendingBefore.Count -eq 0 -and -not $DryRun) {
        Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] gate(s) $($failedGates -join ', '): applying the known repair." -ForegroundColor Yellow
        if ($failedGates -contains 1) {
            & (Join-Path $workspaceRoot 'LCM_Inventory\tools\Repair-LCMRules.ps1') -TargetRepository $publishState.Name 2>&1 | ForEach-Object { Write-Host "    $_" }
        }
        if ($failedGates -contains 2) {
            Import-Module -Name (Join-Path $workspaceRoot 'LCM_Inventory\modules\LcmRuntimeAtoms.psm1') -Force
            & (Get-LcmRuntimePath -Key 'python') -I (Join-Path $workspaceRoot 'LCM_Inventory\tools\Repair-LcmLineEndings.py') --apply --strip-bom --quiet $publishState.Path 2>&1 | ForEach-Object { Write-Host "    $_" }
        }
        $repairPassed = $true
        try { $null = @(& $readinessScript -RepositoryPath $publishState.Path 6>&1 2>&1 3>&1) } catch { $repairPassed = $false }
        $repairChanged = @(git -C $publishState.Path status --porcelain 2>$null | Where-Object { $_ })
        if ($repairPassed -and $repairChanged.Count -gt 0) {
            $env:LCM_COMMIT_KIND = 'checkpoint'
            try {
                git -C $publishState.Path add -A 2>&1 | Out-Null
                git -C $publishState.Path commit -m ("chore(readiness): PUBLISH repair of gate(s) {0} ({1}; CRP-439, checkpoint)" -f ($failedGates -join ', '), $reason) 2>&1 | ForEach-Object { Write-Host "    $_" }
            } finally {
                Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue
            }
            if (0 -eq $LASTEXITCODE) {
                $publishState.AheadCount = [int]$publishState.AheadCount + 1
                Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] repaired, readiness passed, checkpoint commit made." -ForegroundColor Green
                Add-Content -LiteralPath $cmLogFile -Encoding UTF8 -Value ("[{0}] [SUCCESS] [Target: {1}] PUBLISH_REPAIR - gate(s) {2} repaired ({3}); checkpoint commit (CRP-439)" -f (Get-Date -Format 'yyyy-MM-dd HH:mm:ss'), $publishState.Name, ($failedGates -join ', '), $reason)
                continue
            }
            Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] checkpoint commit failed." -ForegroundColor Red
        } elseif (-not $repairPassed) {
            Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] readiness still fails after the repair; the changes stay uncommitted for review." -ForegroundColor Red
        }
    } elseif ($repairable -and $DryRun) {
        Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] [DRY RUN] would repair gate(s) $($failedGates -join ', ') (rules link: Repair-LCMRules.ps1; BOM: Repair-LcmLineEndings.py --apply --strip-bom), re-check, commit as checkpoint and push." -ForegroundColor Yellow
    } elseif ($repairable -and $pendingBefore.Count -gt 0) {
        Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] not repaired: the repository has other pending changes ($($pendingBefore.Count))." -ForegroundColor Yellow
    } elseif (-not $repairable) {
        Write-Host "  [PUBLISH REPAIR] [$($publishState.Name)] no automatic repair for gate(s) $($failedGates -join ', '); proposed step: fix the reported files, then COMPLETE and PUBLISH." -ForegroundColor Yellow
    }
    Write-Host "  [PUBLISH CHECK] [$($publishState.Name)] general readiness FAILED: $reason -> not published." -ForegroundColor Red
    $publishState | Add-Member -NotePropertyName 'SkipPush' -NotePropertyValue $true -Force
    $readinessFailedRepos += $publishState.Name
    if (Test-LCM_CorePushRepository -RepositoryName $publishState.Name) {
        $failedRepos += $publishState.Name
    } else {
        $failedNonGovernedRepos += $publishState.Name
    }
}

# ------------------------------------------------------------------------------
# 4b. Create missing remotes (CRP-406 revision 3, operator 2026-12-15: a push on a repository without a remote
#     creates the remote; private, owner taken from the LCM_Inventory remote; held repositories excepted)
# ------------------------------------------------------------------------------
$noRemoteStates = @($repositoryStates | Where-Object { $_.PSObject.Properties['NeedsRemote'] -and $_.NeedsRemote -and -not ($_.PSObject.Properties['SkipPush'] -and $_.SkipPush) })
if ($noRemoteStates.Count -gt 0) {
    $ownerUrl = [string](git -C (Join-Path $workspaceRoot 'LCM_Inventory') remote get-url origin 2>$null)
    $remoteOwner = if ($ownerUrl -match 'github\.com[:/]([^/]+)/') { $Matches[1] } else { '' }
    foreach ($noRemote in $noRemoteStates) {
        $commitCount = [int]$noRemote.AheadCount
        if ([string]::IsNullOrWhiteSpace($remoteOwner)) {
            Write-Host "  [$($noRemote.Name)] no remote and no GitHub owner derivable from the LCM_Inventory remote: not pushed." -ForegroundColor Yellow
            $failedNonGovernedRepos += $noRemote.Name
            $noRemote.NeedsRemote = $false
            $noRemote | Add-Member -NotePropertyName 'SkipPush' -NotePropertyValue $true -Force
            continue
        }
        $remoteName = '{0}/{1}' -f $remoteOwner, $noRemote.Name
        if ($DryRun) {
            Write-Host "  [$($noRemote.Name)] [DRY RUN] Would create the private remote $remoteName and push $commitCount commit(s)." -ForegroundColor Yellow
            $noRemote | Add-Member -NotePropertyName 'SkipPush' -NotePropertyValue $true -Force
            continue
        }
        $prevEAP = $ErrorActionPreference
        $ErrorActionPreference = 'Continue'
        $null = gh repo view $remoteName 2>&1
        $remoteExisted = (0 -eq $LASTEXITCODE)
        if ($remoteExisted) {
            $createOutput = git -C $noRemote.Path remote add origin ('https://github.com/{0}.git' -f $remoteName) 2>&1
        } else {
            $createOutput = gh repo create $remoteName --private --source $noRemote.Path --remote origin 2>&1
        }
        $createExit = $LASTEXITCODE
        $ErrorActionPreference = $prevEAP
        if (0 -ne $createExit) {
            Write-Host "  [$($noRemote.Name)] ERROR creating remote ${remoteName}: $createOutput" -ForegroundColor Red
            $failedNonGovernedRepos += $noRemote.Name
            $noRemote | Add-Member -NotePropertyName 'SkipPush' -NotePropertyValue $true -Force
            continue
        }
        $remoteAction = if ($remoteExisted) { 'linked the existing GitHub repository' } else { 'created private remote' }
        Write-Host "  -> [$($noRemote.Name)] $remoteAction $remoteName; first push sets the upstream." -ForegroundColor Green
        $noRemote.HasRemote = $true
        $noRemote | Add-Member -NotePropertyName 'NewRemote' -NotePropertyValue $true -Force
    }
}
foreach ($repositoryState in $repositoryStates) {
    $repoName = $repositoryState.Name
    $repoPath = $repositoryState.Path
    $branch = $repositoryState.Branch
    $aheadCount = $repositoryState.AheadCount
    if ($repositoryState.PSObject.Properties['SkipPush'] -and $repositoryState.SkipPush) { continue }

    if ($DryRun) {
        Write-Host "  [$repoName] [DRY RUN] Would push $aheadCount commit(s) on branch '$branch' to remote 'origin':" -ForegroundColor Yellow
        $commits = git -C $repoPath log "origin/$branch..HEAD" --oneline 2>$null
        if ($commits) {
            foreach ($c in $commits) {
                Write-Host "      * $c" -ForegroundColor Gray
            }
        }
        $pushedRepos += $repoName
        continue
    }

    Write-Host "  [$repoName] PUSHING $aheadCount commit(s) on branch '$branch' to remote 'origin'..." -ForegroundColor Cyan

    # Operator review item 10: a non-governed repository is pushed as plain backup; LCM hooks do not apply there.
    $isGoverned = Test-LCM_GovernedPushRepository -RepositoryName $repoName -InventoryRepositories $inventoryRepositories
    $pushArguments = @('-C', $repoPath, 'push', 'origin', $branch)
    if ($OverwriteRemote -and $repoName -in $requestedRepositories) {
        # CRP-406 revision 4: the local history replaces the remote one (fetch first, so the lease checks the remote state just seen)
        $null = git -C $repoPath fetch -q origin 2>&1
        $pushArguments = @('-C', $repoPath, 'push', '--force-with-lease', '-u', 'origin', $branch)
        Write-Host "    -> [$repoName] -OverwriteRemote: the local history replaces the remote history." -ForegroundColor Yellow
    }
    if ($repositoryState.PSObject.Properties['NewRemote'] -and $repositoryState.NewRemote -and -not ($OverwriteRemote -and $repoName -in $requestedRepositories)) {
        # CRP-406 revision 3: first push to a newly created remote sets the upstream
        $pushArguments = @('-C', $repoPath, 'push', '-u', 'origin', $branch)
    }
    if (-not $isGoverned) {
        $hooksDir = [string](git -C $repoPath rev-parse --git-path hooks 2>$null)
        $hooksPathSetting = [string](git -C $repoPath config core.hooksPath 2>$null)
        if (-not [string]::IsNullOrWhiteSpace($hooksPathSetting)) { $hooksDir = $hooksPathSetting }
        $hookFile = if ([IO.Path]::IsPathRooted($hooksDir)) { Join-Path $hooksDir 'pre-push' } else { Join-Path (Join-Path $repoPath $hooksDir) 'pre-push' }
        if ((Test-Path -LiteralPath $hookFile) -and (Select-String -LiteralPath $hookFile -Pattern 'LCM Standard Pre-Push Hook' -SimpleMatch -Quiet)) {
            $pushArguments += '--no-verify'
            Write-Host "    -> [$repoName] non-governed: LCM pre-push hook not applied (operator requirement 2026-11-20)." -ForegroundColor DarkGray
        }
    }

    $prevEAP = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    $pushOutput = git @pushArguments 2>&1
    $pushExit = $LASTEXITCODE
    $ErrorActionPreference = $prevEAP

    if ($pushExit -eq 0) {
        Write-Host "    -> $pushOutput" -ForegroundColor Green
        $pushedRepos += $repoName
    } else {
        Write-Host "    -> ERROR (Exit Code $pushExit): $pushOutput" -ForegroundColor Red
        if ($isGoverned) {
            $failedRepos += $repoName
        } else {
            # Operator review item 10: reported, never blocks the governed cohort.
            $failedNonGovernedRepos += $repoName
        }
    }
}

$governedRequired = @($pushPlan.RequiredRepositories | Where-Object { Test-LCM_GovernedPushRepository -RepositoryName $_ -InventoryRepositories $inventoryRepositories })
$governedPushed = @($pushedRepos | Where-Object { Test-LCM_GovernedPushRepository -RepositoryName $_ -InventoryRepositories $inventoryRepositories })
$cohortPushed = $failedRepos.Count -eq 0 -and $governedPushed.Count -ge $governedRequired.Count
$pushTimestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
if (-not $cohortPushed) {
    Write-Host "`n  -> PUSH cohort did not complete. No proposal state will transition to 'pushed'." -ForegroundColor Red
}

if ($cohortPushed) {
    if ($DryRun) {
        Write-Host "`n  -> [DRY RUN] Would append PUSH_EXECUTED record to cm_activity.log for: $($pushedRepos -join ', ')" -ForegroundColor Yellow
        foreach ($proposal in $pushPlan.CompletedProposals) {
            Write-Host "      * [DRY RUN] Would transition Proposal $($proposal.Id) in $($proposal.Repository) to 'pushed'" -ForegroundColor Gray
        }
        Write-Host "  -> [DRY RUN] Total $($pushPlan.CompletedProposalIds.Count) completed proposal(s) would transition to 'pushed'." -ForegroundColor Yellow
    } else {
        # BUG-389: the LCM version comes from LCM_AI/.agents/version.json (authority); before, the inventory lookup
        # read a top-level GlobalLCMVersion that does not exist and logged the fallback 10.0.0.
        $lcmVersion = "v$($activeLcmVersion.TrimStart('v'))"
        $logEntry = "[$pushTimestamp] [SUCCESS] [Target: MULTI] [Version: $lcmVersion] [PushDate: $pushTimestamp] [AffectedRepos: $($pushedRepos -join ', ')] PUSH_EXECUTED - Pushed $($pushedRepos.Count) repository/repositories to remote ($($pushedRepos -join ', ')). Reason: $Reason"
        Add-Content -LiteralPath $cmLogFile -Value $logEntry -Encoding UTF8
        Write-Host "`n  -> Appended PUSH_EXECUTED record to cm_activity.log" -ForegroundColor Green

        try {
            # BUG-456: the HKLM write runs in the elevated atom through DO (CRP-343 / CRP-427); DO's answer reports failures.
            Import-Module (Join-Path $workspaceRoot 'LCM_Inventory\modules\LcmDoClient.psm1') -Force
            $registryAtom = Join-Path $workspaceRoot 'LCM_Inventory\tools\Set-LcmMachineRegistry.ps1'
            $regCmd = "& pwsh -NoProfile -ExecutionPolicy Bypass -File '$registryAtom' -KeyPath 'HKLM:\SOFTWARE\LCM' -Name 'MRPushTimeStamp' -Value '$pushTimestamp'"
            $res = Invoke-LcmDaemonCommand -Command $regCmd -Sync -Elevated -TimeoutSeconds 30
            if ($res.exitCode -ne 0) {
                throw "DO did not write the value (status $($res.status)): $($res.stderr)"
            }
            Write-Host "  -> Updated host telemetry HKLM:\SOFTWARE\LCM\MRPushTimeStamp: $pushTimestamp" -ForegroundColor Green
        } catch {
            Write-Warning "Could not update registry MRPushTimeStamp: $($_.Exception.Message)"
        }

        # Transition only completed proposals in the successfully pushed cohort.
        # BUG-438: a repository whose commits are on no remote (held with commits ahead, or without a remote) keeps the
        # items of that repository completed, like a repository still ahead (CRP-406 revision 2).
        $unpushedRepos = @($allRepositoryStates | Where-Object {
                $_.HasGit -and $_.Name -notin $pushedRepos -and (
                    ($_.HasRemote -and [int]$_.AheadCount -gt 0) -or
                    (-not $_.HasRemote -and [int](git -C $_.Path rev-list --count HEAD 2>$null) -gt 0))
            } | ForEach-Object { $_.Name })
        $transitionCount = 0
        foreach ($p in $ledgerJson.proposals) {
            $plannedProposal = @($pushPlan.CompletedProposals | Where-Object { $_.Id -eq [int]$p.id })
            if ($plannedProposal.Count -eq 0) {
                continue
            }
            # CRP-406 revision 2: never pushed while one of the item's repositories is still ahead.
            $stillLocal = @($plannedProposal[0].Repositories | Where-Object { ($_ -in $pushPlan.AheadRepositories -or $_ -in $unpushedRepos) -and $_ -notin $pushedRepos })
            if ($stillLocal.Count -gt 0) {
                Write-Host ('  -> CRP-{0} stays completed: accepted commits not pushed in {1}.' -f $p.id, ($stillLocal -join ', ')) -ForegroundColor Yellow
                continue
            }

            $transitioned = Move-LcmProposalLifecycleState -Id $p.id -State 'pushed' -Details "Pushed to remote ($($pushedRepos -join ', '))"
            $proposalStore = Get-ProposalStore
            $updatedProposal = @($proposalStore.proposals | Where-Object { $_.id -eq $transitioned.id })[0]
            $updatedProposal | Add-Member -NotePropertyName 'pushed_at' -NotePropertyValue $pushTimestamp -Force
            Set-ProposalStore -Store $proposalStore
            $transitionCount++
        }
        if ($transitionCount -gt 0) {
            Write-Host "  -> Transitioned $transitionCount proposal(s) from 'completed' to 'pushed' state in the ledger." -ForegroundColor Green
        }

        # RULE-DEC-005 Post-Push Clean State & Relief Switch Reset
        Write-Host "`n[Clean State Pipeline (RULE-DEC-005)] Resetting development relief switches..." -ForegroundColor Yellow
        try {
            Set-ReviewGranularity -Granularity 'tight' | Out-Null
            Set-TestingMode -Mode 'active' | Out-Null
            $store = Get-ProposalStore
            if ($store.PSObject.Properties['flow_mode']) { $store.flow_mode = 'standard' }
            if ($store.PSObject.Properties['always_proceed']) { $store.always_proceed = $false }
            Set-ProposalStore -Store $store
            Write-Host "  -> Relief switches deactivated: Granularity=tight, TestingMode=active, FlowMode=standard, AlwaysProceed=false." -ForegroundColor Green
        } catch {
            Write-Warning "Failed to reset relief switches: $($_.Exception.Message)"
        }
    }
}

# ------------------------------------------------------------------------------
# Post-Push Automated Cleanup: BCR Scratch & Stale Baseline Purge
# ------------------------------------------------------------------------------
$clearBcrScript = Join-Path $workspaceRoot "LCM_Inventory\tools\Clear-BCReviewTemp.ps1"
if ($cohortPushed -and (Test-Path -LiteralPath $clearBcrScript)) {
    if ($DryRun) {
        Write-Host "`n  -> [DRY RUN] Would execute automated Beyond Compare review scratch cleanup (Clear-BCReviewTemp -All)" -ForegroundColor Yellow
    } else {
        Write-Host "`n[Post-Push Pipeline] Executing automated Beyond Compare review scratch cleanup..." -ForegroundColor Yellow
        & pwsh -File $clearBcrScript -All -NoExplorer
    }
}

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " [SUMMARY] Workspace Push Completed" -ForegroundColor Green
Write-Host " Pushed Repos  : $($pushedRepos.Count) ($($pushedRepos -join ', '))"
Write-Host " Skipped Repos : $($skippedRepos.Count)"
Write-Host " Failed Repos  : $($failedRepos.Count)"
if ($failedNonGovernedRepos.Count -gt 0) {
    Write-Host " Not pushed (non-governed, not blocking): $($failedNonGovernedRepos -join ', ')" -ForegroundColor Yellow
}
Write-Host "==========================================================================" -ForegroundColor Cyan
