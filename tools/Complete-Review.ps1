<#
.SYNOPSIS
    Completes the review of one or more items or of one cohort: one commit per changed repository, lifecycle once.
.DESCRIPTION
    Module: tools/Complete-Review.ps1
    Purpose: Single review-completion entry point (CRP-357). Resolves the target items (CRP-nnn / BUG-nnn / numbers) or one
             cohort (COH-nnn), refuses before any change when a member is not ready, shows a read-only plan (-Plan),
             commits every changed governed repository once with a message naming all members (per-repository commit
             step: Submit-ReviewResult.ps1 -SkipLifecycleSynchronization), then moves every member to completed once.
             Items already completed only get their remaining repositories committed (CRP-346 R1).
    Path: LCM_Inventory/tools/Complete-Review.ps1
    Authors: Rolf, Claude
    Version: 11.0.1
    Date: 2027-01-01 10:08:46
    Implementation Choices (CRP-434): the origin repository of an item is committed too when it is outside the
    governed list of Get-LcmChangedGovernedRepositories (a subsystem such as SystemConfiguration) and has changes on
    disk; before, such an item completed with its own repository left uncommitted.
    Implementation Choices (CRP-371 completion): for an item already completed, each remaining repository's review
             obligation is resolved right after its commit (before: only for open items, after the loop).
    Implementation Choices (CRP-398 T1): the completable states (in_progress through completed) come from the lifecycle
    tables (main path of the rule table); before any commit the lifecycle check (tools/lcm_lifecycle_tables.py check)
    refuses when the rule table, the other rules in place, the lifecycle tables and the code disagree; -Force continues
    with a warning.
    Implementation Choices (BUG-403, operator 2026-12-12 Q1 A): before any commit, tools/lcm_doc_check.py gate refuses a
    repository whose working tree changes functional code without a main-document change, unless a bundle of the
    completed items states "Documentation impact: none (<reason>)"; -Force continues with a warning (RULE-DOC-011).
    Implementation Choices (CRP-406, operator 2026-12-13): -StagedOnly is retired; every repository is committed with its
             disk state (Submit-ReviewResult.ps1 stages it itself), index leftovers never block a rerun.
    Implementation Choices (BUG-399, retired by CRP-406): -StagedOnly limited the completion to the staged manifest of each repository
             (repositories without staged paths are skipped; per-repository step with -StagedOnly), so pending work of
             other items in a shared worktree stays out of the commit; the bookkeeping commit still covers the
             administrative data. Without -StagedOnly the behaviour is unchanged.
    Implementation Choices (BUG-393): before any change, every open member must have its open items passed on
             (tools/lcm_open_items.py check); -Force continues with a warning.
    Implementation Choices (BUG-395, operator 2026-12-09): administrative data MUST be committed with every commit. As the
             last step, the ledger, log and blob changes written by this run and the members' own bundle documents are
             committed in LCM_Inventory (Invoke-LcmBookkeepingCommit); unrelated pending work stays untouched. Skipped when
             a test injects another -SubmitScriptPath; the live-review check (CRP-386) and the backup purge (CRP-358)
             use the same production test, which before never matched when called through Invoke-ProposalAction.ps1.
    Implementation Choices (BUG-513): no member completes without "## Closing" / "### Result" in its Walkthrough
    (tools/lcm_closing.py check, also under -Force); after the commits the tool adds the completion record and sets the
    Specification status.
    Implementation Choices (CRP-386): before any change, every open member with a Live Test script needs a complete
             operator live review (tools/lcm_live_review.py check); -Force continues with a warning; skipped when a
             test injects -SubmitScriptPath.
    Implementation Choices (CRP-358): after a successful completion the restructuring backups of the SQLite stores
             (scratch/db-backups/, tools/lcm_db_store.py --action purge) are deleted; skipped when a test injects -SubmitScriptPath.
             Since the CRP-358 closing part only the backups of the completed members (--items).
    Implementation Choices (CRP-357): Invoke-ProposalAction.ps1 (accept / complete / proceed) and Complete-ReviewCohort.ps1
             forward here; the changed-repository scan is Get-LcmChangedGovernedRepositories in
             modules/LcmReviewCompletionAtoms.psm1. Before, each item of a shared worktree was completed separately and the
             first commit carried all changes under that item's message. Segment 2 (open): the per-repository commit body
             of Submit-ReviewResult.ps1 moves into the atoms module and the old scripts retire after one release.
.PARAMETER Target
    One or more item IDs (CRP-346, BUG-356, 346) or one cohort ID (COH-nnn).
.PARAMETER Details
    Commit message text (the member IDs are prefixed when there is more than one member).
.PARAMETER Plan
    Prints the resolved members and repositories and changes nothing.
.PARAMETER SubmitScriptPath
    Per-repository commit step (default: Submit-ReviewResult.ps1 next to this script; tests inject a stub).
.NOTES
    Caveats: commits only through the per-repository step, which enforces ADMINMODE for rule paths, line-ending
    normalization and the BCR exclusion rule; never pushes.
#>
[CmdletBinding()]
param(
    [Parameter(Position = 0)]
    [string[]]$Target,

    [string]$Details = '',

    [ValidateSet('Completed', 'CompleteWithEdits')]
    [string]$Result = 'Completed',

    [switch]$MinimalTests,

    [switch]$Immediately,

    [switch]$Plan,

    [string]$SubmitScriptPath = (Join-Path $PSScriptRoot 'Submit-ReviewResult.ps1'),

    [string]$WorkspaceRoot = (Split-Path (Split-Path $PSScriptRoot -Parent) -Parent),

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($Help -or $null -eq $Target -or @($Target).Count -eq 0) {
    Write-Host '=========================================================================='
    Write-Host ' COMPLETE REVIEW (Complete-Review)'
    Write-Host '=========================================================================='
    Write-Host 'USAGE:'
    Write-Host '  pwsh LCM_Inventory/tools/Complete-Review.ps1 <CRP-nnn|BUG-nnn|nnn>... [-Details <text>] [-Plan] [-MinimalTests] [-h]'
    Write-Host '  pwsh LCM_Inventory/tools/Complete-Review.ps1 COH-nnn [-Details <text>] [-Plan]'
    Write-Host 'PARAMETERS:'
    Write-Host '  <targets>      : Items to complete together, or one cohort'
    Write-Host '  -Details       : Commit message text'
    Write-Host '  -Plan          : Show members and repositories only'
    Write-Host '  -MinimalTests  : Record test_scope minimal'
    Write-Host '  -Immediately   : Implicit acceptance, no review needed (alias of -Force, RULE-REV-001)'
    Write-Host '  -Help          : Displays this help screen'
    Write-Host '=========================================================================='
    return
}

Import-Module -Name (Join-Path $PSScriptRoot '..\modules\ProposalManager.psm1') -Force
Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmLifecycleData.psm1')  # CRP-398: lifecycle vocabulary accessor
Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmReviewCompletionAtoms.psm1') -Force

# BUG-395: test mode = a submit step other than the real Submit-ReviewResult.ps1 next to this script. Invoke-ProposalAction.ps1
# passes -SubmitScriptPath explicitly, so testing for the bound parameter skipped the final block in production.
$isProductionSubmit = [System.IO.Path]::GetFullPath($SubmitScriptPath) -eq [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot 'Submit-ReviewResult.ps1'))

$targets = @($Target | ForEach-Object { $_ -split ',' } | ForEach-Object { $_.Trim() } | Where-Object { $_ })

# CRP-454: IMMEDIATELY COH-<prime> accepts every member without a review
$immediateCohort = ''
if ($Immediately -and $targets.Count -eq 1 -and $targets[0] -match '^COH-\d+$') {
    $immediateCohort = $targets[0]
    $declared = @((Get-ProposalStore) | Where-Object { $_.PSObject.Properties['review_cohorts'] } | ForEach-Object { $_.review_cohorts } | Where-Object { $_.id -eq $immediateCohort -and $_.state -eq 'open' })
    if ($declared.Count -ne 1) { throw "Cohort '$immediateCohort' is not the open review cohort." }
    $targets = @($declared[0].proposal_ids | ForEach-Object { [string]$_ })
}

# CRP-454: no completion, also not under IMMEDIATELY, while a Plan or Walkthrough is still the scaffold placeholder
function Assert-LcmBundleWritten([object[]]$Items) {
    $unwritten = foreach ($item in $Items) {
        if (-not $item.PSObject.Properties['bundle_dir'] -or [string]::IsNullOrWhiteSpace([string]$item.bundle_dir)) { continue }
        $bundle = Join-Path (Join-Path $WorkspaceRoot 'LCM_Inventory') ([string]$item.bundle_dir)
        if (-not (Test-Path -LiteralPath $bundle)) { continue }
        foreach ($document in @(Get-ChildItem -LiteralPath $bundle -File -Filter '*.md' | Where-Object { $_.Name -match '^(Implementation[ _]Plan|Walkthrough)' })) {
            if ([System.IO.File]::ReadAllText($document.FullName) -match '(?m)^Not written yet:') { $document.Name }
        }
    }
    if (@($unwritten).Count -gt 0) {
        throw ('Not ready for completion (no change made): bundle document(s) not written: {0} (RULE-DOC-011).' -f (@($unwritten) -join ', '))
    }
}

function Save-LcmForeignBundles {
    # CRP-522: the completion record in another repository is committed with the completion
    param([object[]]$Members, [string]$Label)
    $foreign = Get-LcmForeignBundlePaths -Members $Members -WorkspaceRoot $WorkspaceRoot
    foreach ($repository in $foreign.Keys) {
        $sha = Invoke-LcmBookkeepingCommit -RepositoryPath $repository -BundlePaths $foreign[$repository] -Message ('chore(ledger): completion record of {0} (CRP-522)' -f $Label)
        if ($sha) { Write-Host ('Completion record committed: {0} {1}.' -f (Split-Path $repository -Leaf), $sha) -ForegroundColor Green }
    }
}

function Invoke-LcmClosing {
    # BUG-513: closing section of the item documents
    param([string]$Action, [string[]]$Items, [string]$Commits = '')
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $closingArgs = @('-I', (Join-Path $PSScriptRoot 'lcm_closing.py'), $Action, '--items', ($Items -join ','))
    if ($Action -eq 'write') { $closingArgs += @('--commits', $Commits, '--user', $env:USERNAME) }
    $closingOut = @(& (Get-LcmRuntimePath -Key 'python') @closingArgs 2>&1)
    $closingExit = $LASTEXITCODE
    $closingOut | ForEach-Object { Write-Host $_ }
    if (0 -ne $closingExit) { throw 'Not ready for completion (no change made): closing section missing or not written (BUG-513).' }
}

# ----------------------------------------------------------------------------- cohort
if ($targets.Count -eq 1 -and $targets[0] -match '^COH-\d+$') {
    $cohortId = $targets[0]
    $cohortPlan = Get-LcmReviewCohortCompletionPlan -CohortId $cohortId
    foreach ($repositoryPlan in $cohortPlan.Repositories) {
        $repoPath = if ($repositoryPlan.Repository -eq 'Git_Repositories') { $WorkspaceRoot } else { Join-Path $WorkspaceRoot $repositoryPlan.Repository }
        if (-not (Test-Path -LiteralPath (Join-Path $repoPath '.git'))) { throw "Cohort repository '$($repositoryPlan.Repository)' is not a Git repository." }
    }
    if ($Plan) {
        Write-Host "Cohort $cohortId : repositories $(@($cohortPlan.Repositories.Repository) -join ', ')" -ForegroundColor Cyan
        return $cohortPlan
    }
    $cohortIds = @($cohortPlan.Repositories | ForEach-Object { $_.Members } | ForEach-Object { [int]$_.Id })
    Assert-LcmBundleWritten @((Get-ProposalStore).proposals | Where-Object { [int]$_.id -in $cohortIds })
    $closingIds = @($cohortPlan.Repositories | ForEach-Object { $_.Members } | ForEach-Object { 'CRP-{0:D3}' -f [int]$_.Id } | Select-Object -Unique)
    if ($isProductionSubmit) { Invoke-LcmClosing -Action check -Items $closingIds }
    $reviewReceiptPaths = @{}
    $cohortCommits = [ordered]@{}  # CRP-517: the closing record lists the commits, also for a cohort
    foreach ($repositoryPlan in $cohortPlan.Repositories) {
        $members = @($repositoryPlan.Members)
        $primary = @($members | Where-Object { $_.Id -eq [int]$cohortId.Substring(4) })
        $submissionMember = if ($primary.Count -gt 0) { $primary[0] } else { $members[0] }
        if ($null -eq $submissionMember) { throw "Cohort '$cohortId' has no review member in repository '$($repositoryPlan.Repository)'." }
        $submission = @(& $SubmitScriptPath -RepositoryPath $repositoryPlan.Repository -CRP $submissionMember.Identity -Result Completed -Notes $Details -SkipLifecycleSynchronization)
        $receipt = @($submission | Where-Object { $_ -is [psobject] -and $_.PSObject.Properties['ReviewReceiptPath'] })[-1]
        if ($null -eq $receipt -or [string]::IsNullOrWhiteSpace([string]$receipt.ReviewReceiptPath)) {
            throw "Accepted review commit for '$($repositoryPlan.Repository)' did not produce a review receipt."
        }
        $reviewReceiptPaths[[string]$repositoryPlan.Repository] = [string]$receipt.ReviewReceiptPath
        $cohortCommits[[string]$repositoryPlan.Repository] = if ($receipt.PSObject.Properties['CommitSha']) { [string]$receipt.CommitSha } else { '' }
    }
    $updated = Complete-LcmReviewCohortAcceptance -CohortId $cohortId -ResolutionReceiptPath $cohortPlan.ReceiptPath -ReviewReceiptPaths $reviewReceiptPaths -Details $Details
    if ($isProductionSubmit) {
        Invoke-LcmClosing -Action write -Items $closingIds -Commits (Format-LcmCommitList -Commits $cohortCommits)
        Save-LcmForeignBundles -Members @((Get-ProposalStore).proposals | Where-Object { [int]$_.id -in $cohortIds }) -Label $cohortId
    }
    Write-Host "Completed accepted review cohort $cohortId atomically: $(@($updated).Count) member(s)." -ForegroundColor Green
    return $updated
}

# ----------------------------------------------------------------------------- items
$store = Get-ProposalStore
$members = foreach ($t in $targets) {
    $match = @($store.proposals | Where-Object {
            $tag = if ($_.PSObject.Properties['crp_id'] -and $_.crp_id) { [string]$_.crp_id } else { '' }
            $tag -eq $t -or [string]$_.id -eq $t -or ($t -match '^\d+$' -and [int]$_.id -eq [int]$t)
        })
    if ($match.Count -ne 1) { throw "Target '$t' must resolve to exactly one proposal; found $($match.Count)." }
    $match[0]
}
$members = @($members | Sort-Object { [int]$_.id } -Unique)
$completableStates = @(Get-LcmLifecycleStates -From in_progress -Through completed)  # CRP-398: main path of the rule table
$notReady = @($members | Where-Object { [string]$_.state -notin $completableStates })
if ($notReady.Count -gt 0) {
    throw ("Not ready for completion (no change made): {0}." -f (@($notReady | ForEach-Object { '{0} is {1}' -f $_.crp_id, $_.state }) -join '; '))
}
# CRP-454: IMMEDIATELY on a single member of the open cohort accepts that member only; the cohort completes later
if ($Immediately -and -not $immediateCohort -and $members.Count -eq 1) {
    $cohortStore = Get-ProposalStore
    $owner = @($cohortStore | Where-Object { $_.PSObject.Properties['review_cohorts'] } | ForEach-Object { $_.review_cohorts } | Where-Object { $_.state -eq 'open' -and [int]$members[0].id -in @($_.proposal_ids) -and @($_.proposal_ids).Count -gt 1 })
    if ($owner.Count -eq 1) {
        $accepted = @($cohortStore.proposals | Where-Object { $_.id -eq $members[0].id })[0]
        $accepted | Add-Member -NotePropertyName 'bcr_bypass_authorized' -NotePropertyValue $true -Force
        $accepted | Add-Member -NotePropertyName 'bcr_bypass_authorized_by' -NotePropertyValue $env:USERNAME -Force
        $accepted | Add-Member -NotePropertyName 'bcr_bypass_authorized_at' -NotePropertyValue (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') -Force
        Set-ProposalStore -Store $cohortStore
        Write-Host ("Accepted {0} without review; it completes with cohort {1} once the other members are reviewed." -f $members[0].crp_id, $owner[0].id) -ForegroundColor Green
        return
    }
}

$open = @($members | Where-Object { [string]$_.state -ne 'completed' })
# BUG-467: documents, documentation and rules are checked before anything changes, also for items already in review
if ($isProductionSubmit -and -not $Plan) { foreach ($m in $open) { Assert-LcmReadiness -Proposal $m -ToState 'completed' } }
$identities = @($members | ForEach-Object { [string]$_.crp_id })
# BUG-513: the closing result is checked before anything changes
if ($isProductionSubmit -and -not $Plan -and $open.Count -gt 0) { Invoke-LcmClosing -Action check -Items @($open | ForEach-Object { [string]$_.crp_id }) }
# CRP-535 (RULE-REV-016): an AI caller needs the operator's confirmation at the screen.
if ($isProductionSubmit -and -not $Plan -and $open.Count -gt 0) {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmOperatorConfirm.psm1')
    Assert-LcmOperatorConfirmed -Text ('Accept and commit {0}' -f (@($open | ForEach-Object { [string]$_.crp_id }) -join ', ')) -Root $WorkspaceRoot
}
if (-not $Plan) { Assert-LcmBundleWritten $members }

# CRP-386: the acceptance review (AR) needs a complete operator live review for items with a Live Test script
if ($isProductionSubmit) {
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $liveReviewScript = Join-Path $PSScriptRoot 'lcm_live_review.py'
    $incomplete = foreach ($m in $open) {
        $checkOut = @(& (Get-LcmRuntimePath -Key 'python') -I $liveReviewScript check ([string]$m.crp_id) 2>&1)
        if (0 -ne $LASTEXITCODE) { ($checkOut -join ' ') }
    }
    if (@($incomplete).Count -gt 0) {
        if ($Immediately) {
            Write-Warning ('Live review incomplete, continued under -Force: {0}' -f (@($incomplete) -join '; '))
        } else {
            throw ('Not ready for completion (no change made): live review incomplete: {0}' -f (@($incomplete) -join '; '))
        }
    }
}

# BUG-393: open items must be passed on before completion (items already verified / in_review are checked here)
if ($isProductionSubmit) {
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $openItemsScript = Join-Path $PSScriptRoot 'lcm_open_items.py'
    $unpassed = foreach ($m in $open) {
        $openItemsOut = @(& (Get-LcmRuntimePath -Key 'python') -I $openItemsScript check ([string]$m.crp_id) 2>&1)
        if (1 -eq $LASTEXITCODE) { ($openItemsOut -join ' ') }
    }
    if (@($unpassed).Count -gt 0) {
        throw ('Not ready for completion (no change made): open items not passed on (BUG-393): {0}' -f (@($unpassed) -join '; '))
    }
}

$changed = @(Get-LcmChangedGovernedRepositories -WorkspaceRoot $WorkspaceRoot)
$obligationRepos = @($members | ForEach-Object { Get-LcmProposalReviewObligations -Proposal $_ -UnresolvedOnly } | ForEach-Object { [string]$_.repository })
# CRP-434: the origin repository of an item outside the governed list (e.g. SystemConfiguration) when it has changes
$originRepos = @($members | ForEach-Object {
        $member = $_
        $origin = if ($member.PSObject.Properties['origin_repo']) { [string]$member.origin_repo } elseif ($member.PSObject.Properties['OriginRepo']) { [string]$member.OriginRepo } else { '' }
        if (-not [string]::IsNullOrWhiteSpace($origin) -and $changed -notcontains $origin) {
            $originPath = Join-Path $WorkspaceRoot $origin
            # BUG-455: only committable changes count; excluded files alone leave a lifecycle-only completion
            if ((Test-Path -LiteralPath (Join-Path $originPath '.git')) -and @((Get-LcmCommitPathSet -RepositoryPath $originPath).Committable).Count -gt 0) { $origin }
        }
    })
$repositories = @(@($obligationRepos) + @($changed) + @($originRepos) | Where-Object { $_ } | Select-Object -Unique)

# BUG-403 (operator 2026-12-12 Q1 A): functional code is committed only together with its main documentation
if ($isProductionSubmit -and -not $Plan -and $repositories.Count -gt 0) {
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $docCheckScript = Join-Path $PSScriptRoot 'lcm_doc_check.py'
    $docGateArgs = @('-I', $docCheckScript, 'gate', '--items', ($identities -join ','))
    foreach ($docRepo in $repositories) { $docGateArgs += @('--repo', [string]$docRepo) }
    $docGateOut = @(& (Get-LcmRuntimePath -Key 'python') @docGateArgs 2>&1)
    $docGateOut | ForEach-Object { Write-Host $_ }
    if (1 -eq $LASTEXITCODE) {
        throw 'Not ready for completion (no change made): main documentation not updated (BUG-403, RULE-DOC-011); see [DOC-GATE] lines above.'
    }
}

# CRP-398 T1: rule table = other rules in place = lifecycle tables = code, before any commit
if ($isProductionSubmit -and -not $Plan -and $repositories.Count -gt 0) {
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $lifecycleOut = @(& (Get-LcmRuntimePath -Key 'python') -I (Join-Path $PSScriptRoot 'lcm_lifecycle_tables.py') --action check 2>&1)
    $lifecycleExit = $LASTEXITCODE
    $lifecycleOut | ForEach-Object { Write-Host $_ }
    if (0 -ne $lifecycleExit) {
        throw 'Not ready for completion (no change made): lifecycle rule, tables and code disagree (CRP-398); see [LIFECYCLE-CHECK] lines above.'
    }
}

Write-Host ("Completion plan: members {0}; repositories {1}." -f ($identities -join ', '), $(if ($repositories.Count) { $repositories -join ', ' } else { 'none (lifecycle only)' })) -ForegroundColor Cyan
if ($Plan) {
    return [pscustomobject]@{ Members = $identities; Repositories = $repositories }
}

foreach ($m in $open) {
    if ([string]$m.state -eq 'in_progress') { $null = Move-LcmProposalLifecycleState -Id $m.id -State 'verified' -Details 'Auto-transitioned to verified for review completion (CRP-357)' }
    if ([string]$m.state -in @('in_progress', 'verified')) { $null = Move-LcmProposalLifecycleState -Id $m.id -State 'in_review' -Details 'Auto-transitioned to in_review for review completion (CRP-357)' }
}

$message = if ($identities.Count -gt 1) { '[{0}] {1}' -f ($identities -join ', '), $Details } else { $Details }
if ([string]::IsNullOrWhiteSpace($message)) { $message = "Review completion: $($identities -join ', ')" }
$commits = [ordered]@{}
$receipts = @{}
foreach ($repository in $repositories) {
    $submitArgs = @{ RepositoryPath = $repository; Result = $Result; Notes = $message }
    if ($MinimalTests) { $submitArgs.MinimalTests = $true }
    if ($Immediately) { $submitArgs.Force = $true }
    if ($open.Count -gt 0) {
        $submitArgs.CRP = [string]$open[0].crp_id
        $submitArgs.SkipLifecycleSynchronization = $true
    } else {
        # all members completed: the remaining repository is recorded as an obligation of the first member (CRP-346 R1)
        $submitArgs.CRP = [string]$members[0].crp_id
        $null = Register-LcmCrossRepositoryReviewObligation -Id $members[0].id -Repository $repository -Reason 'Remaining repository of a completed item (CRP-346 R1, CRP-357).'
        # BUG-399: no obligation exists for the origin repository; the per-repository step commits it without a lifecycle change
        $submitArgs.SkipLifecycleSynchronization = $true
    }
    $out = @(& $SubmitScriptPath @submitArgs)
    $receipt = @($out | Where-Object { $_ -is [psobject] -and $_.PSObject.Properties['CommitSha'] })
    $commits[$repository] = if ($receipt.Count) { [string]$receipt[-1].CommitSha } else { '' }
    $receipts[$repository] = if ($receipt.Count -and $receipt[-1].PSObject.Properties['ReviewReceiptPath']) { [string]$receipt[-1].ReviewReceiptPath } else { 'none (no receipt returned)' }
    # CRP-371 completion: the obligation of a remaining repository of a completed item is resolved right after its commit;
    # left open, the next repository's step refused ("blocking 1 - REVIEW component(s) remain")
    # CRP-406 revision 2: the same holds while the item is still open (a remaining repository registered before
    # completion, e.g. MSG_file_conversion): its obligation is resolved right after its commit, not after the loop
    if ($commits[$repository]) {
        $owners = @(if ($open.Count -gt 0) { $open } else { $members[0] })
        foreach ($owner in $owners) {
            # the origin repository has no obligation (BUG-399): resolve only an open one
            $fresh = @((Get-ProposalStore).proposals | Where-Object { [int]$_.id -eq [int]$owner.id })[0]
            if (@(Get-LcmProposalReviewObligations -Proposal $fresh -UnresolvedOnly | Where-Object { [string]$_.repository -eq $repository }).Count -gt 0) {
                $null = Complete-LcmCrossRepositoryReviewObligation -Id $owner.id -Repository $repository -ReviewReceiptPath $receipts[$repository] -CommitSha $commits[$repository]
            }
        }
    }
}

$shaText = Format-LcmCommitList -Commits $commits
foreach ($m in $open) {
    $s = Get-ProposalStore
    $p = @($s.proposals | Where-Object { [int]$_.id -eq [int]$m.id })[0]
    $p | Add-Member -NotePropertyName 'bcr_disposition' -NotePropertyValue $Result -Force
    if ($Immediately) {  # CRP-454: the instruction IMMEDIATELY is recorded as a fact of the item
        $p | Add-Member -NotePropertyName 'bcr_bypass_authorized' -NotePropertyValue $true -Force
        $p | Add-Member -NotePropertyName 'bcr_bypass_authorized_by' -NotePropertyValue $env:USERNAME -Force
        $p | Add-Member -NotePropertyName 'bcr_bypass_authorized_at' -NotePropertyValue (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') -Force
        if ($immediateCohort) { $p | Add-Member -NotePropertyName 'bcr_scope' -NotePropertyValue $immediateCohort -Force }
    }
    $p | Add-Member -NotePropertyName 'bcr_disposition_at' -NotePropertyValue (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') -Force
    $p | Add-Member -NotePropertyName 'bcr_disposition_notes' -NotePropertyValue $message -Force
    if ($MinimalTests) {
        $p | Add-Member -NotePropertyName 'test_scope' -NotePropertyValue 'minimal' -Force
        $p | Add-Member -NotePropertyName 'minimal_tests' -NotePropertyValue $true -Force
    }
    Set-ProposalStore -Store $s
    foreach ($ob in @(Get-LcmProposalReviewObligations -Proposal $p -UnresolvedOnly)) {
        if ($commits.Contains([string]$ob.repository)) {
            $null = Complete-LcmCrossRepositoryReviewObligation -Id $p.id -Repository ([string]$ob.repository) -ReviewReceiptPath $receipts[[string]$ob.repository] -CommitSha $commits[[string]$ob.repository]
        }
    }    # CRP-406 revision 2: every repository committed with the item is recorded as a completed obligation (the origin
    # repository excepted, Register returns nothing for it), so PUBLISH knows all repositories of the item
    foreach ($repository in @($commits.Keys)) {
        if (-not $commits[$repository]) { continue }
        $known = @(Get-LcmProposalReviewObligations -Proposal $p | Where-Object { [string]$_.repository -eq $repository })
        if ($known.Count -gt 0) { continue }
        $registered = Register-LcmCrossRepositoryReviewObligation -Id $p.id -Repository $repository -Reason 'Repository committed with the item (CRP-406 revision 2).'
        if ($null -ne $registered) {
            $null = Complete-LcmCrossRepositoryReviewObligation -Id $p.id -Repository $repository -ReviewReceiptPath $receipts[$repository] -CommitSha $commits[$repository]
        }
    }
    $null = Move-LcmProposalLifecycleState -Id $m.id -State 'completed' -Details ("Review completed together with {0} ({1})." -f ($identities -join ', '), $(if ($shaText) { $shaText } else { 'no repository change' }))
}
if ($immediateCohort) { $null = Set-LcmReviewCohort -Action close -CohortId $immediateCohort }  # CRP-454
Write-Host ("Completed {0}; commits: {1}." -f ($identities -join ', '), $(if ($shaText) { $shaText } else { 'none' })) -ForegroundColor Green
if ($isProductionSubmit) {
    # CRP-358: restructuring backups are deleted once the completion checks passed (learned advice 2026-11-18)
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    & (Get-LcmRuntimePath -Key 'python') -I (Join-Path $PSScriptRoot 'lcm_db_store.py') --action purge --items ($identities -join ',')

    if ($open.Count -gt 0) { Invoke-LcmClosing -Action write -Items @($open | ForEach-Object { [string]$_.crp_id }) -Commits $shaText }
    if ($open.Count -gt 0) {
        # CRP-536: open points of the closing become rows of the running review table; a failure never undoes a completion.
        $rowArgs = @('-I', (Join-Path $PSScriptRoot 'lcm_open_rows.py'), '--root', $WorkspaceRoot, '--item') + @($open | ForEach-Object { [string]$_.crp_id })
        & (Get-LcmRuntimePath -Key 'python') @rowArgs | ForEach-Object { Write-Host $_ }
    }

    Save-LcmForeignBundles -Members $members -Label ($identities -join ', ')

    # BUG-395: the bookkeeping this run wrote after its review commits is committed in the same run
    $inventoryPath = Join-Path $WorkspaceRoot 'LCM_Inventory'
    $bundlePaths = @($members | ForEach-Object { if ($_.PSObject.Properties['bundle_dir'] -and $_.bundle_dir) { [string]$_.bundle_dir } })
    $bookkeepingSha = Invoke-LcmBookkeepingCommit -RepositoryPath $inventoryPath -BundlePaths $bundlePaths -Message ('chore(ledger): completion bookkeeping of {0} (BUG-395)' -f ($identities -join ', '))
    if ($bookkeepingSha) {
        $commits['LCM_Inventory (bookkeeping)'] = $bookkeepingSha
        Write-Host ("Bookkeeping committed: LCM_Inventory {0}." -f $bookkeepingSha) -ForegroundColor Green
    }
}
return [pscustomobject]@{ Members = $identities; Commits = $commits }
