<#
.SYNOPSIS
    Unified LCM Configuration Management Control Hub & Proposal Lifecycle Manager.
.DESCRIPTION
    Module: tools/Show-LcmControl.ps1
    Purpose: Renders and launches the interactive CM Control Hub single-page web dashboard
             and provides direct terminal/CLI proposal lifecycle date querying.
             Absorbs and consolidates Show-CmControlHub and Show-CrpDates into a single canonical tool.
    Path: tools/Show-LcmControl.ps1
    Authors: Rolf, LCM_AI Engine
    Version: 11.0.0
    Implementation Choices (CRP-382 S3): the Control Hub and Dates artifacts are data-free templates (T1); the pages
    load the ledger and the document index from the daemon (/displays/data/<id>, data service views) and fetch a
    document, the activity log or review receipts on demand (/data/<view>). The render runs only on a format
    change; before, every refresh baked the ledger, every document and both activity logs in (about 5 MB, 5 s).
    Implementation Choices (CRP-398 T4): the App catalog of the payload is the export of the catalog tables of proposals.db
    (tools/lcm_catalog_tables.py export-apps; data/catalog/apps.json retired), same shape as before.
    Implementation Choices (CRP-358 step 4): the ledger is read through Read-LcmProposalDocument (live path = proposals.db).
    Date: 2026-12-29 18:45:17
.PARAMETER ReviewMode
    Opens the Control Hub filtered directly to pending visual reviews requiring Beyond Compare action.
.PARAMETER DatesMode
    Opens the Control Hub focused directly on the CRP Lifecycle Dates & Transition Timeline modal.
.PARAMETER Horizon
    Release horizon filter: 'active' (hides published historical releases < 10.2.0; default), 'all' (complete history), or 'historical'.
.PARAMETER LcmVersion
    Filter proposals by specific LCM version (e.g. 10.2.3, 10.2.1, 10.1.0, 10.0.0).
.PARAMETER Repo
    Pre-selects a specific repository or subsystem filter on launch.
.PARAMETER State
    Pre-selects a plan state filter (e.g. bug, suggested, approved, completed, deferred).
.PARAMETER Id
    Optional array of Proposal IDs to filter in CLI or browser mode.
.PARAMETER StateEvent
    Filter by presence of milestone date (created, in_progress, completed, pushed, deferred).
.PARAMETER CliMode
    Outputs the formatted proposal lifecycle dates table to the terminal without opening a browser.
.PARAMETER Detail
    Displays detailed individual state transition timeline and user notes in CLI mode.
.PARAMETER NoLaunch
    Renders HTML artifacts without opening a Standard Display.
.PARAMETER Pane
    Opens the Control Hub inside an Antigravity IDE editor/side pane instead of an external browser window (Alias: -Panel).
.PARAMETER StartDaemon
    Compatibility switch. Interactive launches use the shared HTTP launcher,
    which performs bounded daemon recovery and never opens a local-file fallback.
.PARAMETER TimerOn
    Display verbose execution timing milestones (Aliases: -Timer, -Timing, -timer-ON). Defaults to false.
.PARAMETER Help
    Displays this parameter reference (Aliases: -h, -?).
.EXAMPLE
    pwsh tools/Show-LcmControl.ps1
.EXAMPLE
    pwsh tools/Show-LcmControl.ps1 -ReviewMode
.EXAMPLE
    pwsh tools/Show-LcmControl.ps1 -Dates
.EXAMPLE
    pwsh tools/Show-LcmControl.ps1 -Cli -Detail
.EXAMPLE
    pwsh tools/Show-LcmControl.ps1 -Id 164
#>

[CmdletBinding()]
param(
    [Parameter(Mandatory = $false, HelpMessage = 'Open in pending visual review mode')]
    [Alias('r', 'DOR', 'DoReview')]
    [switch]$ReviewMode,

    [Parameter(Mandatory = $false, HelpMessage = 'Open in CRP Lifecycle Dates modal mode')]
    [Alias('Dates', 'CrpDates')]
    [switch]$DatesMode,

    [Parameter(Mandatory = $false, HelpMessage = 'Release horizon filter: active (default), all, or historical')]
    [ValidateSet('active', 'all', 'historical')]
    [string]$Horizon = 'active',

    [Parameter(Mandatory = $false, HelpMessage = 'Filter by specific LCM version (e.g. 10.2.3, 10.2.1, 10.1.0, 10.0.0)')]
    [string]$LcmVersion,

    [Parameter(Mandatory = $false, HelpMessage = 'Filter by repository or subsystem')]
    [Alias('Scope')]
    [string]$Repo,

    [Parameter(Mandatory = $false, HelpMessage = 'Filter by authoritative lifecycle state (suggested, in_progress, verified, in_review, completed, pushed, held, withdrawn, rejected, superseded)')]
    [string]$State,

    [Parameter(Mandatory = $false, HelpMessage = 'Optional array of Proposal IDs to filter (e.g. 1, 28, 44, 164)')]
    [object[]]$Id,

    [Parameter(Mandatory = $false, HelpMessage = 'Filter by state change event presence (created, in_progress, completed, pushed, deferred)')]
    [string]$StateEvent,

    [Parameter(Mandatory = $false, HelpMessage = 'Output proposal dates table directly to terminal without launching desktop browser')]
    [Alias('Cli', 'Text', 'NoBrowser')]
    [switch]$CliMode,

    [Parameter(Mandatory = $false, HelpMessage = 'Displays detailed individual state transition timeline in terminal CLI mode')]
    [switch]$Detail,

    [Parameter(Mandatory = $false, HelpMessage = 'Open the lifecycle ledger in terminal detail mode')]
    [switch]$Lifecycle,

    [Parameter(Mandatory = $false, HelpMessage = 'Render HTML data cache without launching desktop browser')]
    [Alias('RenderOnly', 'Render')]
    [switch]$NoLaunch,

    [Parameter(Mandatory = $false, HelpMessage = 'Opens the Control Hub inside an Antigravity IDE editor/side pane')]
    [Alias('Panel')]
    [switch]$Pane,

    [Parameter(Mandatory = $false, HelpMessage = 'Compatibility switch; interactive launches automatically recover the desktop daemon when it is offline')]
    [switch]$StartDaemon,

    [Parameter(Mandatory = $false, HelpMessage = 'Display verbose execution timing telemetry milestones')]
    [Alias('Timer', 'Timing', 'timer-ON')]
    [switch]$TimerOn,

    [Alias('h', '?')]
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# ------------------------------------------------------------------------------
# 0. PowerShell 7 (pwsh) Runtime Enforcement Guard (BUG-126)
# ------------------------------------------------------------------------------
if ($PSVersionTable.PSVersion.Major -lt 7) {
    $pwshCmd = Get-Command pwsh -ErrorAction SilentlyContinue
    if ($pwshCmd) {
        $boundArgs = @()
        foreach ($k in $PSBoundParameters.Keys) {
            $val = $PSBoundParameters[$k]
            if ($val -is [switch] -or $val -is [bool]) {
                if ($val) { $boundArgs += "-$k" }
            } else {
                $boundArgs += "-$k"
                $boundArgs += "$val"
            }
        }
        $proc = Start-Process -FilePath "pwsh.exe" -ArgumentList (@("-NoProfile", "-ExecutionPolicy", "Bypass", "-File", "`"$PSCommandPath`"") + $boundArgs) -Wait -PassThru -NoNewWindow
        exit $proc.ExitCode
    }
}

Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmDisplayVersion.psm1') -Force
$scriptVersion = Get-LcmDisplaySourceVersion -Path $PSCommandPath

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " LCM CONTROL HUB - SAFE ACTIONS (v$scriptVersion)" -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host "SYNOPSIS:" -ForegroundColor Yellow
    Write-Host "  Renders and launches the interactive CM Control Hub single-page web dashboard."
    Write-Host "  The dashboard displays authoritative proposal lifecycle state and routes"
    Write-Host "  lifecycle actions through Invoke-ProposalAction.ps1."
    Write-Host ""
    Write-Host "USAGE:" -ForegroundColor Yellow
    Write-Host "  pwsh tools/Show-LcmControl.ps1 [-Lifecycle] [-Dates] [-ReviewMode] [-Repo <repo>] [-State <state>] [-Id <CRP-ID>] [-Cli] [-StartDaemon] [-h]"
    Write-Host ""
    Write-Host "MODES:" -ForegroundColor Yellow
    Write-Host "  (default)          : Opens full CM Control Hub on interactive desktop"
    Write-Host "  -Dates / -DatesMode: Opens the read-only Dates Standard Display (/dates)"
    Write-Host "  -ReviewMode        : Opens Control Hub filtered to pending Beyond Compare reviews"
    Write-Host "  -Cli / -NoBrowser  : Outputs proposal dates table directly to terminal"
    Write-Host "  -Lifecycle         : Outputs authoritative lifecycle state and transition history in terminal"
    Write-Host "  Offline recovery   : Shared HTTP launcher attempts bounded daemon recovery; no local-file fallback"
    Write-Host ""
    Write-Host "ALIASES & SHORT-NAMES:" -ForegroundColor Yellow
    Write-Host "  ShowLcmControl.cmd : Canonical launcher"
    Write-Host "  ShowCMControlHub   : Compatibility alias"
    Write-Host "  ShowCrpDates       : Compatibility alias"
    Write-Host "  CmHub.cmd / DOR.cmd: Quick desktop dispatchers"
    Write-Host ""
    Write-Host "LIFECYCLE QUICK REFERENCE:" -ForegroundColor Yellow
    Write-Host "  Suggested -> In Progress -> Verified -> In Review -> Completed -> Pushed"
    Write-Host "  BCR accepts exact CRP/BUG, repository, or declared cohort scope; omitted scope previews a bounded cohort."
    Write-Host "  -Immediately (alias -Force) is implicit acceptance: no review, all mandatory checks still apply."
    Write-Host "  Inspect: ShowCM -Lifecycle -Id <CRP-ID>"
    Write-Host "==========================================================================" -ForegroundColor Cyan
    return
}

if ($Lifecycle) {
    $CliMode = $true
    $Detail = $true
}

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
if (-not (Test-Path -LiteralPath $workspaceRoot)) {
    $workspaceRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
}

$script:stopwatch = [System.Diagnostics.Stopwatch]::StartNew()
function Write-TimingLog {
    param([string]$Message)
    if ($TimerOn) {
        Write-Host "  [+$($script:stopwatch.ElapsedMilliseconds)ms] $Message" -ForegroundColor DarkGray
    }
}

$proposalsFile = Join-Path $workspaceRoot "LCM_Inventory\data\proposals\proposals.db"
$htmlTemplateFile = Join-Path $workspaceRoot "LCM_Inventory\assets\CM_CONTROL_HUB.html"
if ($DatesMode) {
    $htmlTemplateFile = Join-Path $workspaceRoot "LCM_Inventory\assets\CM_CRP_DATES_READONLY.html"
}
if (-not (Test-Path -LiteralPath $htmlTemplateFile)) {
    $htmlTemplateFile = Join-Path $workspaceRoot ".github\extensions\lcm-control-hub\control-hub.html"
}
if (-not (Test-Path -LiteralPath $htmlTemplateFile)) {
    $htmlTemplateFile = Join-Path $workspaceRoot "LCM_Inventory\docs\CM_CONTROL_HUB.html"
}

Import-Module -Name (Join-Path (Split-Path -Path $PSScriptRoot -Parent) 'modules\ProposalManager.psm1')  # CRP-358: the live ledger is proposals.db
if (-not (Test-LcmProposalDocument -Path $proposalsFile)) {
    throw "Proposals ledger not found at: $proposalsFile"
}

# ------------------------------------------------------------------------------
# 1. CLI Terminal Mode (Absorbs Show-CrpDates CLI engine)
# ------------------------------------------------------------------------------
if ($CliMode) {
    function Get-ObjProperty {
        param($Object, [string]$PropName, $Default = "-")
        if ($null -eq $Object) { return $Default }
        $prop = $Object.PSObject.Properties[$PropName]
        if ($null -ne $prop -and $null -ne $prop.Value -and $prop.Value -ne '') {
            return [string]$prop.Value
        }
        return $Default
    }

    $rawJson = Read-LcmProposalDocument -Path $proposalsFile
    $list = @($rawJson.proposals)

    if ($Id) {
        $idSet = [System.Collections.Generic.HashSet[int]]::new()
        foreach ($item in $Id) {
            if ($item -match '^\d+$') {
                $null = $idSet.Add([int]$item)
            } elseif ($item -match '(?:crp|bug)-?(\d+)') {
                $null = $idSet.Add([int]$Matches[1])
            }
        }
        $list = @($list | Where-Object { $idSet.Contains([int]$_.id) })
    }

    if ($State) {
        $sNorm = $State.ToLower()
        $list = @($list | Where-Object {
            (Get-ObjProperty $_ 'state').ToLower() -eq $sNorm
        })
    }

    if ($StateEvent) {
        $eNorm = $StateEvent.ToLower()
        $list = @($list | Where-Object {
            $dates = $_.dates
            if ($null -eq $dates) { return $false }
            $hasDate = (Get-ObjProperty $dates $eNorm) -ne '-'
            if (-not $hasDate -and $eNorm -eq 'created') { $hasDate = [bool]$_.timestamp }
            if (-not $hasDate -and $eNorm -eq 'pushed') { $hasDate = [bool]$_.pushed_at }
            return $hasDate
        })
    }

    if ($Horizon -eq 'active') {
        $list = @($list | Where-Object {
            $st = (Get-ObjProperty $_ 'state').ToLower()
            $isTerminal = $st -in @('pushed', 'rejected', 'superseded', 'withdrawn')
            $ver = Get-ObjProperty $_ 'lcm_version' 'Legacy (<10.0)'
            $isActiveVer = $ver -like '10.2.*'
            (-not $isTerminal) -or $isActiveVer
        })
    } elseif ($Horizon -eq 'historical') {
        $list = @($list | Where-Object {
            $ver = Get-ObjProperty $_ 'lcm_version' 'Legacy (<10.0)'
            -not ($ver -like '10.2.*')
        })
    }

    if (-not [string]::IsNullOrWhiteSpace($LcmVersion)) {
        $vNorm = $LcmVersion.ToLower()
        $list = @($list | Where-Object {
            (Get-ObjProperty $_ 'lcm_version' '').ToLower() -like "*$vNorm*"
        })
    }

    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host " LCM PROPOSAL & CRP LIFECYCLE DATES LEDGER" -ForegroundColor Cyan
    Write-Host " Found $($list.Count) proposal(s) matching filter criteria." -ForegroundColor Yellow
    Write-Host "==========================================================================" -ForegroundColor Cyan

    $rows = foreach ($p in $list) {
        $d = if ($p.PSObject.Properties['dates']) { $p.dates } else { $null }
        $created = if ($d) { Get-ObjProperty $d 'created' (Get-ObjProperty $p 'timestamp') } else { Get-ObjProperty $p 'timestamp' }
        $inProg  = if ($d) { Get-ObjProperty $d 'in_progress' } else { '-' }
        $comp    = if ($d) { Get-ObjProperty $d 'completed' } else { '-' }
        $pushed  = if ($d) { Get-ObjProperty $d 'pushed' (Get-ObjProperty $p 'pushed_at') } else { Get-ObjProperty $p 'pushed_at' }
        $qualityDeferred = if ((Get-ObjProperty $p 'quality_checks_deferred' 'false').ToLowerInvariant() -eq 'true') { 'YES' } else { '-' }

        [PSCustomObject]@{
            ID          = $p.id
            Tag         = Get-ObjProperty $p 'crp_id' (Get-ObjProperty $p 'cr_id')
            LCMVer      = Get-ObjProperty $p 'lcm_version' '-'
            Scope       = Get-ObjProperty $p 'origin_repo' 'LCM'
            State       = (Get-ObjProperty $p 'state').ToUpper()
            Status      = (Get-ObjProperty $p 'progress_state' 'undecided').ToUpper()
            Created     = $created
            InProgress  = $inProg
            Completed   = $comp
            Pushed      = $pushed
            QualityDeferred = $qualityDeferred
            Title       = $p.title
        }
    }

    $rows | Sort-Object ID -Descending | Format-Table -Property ID, Tag, LCMVer, Scope, State, Status, QualityDeferred, Created, InProgress, Completed, Pushed, Title -AutoSize

    if ($Detail) {
        Write-Host ""
        Write-Host "=== DETAILED STATE TRANSITION TIMELINES ===" -ForegroundColor Cyan
        foreach ($p in $list) {
            $history = $p.state_history
            if ($history -and $history.Count -gt 0) {
                Write-Host ""
                $crpTag = if ($p.crp_id) { $p.crp_id } else { $p.cr_id }
                Write-Host "Proposal #$($p.id) ($crpTag) - $($p.title)" -ForegroundColor Green
                foreach ($h in $history) {
                    $ts = Get-ObjProperty $h 'timestamp'
                    $st = (Get-ObjProperty $h 'state').ToUpper()
                    $usr = Get-ObjProperty $h 'user' 'User'
                    $note = Get-ObjProperty $h 'note' ''
                    Write-Host "  [$ts] $st by $usr $(if ($note) { '- ' + $note })" -ForegroundColor DarkGray
                }
            }
        }
    }
    return
}

# ------------------------------------------------------------------------------
# 2. GUI Control Hub Dashboard Compilation
# ------------------------------------------------------------------------------
if (-not (Test-Path -LiteralPath $htmlTemplateFile)) {
    throw "CM Control Hub HTML template not found at: $htmlTemplateFile"
}

# CRP-382 S3: the page is a static template; it loads its rows from the daemon data route (/displays/data/<id>,
# views of the data service) at load and on Refresh. The artifact holds no ledger, documents, logs or receipts.
Write-TimingLog "Compiling live template (no data payload)..."

# Resolve active LCM baseline
$lcmBaseline = "10.0.0"
$sessionFile = Join-Path $workspaceRoot ".agents\ACTIVE_SESSION.md"
if (Test-Path -LiteralPath $sessionFile) {
    $sessContent = Get-Content -LiteralPath $sessionFile -Raw
    if ($sessContent -match '(?i)LCM Version\s*:\s*(v?[0-9.]+)') {
        $lcmBaseline = $Matches[1]
        if (-not $lcmBaseline.StartsWith("v", [System.StringComparison]::OrdinalIgnoreCase)) { $lcmBaseline = "v$lcmBaseline" }
    }
}

$compiledTimestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")

$displayPayload = [ordered]@{
    proposals = [ordered]@{ proposals = @() }
    documents = @()
    live      = $true
} | ConvertTo-Json -Depth 4 -Compress

$htmlContent = Get-Content -LiteralPath $htmlTemplateFile -Raw -Encoding UTF8
$htmlContent = $htmlContent.Replace('{"__lcm_unrendered_template__":true}', $displayPayload)
$htmlContent = $htmlContent.Replace('{"proposals":{"proposals":[]},"__lcm_unrendered_template__":true}', $displayPayload)
$displayId = if ($DatesMode) { 'dates' } else { 'hub' }
$htmlContent = $htmlContent.Replace('content="hub"', "content=`"$displayId`"")
$htmlContent = $htmlContent.Replace('href="../../assets/StandardTableDisplay.css"', 'href="/assets/StandardTableDisplay.css"')

# Dynamic Version Token Substitutions per RULE-DSP-016 (Dual Significance: Tool + Template)
$provenance = Get-LcmDisplayProvenance -ScriptPath $PSCommandPath -TemplatePath $htmlTemplateFile
$templateVersion = $provenance.TemplateVersion.TrimStart('v')
$dualVersion = $provenance.Label
$htmlContent = $htmlContent.Replace('v{{HUB_VERSION}}', $dualVersion)
$htmlContent = $htmlContent.Replace('{{HUB_VERSION}}', $dualVersion)
$htmlContent = $htmlContent.Replace('{{SHOW_VERSION}}', "v$scriptVersion")
$htmlContent = $htmlContent.Replace('{{TEMPLATE_VERSION}}', "v$templateVersion")
$htmlContent = $htmlContent.Replace('LCM Control Hub Developer Template - Render Required', "LCM Control Hub ($dualVersion)")
$htmlContent = $htmlContent.Replace('{{HUB_TITLE}}', "LCM Control Hub ($dualVersion)")
$htmlContent = $htmlContent.Replace('{{HUB_VERSION_SUBTITLE}}', "Constructed by Show-LcmControl v$scriptVersion | Template: v$templateVersion | Baseline: $lcmBaseline | Template compiled: $compiledTimestamp | Data: live")
$htmlContent = $htmlContent.Replace('{{LCM_BASELINE}}', $lcmBaseline)
$htmlContent = $htmlContent.Replace('{{COMPILE_DATE}}', $compiledTimestamp)

$unresolvedTemplateTokens = @([regex]::Matches($htmlContent, '\{\{(?:HUB_VERSION|SHOW_VERSION|TEMPLATE_VERSION|HUB_TITLE|HUB_VERSION_SUBTITLE|LCM_BASELINE|COMPILE_DATE)\}\}') | ForEach-Object { $_.Value } | Select-Object -Unique)
if ($unresolvedTemplateTokens.Count -gt 0) {
    throw ("Control Hub rendering failed: unresolved template token(s) remain in the generated artifact: {0}" -f ($unresolvedTemplateTokens -join ', '))
}

$artifactsDir = Join-Path $workspaceRoot "LCM_Inventory\data\artifacts"
if (-not (Test-Path -LiteralPath $artifactsDir)) {
    New-Item -ItemType Directory -Path $artifactsDir -Force | Out-Null
}

$renderedHtmlLeaf = if ($DatesMode) { "CM_CRP_DATES.html" } else { "CM_CONTROL_HUB.html" }
$renderedHtmlPath = Join-Path $artifactsDir $renderedHtmlLeaf
Write-TimingLog "Writing CM_CONTROL_HUB.html to disk..."
Set-Content -LiteralPath $renderedHtmlPath -Value $htmlContent -Encoding UTF8
Write-TimingLog "CM_CONTROL_HUB.html written ($([Math]::Round($htmlContent.Length / 1KB, 1)) KB)."

Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " LCM CONTROL HUB - SAFE ACTIONS COMPILED" -ForegroundColor Green
Write-Host "==========================================================================" -ForegroundColor Cyan
Write-Host " Dashboard : $renderedHtmlPath"
Write-Host " Ledger    : $proposalsFile"

# ------------------------------------------------------------------------------
# 3. Single Window Interactive Desktop Dispatch
# ------------------------------------------------------------------------------
if (-not $NoLaunch) {
    $standardDisplayModule = Join-Path $workspaceRoot 'LCM_Inventory\modules\LcmStandardDisplay.psm1'
    if (-not (Test-Path -LiteralPath $standardDisplayModule -PathType Leaf)) {
        throw "Standard Display launcher module is missing: $standardDisplayModule"
    }
    Import-Module -Name $standardDisplayModule -Force
    $displayId = if ($DatesMode) { 'dates' } else { 'hub' }
    $displayParameters = @{
        ReviewMode = [string]$ReviewMode.IsPresent
        Repo = $Repo
        State = $State
        Id = @($Id) -join ','
        StateEvent = $StateEvent
    }
    Open-LcmStandardDisplay -DisplayId $displayId -Pane:$Pane -Parameters $displayParameters
    Write-TimingLog "All dispatches completed. Total execution time: $($script:stopwatch.ElapsedMilliseconds)ms"
} else {
    Write-TimingLog "Browser launch suppressed via -NoLaunch. Total execution time: $($script:stopwatch.ElapsedMilliseconds)ms"
    Write-Host " Dashboard rendered cleanly (browser launch suppressed via -NoLaunch)." -ForegroundColor DarkGray
    Write-Host "==========================================================================" -ForegroundColor Cyan
}
