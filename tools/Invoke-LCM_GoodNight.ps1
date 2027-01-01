<#
.SYNOPSIS
  Comprehensive end-of-day workspace save, log archival, and remote synchronization engine for LCM.
.DESCRIPTION
  Module: tools/Invoke-LCM_GoodNight.ps1
  Purpose: Executes the canonical LCM "Good Night" / "Save All" sequence:
           1. Scans workspace repositories for uncommitted changes and reports working-tree state.
           2. Save all: writes the session memory (Save-AllSessionMemory.ps1) and corrects stale LCM version lines.
           3. Archives daemon-log evidence before any publish-owned maintenance can change it, then removes old,
              unused temporary items of LCM_Inventory/scratch (lcm_scratch_cleanup.py, CRP-448; -DryRun only lists).
           4. Refreshes Control Hub data and AI governance exports (Update-Gemini.ps1, Show-LcmControl.ps1 -NoLaunch).
           5. Checkpoint commit of every Git repository below the git root that has changes (RULE-REV-001 item 7).
           6. Only with -Push: Git push with hooks of every repository ahead of its upstream (no publish, CRP-531).
              Step 2 also records the AI host as Resume Host (lcm_resume_host.py, CRP-451).
           7. Logs structured [GOOD_NIGHT] audit receipt to cm_activity.log.
  Path: LCM_Inventory/tools/Invoke-LCM_GoodNight.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 11.0.3
  Date: 2027-01-01 10:17:45
  Implementation Choices (BUG-526): after Save All the LCM version lines of the session files are checked against
           version.json and corrected (lcm_version_lines.py).
  Implementation Choices (BUG-478): the root repository is committed last and a repository with nothing staged is
           skipped without a warning.
  Implementation Choices (CRP-406 revision 1, operator 2026-12-15: a commit is a checkpoint of the state, not a
           review statement): every Git repository below the git root is committed (was a hard-coded list of 11);
           the commits declare LCM_COMMIT_KIND=checkpoint to the hook instead of --no-verify; SupportsShouldProcess
           removed (RULE-PS-024).
  Rule: RULE-PS-001 - RULE-PS-021, RULE-LCM-014, RULE-LCM-030, RULE-REV-001
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, Position = 0, HelpMessage = 'Commit and audit reason for the end-of-day push')]
    [string]$Reason = 'chore(workspace): save all and good night - end of day synchronization',

    [Parameter(Mandatory = $false, HelpMessage = 'Git push of every repository ahead of its upstream after committing; no publish. Default: off.')]
    [switch]$Push,

    [Parameter(Mandatory = $false, HelpMessage = 'Skip the commit step (save all, archival and exports only)')]
    [switch]$NoCommit,

    [Parameter(Mandatory = $false, HelpMessage = 'Learned-advice candidates to add to LEARNED_ADVICE.md')]
    [string[]]$Learn = @(),

    [Parameter(Mandatory = $false, HelpMessage = 'Name of the AI writing the candidates')]
    [string]$Author = 'AI',

    [Parameter(Mandatory = $false, HelpMessage = 'Skip Gemini and knowledge base export synchronization')]
    [switch]$SkipGemini,

    [Parameter(Mandatory = $false, HelpMessage = 'AI host running this GoodNight: claude, copilot or antigravity')]
    [string]$AiHost = '',

    [Parameter(Mandatory = $false, HelpMessage = 'The one next step of the workspace, as stated or confirmed by the operator; needs -NextTicket')]
    [string]$NextStep = '',

    [Parameter(Mandatory = $false, HelpMessage = 'Open CRP or BUG that carries -NextStep')]
    [string]$NextTicket = '',

    [Parameter(Mandatory = $false, HelpMessage = 'Simulate the end-of-day sequence without modifying remotes or files')]
    [switch]$DryRun,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($PSVersionTable.PSEdition -ne 'Core' -or $PSVersionTable.PSVersion.Major -lt 7) {
    throw 'Invoke-LCM_GoodNight.ps1 requires PowerShell 7 (pwsh.exe). Windows PowerShell (powershell.exe) is not supported.'
}

$scriptVersion = '11.0.3'
$scriptName = 'Invoke-LCM_GoodNight'

if ($Help) {
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host " LCM WORKSPACE 'GOOD NIGHT' / 'SAVE ALL' PIPELINE (v$($scriptVersion))" -ForegroundColor Cyan
    Write-Host '==========================================================================' -ForegroundColor Cyan
    Write-Host 'SYNOPSIS:' -ForegroundColor Yellow
    Write-Host '  Executes the end-of-day workspace sequence: repository cleanliness preflight,'
    Write-Host '  save all (session memory), daemon-log archival, AI export refresh and commit.'
    Write-Host '  Publishing (push) happens only with -Push.'
    Write-Host ''
    Write-Host 'USAGE:' -ForegroundColor Yellow
    Write-Host '  pwsh LCM_Inventory/tools/Invoke-LCM_GoodNight.ps1 [[-Reason] <str>] [-Push] [-NoCommit] [-Learn <str[]>] [-Author <name>] [-SkipGemini] [-AiHost <name>] [-NextStep <text> -NextTicket <id>] [-DryRun] [-h]'
    Write-Host '  GoodNight'
    Write-Host '  SaveAll'
    Write-Host ''
    Write-Host 'PARAMETERS:' -ForegroundColor Yellow
    Write-Host '  -Reason      : Commit/audit reason for the push operation'
    Write-Host '  -Push        : Also Git push (no publish) after committing. Default: off, the sequence ends at Committed'
    Write-Host '  -NoCommit    : Skip the commit step'
    Write-Host '  -Learn       : New learned-advice candidates for LEARNED_ADVICE.md'
    Write-Host '  -SkipGemini  : Skip Gemini AI export and knowledge base mirror'
    Write-Host '  -AiHost      : claude, copilot or antigravity; recorded as Resume Host (Claude Code is detected)'
    Write-Host '  -NextStep    : The one next step of the workspace, operator stated or confirmed (with -NextTicket)'
    Write-Host '  -NextTicket  : Open CRP or BUG that carries it'
    Write-Host '  -DryRun      : Simulate the sequence without pushing or deleting'
    Write-Host '  -h, -Help, -? : Displays this comprehensive parameter reference'
    Write-Host '==========================================================================' -ForegroundColor Cyan
    return
}

# ------------------------------------------------------------------------------
# 1. Resolve Workspace Roots
# ------------------------------------------------------------------------------
$contextModule = Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LCM_Context.psm1'
Import-Module -Name $contextModule -Force
$gitRoot = Get-LcmMachineGitRoot
$lcmInventory = Join-Path $gitRoot 'LCM_Inventory'
$toolsDir = Join-Path $lcmInventory 'tools'
$logFile = Join-Path $lcmInventory 'logs\cm_activity.log'

Write-Host '==========================================================================' -ForegroundColor Cyan
Write-Host " LCM WORKSPACE 'GOOD NIGHT' / 'SAVE ALL' SEQUENCE (v$($scriptVersion))" -ForegroundColor Cyan
Write-Host " Git Root      : $gitRoot" -ForegroundColor Cyan
Write-Host " Timestamp     : $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss')" -ForegroundColor Gray
Write-Host '==========================================================================' -ForegroundColor Cyan

# ------------------------------------------------------------------------------
# 2. Preflight Check: Repository Cleanliness
# ------------------------------------------------------------------------------
Write-Host "`n[1/6] Checking Repository Working-Tree Cleanliness..." -ForegroundColor Yellow

# CRP-406 revision 1 (RULE-REV-001 item 7, RULE-LCM-030): every Git repository below the git root is checkpointed,
# so that no state is forgotten; before, a hard-coded list of 11 repositories left the others uncommitted.
$governedRepos = @('Git_Repositories') + @(Get-ChildItem -LiteralPath $gitRoot -Directory -Force | Where-Object { $_.Name -notlike '.*' -and (Test-Path -LiteralPath (Join-Path $_.FullName '.git')) } | ForEach-Object { $_.Name })

$dirtyRepos = [System.Collections.Generic.List[string]]::new()

foreach ($repo in $governedRepos) {
    $repoPath = if ($repo -eq 'Git_Repositories') { $gitRoot } else { Join-Path $gitRoot $repo }
    if (Test-Path -LiteralPath (Join-Path $repoPath '.git')) {
        $status = @(git -C $repoPath status --short 2>$null)
        if ($status.Count -gt 0) {
            $dirtyRepos.Add($repo)
            Write-Host "  [*] $repo has $($status.Count) uncommitted change(s):" -ForegroundColor DarkYellow
            foreach ($s in ($status | Select-Object -First 3)) {
                Write-Host "      $s" -ForegroundColor Gray
            }
            if ($status.Count -gt 3) {
                Write-Host "      ... and $($status.Count - 3) more" -ForegroundColor Gray
            }
        } else {
            Write-Host "  [OK] $repo is clean." -ForegroundColor Green
        }
    }
}

if ($dirtyRepos.Count -gt 0) {
    Write-Warning "Notice: $($dirtyRepos.Count) repository/repositories have uncommitted changes ($($dirtyRepos -join ', ')). They are committed as a checkpoint (RULE-REV-001 item 7); their review status does not change."
}

# ------------------------------------------------------------------------------
# 2b. Save All (session memory only)
# ------------------------------------------------------------------------------
Write-Host "`n[2/6] Save All: Writing Session Memory..." -ForegroundColor Yellow
$saveScript = Join-Path $toolsDir 'Save-AllSessionMemory.ps1'
if (-not (Test-Path -LiteralPath $saveScript)) { throw "Save-AllSessionMemory.ps1 was not found: $saveScript" }
$saveParams = @{ Learn = $Learn; Author = $Author; Quiescent = $true }
if ($DryRun) { $saveParams['DryRun'] = $true }
& $saveScript @saveParams

# CRP-385 (RULE-LCM-030 (8)): one Next Step for the workspace, carried by an open ticket, in section 1.
if ($NextStep -or $NextTicket) {
    if (-not ($NextStep -and $NextTicket)) { throw 'A next step needs both -NextStep and -NextTicket; nothing of it was written.' }
    Import-Module -Name (Join-Path (Split-Path $toolsDir -Parent) 'modules\ProposalManager.psm1')
    $carrier = @(Get-LCM_Proposals | Where-Object { $_.crp_id -eq $NextTicket })
    if ($carrier.Count -ne 1 -or $carrier[0].state -in 'completed', 'pushed', 'withdrawn', 'rejected', 'superseded') {
        throw "$NextTicket is not an open ticket; the next step was not written."
    }
    Import-Module -Name (Join-Path (Split-Path $toolsDir -Parent) 'modules\LcmSessionStateAtoms.psm1') -Force
    $sessionFile = Join-Path $gitRoot 'LCM_AI\.agents\ACTIVE_SESSION.md'
    $session = [IO.File]::ReadAllText($sessionFile)
    $session = Set-LcmSessionWorkspaceField -Content $session -Name 'Next Step' -Value ('{0}: {1}' -f $carrier[0].crp_id, $NextStep) -After 'GoodNight Timestamp'
    if (-not $DryRun) { [IO.File]::WriteAllText($sessionFile, $session, [Text.UTF8Encoding]::new($false)) }
    Write-Host ('  [OK] Next Step: {0}: {1}' -f $carrier[0].crp_id, $NextStep) -ForegroundColor Green
} else {
    Write-Host '  Next Step: unchanged (state it with -NextStep and -NextTicket).' -ForegroundColor Gray
}

# CRP-451 (RULE-LCM-030 (7)): record the host of this GoodNight. Without a named or detected host (operator shell)
# the record of the last host close stays.
if (($AiHost -or $env:CLAUDECODE) -and -not $DryRun) {
    Import-Module -Name (Join-Path (Split-Path $toolsDir -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $hostArgs = @('-I', (Join-Path $toolsDir 'lcm_resume_host.py'), 'set') + @($AiHost | Where-Object { $_ }) + @('--root', $gitRoot)
    & (Get-LcmRuntimePath -Key 'python') @hostArgs
    if (0 -ne $LASTEXITCODE) { Write-Warning 'Resume Host was not recorded (see above).' }
}

# BUG-526: correct stale LCM version lines of the session files before the checkpoint commit (RULE-EFF-002: a
# failure is reported and never stops GoodNight).
$versionScript = Join-Path $toolsDir 'lcm_version_lines.py'
Import-Module -Name (Join-Path (Split-Path $toolsDir -Parent) 'modules\LcmRuntimeAtoms.psm1')
$versionArgs = @('-I', $versionScript, '--root', $gitRoot)
if (-not $DryRun) { $versionArgs += '--apply' }
& (Get-LcmRuntimePath -Key 'python') @versionArgs
if (0 -ne $LASTEXITCODE) { Write-Warning 'LCM version lines need attention (see above).' }

# ------------------------------------------------------------------------------
# 3. Daemon Log Archive
# ------------------------------------------------------------------------------
Write-Host "`n[3/6] Archiving Daemon Logs Before Publish..." -ForegroundColor Yellow
$archiveScript = Join-Path $toolsDir 'Archive-LcmDaemonLogs.ps1'
if (Test-Path -LiteralPath $archiveScript) {
    $archiveParams = @{}
    if ($DryRun) { $archiveParams['DryRun'] = $true }
    $archiveResult = & $archiveScript @archiveParams
    Write-Host "  [OK] Selected $($archiveResult.FilesSelected) daemon log file(s); archived $($archiveResult.FilesArchived)." -ForegroundColor Green
} else {
    throw "Archive-LcmDaemonLogs.ps1 was not found: $archiveScript"
}

# ------------------------------------------------------------------------------
# 3b. Temporary Item Cleanup (CRP-448): a failure is reported and never stops GoodNight (RULE-EFF-002)
# ------------------------------------------------------------------------------
$cleanupScript = Join-Path $toolsDir 'lcm_scratch_cleanup.py'
if (Test-Path -LiteralPath $cleanupScript) {
  Write-Host "`n[3b] Removing Old Temporary Items (scratch, 7 days)..." -ForegroundColor Yellow
  Import-Module -Name (Join-Path (Split-Path $toolsDir -Parent) 'modules\LcmRuntimeAtoms.psm1')
  $cleanupArgs = @('-I', $cleanupScript)
  if (-not $DryRun) { $cleanupArgs += '--apply' }
  & (Get-LcmRuntimePath -Key 'python') @cleanupArgs
  if (0 -ne $LASTEXITCODE) { Write-Warning 'Temporary item cleanup reported failures (see above).' }
}

# ------------------------------------------------------------------------------
# 4. Refresh Exports & Control Hub Artifact
# ------------------------------------------------------------------------------
Write-Host "`n[4/6] Refreshing Control Hub Artifacts & AI Exports..." -ForegroundColor Yellow

if (-not $SkipGemini) {
    $updateGeminiScript = Join-Path $toolsDir 'Update-Gemini.ps1'
    if (Test-Path -LiteralPath $updateGeminiScript) {
        Write-Host "  -> Running Update-Gemini.ps1..." -ForegroundColor Gray
        & pwsh -File $updateGeminiScript
    }
}

$controlScript = Join-Path $toolsDir 'Show-LcmControl.ps1'
if (Test-Path -LiteralPath $controlScript) {
    Write-Host "  -> Compiling Control Hub cache (Show-LcmControl.ps1 -NoLaunch)..." -ForegroundColor Gray
    & pwsh -File $controlScript -NoLaunch
}

# ------------------------------------------------------------------------------
# 5. Remote Push Pipeline (Lockstep Multi-Repo Push)
# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 5. Checkpoint commit (RULE-REV-001 item 7: disk state only, no review statement, no lifecycle or version change)
# ------------------------------------------------------------------------------
$commitFailed = [System.Collections.Generic.List[string]]::new()
if (-not $NoCommit -and -not $DryRun) {
    & (Join-Path $PSScriptRoot 'Test-Guardrail.ps1') -Scan
    if ($LASTEXITCODE -ne 0) {
        Write-Error 'Guardrail scan found a critical structure problem; nothing was committed or published.'
        exit 2
    }
}
if ($NoCommit) {
    Write-Host "`n[5/6] Skipping Commit (-NoCommit specified)." -ForegroundColor DarkGray
} else {
    Write-Host "`n[5/6] Checkpoint commit of every repository with changes..." -ForegroundColor Yellow
    $env:LCM_COMMIT_KIND = 'checkpoint'
    # BUG-478: the root last, it records the commit of a nested repository.
    $commitOrder = @($governedRepos | Where-Object { $_ -ne 'Git_Repositories' }) + @($governedRepos | Where-Object { $_ -eq 'Git_Repositories' })
    foreach ($repo in $commitOrder) {
        $repoPath = if ($repo -eq 'Git_Repositories') { $gitRoot } else { Join-Path $gitRoot $repo }
        if (-not (Test-Path -LiteralPath (Join-Path $repoPath '.git'))) { continue }
        if (@(git -C $repoPath status --short 2>$null).Count -eq 0) { continue }
        if ($DryRun) { Write-Host "  [DryRun] would commit $repo" -ForegroundColor Gray; continue }
        git -C $repoPath add -A 2>&1 | Out-Null
        # BUG-478: changes inside a nested repository show in status but give nothing to commit.
        git -C $repoPath diff --cached --quiet 2>$null
        if ($LASTEXITCODE -eq 0) { continue }
        # Checkpoint commit (CRP-406 revision 1): the hook skips review and version gate for LCM_COMMIT_KIND=checkpoint;
        # all other hook checks run (no --no-verify). Unverified work stays unverified.
        git -C $repoPath commit -m $Reason -m 'Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>' 2>&1 | Out-Null
        if ($LASTEXITCODE -eq 0) {
            Write-Host "  [OK] $repo committed." -ForegroundColor Green
        } else {
            $commitFailed.Add($repo)
            Write-Warning "$repo was not committed (hook or git refused); working tree left as is."
        }
    }
    Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue
}

# The snapshot is refreshed after the commit step so that it records the final state.
if (-not $NoCommit -and -not $DryRun) {
    & $saveScript -Author $Author -Quiescent | Out-Null
    $aiRepo = Join-Path $gitRoot 'LCM_AI'
    git -C $aiRepo add -f -- .agents/ACTIVE_CONTEXT.md .agents/ACTIVE_SESSION.md 2>&1 | Out-Null
    $env:LCM_COMMIT_KIND = 'checkpoint'
    git -C $aiRepo commit -m 'chore(memory): final session snapshot' -m 'Co-authored-by: Copilot <223556219+Copilot@users.noreply.github.com>' -- .agents/ACTIVE_CONTEXT.md .agents/ACTIVE_SESSION.md 2>&1 | Out-Null
    Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue
}

# ------------------------------------------------------------------------------
# 6. Push (only with -Push): the Git action with its hooks, not a publish (CRP-531, RULE-LCM-013)
# ------------------------------------------------------------------------------
if (-not $Push) {
    Write-Host "`n[6/6] Not pushing (default). State is Committed; use -Push to push." -ForegroundColor DarkGray
} else {
    Write-Host "`n[6/6] Pushing every repository that is ahead of its upstream..." -ForegroundColor Yellow
    foreach ($repo in $governedRepos) {
        $repoPath = if ($repo -eq 'Git_Repositories') { $gitRoot } else { Join-Path $gitRoot $repo }
        if (-not (Test-Path -LiteralPath (Join-Path $repoPath '.git'))) { continue }
        $ahead = git -C $repoPath rev-list --count '@{u}..HEAD' 2>$null
        if ($LASTEXITCODE -ne 0 -or [int]$ahead -eq 0) { continue }
        if ($DryRun) { Write-Host "  [DryRun] would push $repo ($ahead)" -ForegroundColor Gray; continue }
        git -C $repoPath push 2>&1 | Out-Host
        if ($LASTEXITCODE -eq 0) { Write-Host "  [OK] $repo pushed." -ForegroundColor Green }
        else { Write-Warning "$repo was not pushed (hook or git refused)." }
    }
}
# ------------------------------------------------------------------------------
# 6. Audit Logging & Summary
# ------------------------------------------------------------------------------
Write-Host "`nAudit receipt..." -ForegroundColor Yellow
$timestamp = Get-Date -Format 'yyyy-MM-dd HH:mm:ss'
$actor = [Security.Principal.WindowsIdentity]::GetCurrent().Name
$auditEntry = "[$timestamp] [GOOD_NIGHT] [Action: SAVE_ALL_AND_GOOD_NIGHT] [User: $actor] [DirtyRepos: $($dirtyRepos.Count)] [NoCommit: $NoCommit] [CommitFailed: $($commitFailed.Count)] [Push: $Push] [DryRun: $DryRun] [ArchivedDaemonLogs: $($archiveResult.FilesArchived)] Sequence completed."

if (-not $DryRun -and (Test-Path -LiteralPath $logFile)) {
    try {
        Add-Content -LiteralPath $logFile -Value $auditEntry -Encoding UTF8
        Write-Host "  [OK] Appended audit receipt to $($logFile)." -ForegroundColor Green
    } catch {
        Write-Warning "Failed to write audit receipt: $($_.Exception.Message)"
    }
}

Write-Host "`n==========================================================================" -ForegroundColor Cyan
Write-Host " GOOD NIGHT SEQUENCE COMPLETED at $timestamp" -ForegroundColor Green
Write-Host " 🌙 Good Night completed at $timestamp. Session is Quiescent." -ForegroundColor Cyan
Write-Host " Have a wonderful rest!" -ForegroundColor Cyan
Write-Host "==========================================================================" -ForegroundColor Cyan
