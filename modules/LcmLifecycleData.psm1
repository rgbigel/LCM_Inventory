# =====================================================================
# LcmLifecycleData.psm1 - LCM lifecycle vocabulary accessor (model)
# =====================================================================
# Module: LcmLifecycleData
# Purpose: Reads the lifecycle vocabulary (states, actions, transitions, legacy aliases) from the generated tables of
#          proposals.db through tools/lcm_lifecycle_tables.py; one cached accessor for ProposalManager and every other
#          caller, so no state list, transition table or alias map is held as a literal in code.
# Path: LCM_Inventory/modules/LcmLifecycleData.psm1
# Authors: Rolf, Claude
# Version: 10.8.1
# Date: 2026-12-14 00:00:00
# Implementation Choices (CRP-398 T1): the rule table in LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md is the
#          authority; the tables are its generated working copy (rebuilt by the tool when the rule file hash differs,
#          local disk first). The export is cached per write time of proposals.db and of the rule file. Callers that
#          validate input use Test-LcmLifecycleState / Get-LcmLifecycleAliasValues (runtime check instead of a
#          ValidateSet copy) and Register-LcmLifecycleArgumentCompleter for shell completion.
# Caveats: the vocabulary always comes from the live proposals.db, also while LCM_PROPOSAL_STORE_PATH redirects the
#          ledger to a fixture (the vocabulary is rule data, not ledger data).
# =====================================================================

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:LcmLifecycleCache = $null
$script:LcmCompleterKinds = @{}

function Get-LcmLifecycleToolPaths {
    [CmdletBinding()]
    param()
    $inventoryRoot = Split-Path -Path $PSScriptRoot -Parent
    if (-not (Get-Command -Name 'Get-LcmRuntimePath' -ErrorAction SilentlyContinue)) {
        Import-Module -Name (Join-Path $PSScriptRoot 'LcmRuntimeAtoms.psm1')
    }
    return [pscustomobject]@{
        Python = Get-LcmRuntimePath -Key 'python'
        Tool   = Join-Path $inventoryRoot 'tools\lcm_lifecycle_tables.py'
        Db     = Join-Path $inventoryRoot 'data\proposals\proposals.db'
        Rule   = Join-Path (Split-Path -Path $inventoryRoot -Parent) 'LCM_AI\.agents\rules\ProposalReviewFlowPolicy.md'
    }
}

function Get-LcmLifecycleStamp {
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)] [psobject]$Paths)
    $dbTicks = (Get-Item -LiteralPath $Paths.Db).LastWriteTimeUtc.Ticks
    $ruleTicks = (Get-Item -LiteralPath $Paths.Rule).LastWriteTimeUtc.Ticks
    return ('{0}/{1}' -f $dbTicks, $ruleTicks)
}

function Get-LcmLifecycleVocabulary {
    # CRP-398 T1: the one accessor; returns the export of the lifecycle tables (rebuilt from the rule when it changed).
    [CmdletBinding()]
    param()
    $paths = Get-LcmLifecycleToolPaths
    $cache = Get-Variable -Name 'LcmLifecycleCache' -Scope Script -ValueOnly -ErrorAction SilentlyContinue
    if ($null -ne $cache -and $cache.Stamp -eq (Get-LcmLifecycleStamp -Paths $paths)) {
        return $cache.Value
    }
    $text = @(& $paths.Python -I $paths.Tool --action export 2>&1)
    if (0 -ne $LASTEXITCODE) {
        throw ('Lifecycle vocabulary export failed (exit {0}): {1}' -f $LASTEXITCODE, ($text -join ' | '))
    }
    $value = ($text | Where-Object { $_ -is [string] }) -join "`n" | ConvertFrom-Json -AsHashtable
    # the stamp is taken after the export: a rebuild during the export changes the database write time
    $script:LcmLifecycleCache = @{ Stamp = (Get-LcmLifecycleStamp -Paths $paths); Value = $value }
    return $value
}

function Get-LcmLifecycleStates {
    # States in lifecycle order (main path of the rule first); -From / -Through cut a range of that order.
    [CmdletBinding()]
    param(
        [string]$From = '',
        [string]$Through = ''
    )
    $names = @((Get-LcmLifecycleVocabulary).states | ForEach-Object { [string]$_.state })
    $start = 0
    $end = $names.Count - 1
    if ($From) {
        $start = [Array]::IndexOf($names, $From)
        if ($start -lt 0) { throw "Unknown lifecycle state '$From'." }
    }
    if ($Through) {
        $end = [Array]::IndexOf($names, $Through)
        if ($end -lt 0) { throw "Unknown lifecycle state '$Through'." }
    }
    if ($end -lt $start) { return @() }
    return @($names[$start..$end])
}

function Test-LcmLifecycleState {
    [CmdletBinding()]
    param([AllowEmptyString()] [string]$State)
    return ($State -cin @(Get-LcmLifecycleStates))
}

function Assert-LcmLifecycleState {
    # Runtime replacement of the former ValidateSet copies (used in ValidateScript attributes).
    [CmdletBinding()]
    param([AllowEmptyString()] [string]$State)
    if (-not (Test-LcmLifecycleState -State $State)) {
        throw ("'{0}' is not a lifecycle state; valid: {1}." -f $State, (@(Get-LcmLifecycleStates) -join ', '))
    }
    return $true
}

function Get-LcmLifecycleActions {
    # Actions of a state: the rule table's actions, then the lifecycle model's own actions (alias kind model_action).
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)] [string]$State)
    $null = Assert-LcmLifecycleState -State $State
    $vocabulary = Get-LcmLifecycleVocabulary
    $own = if ($vocabulary.aliases.model_action.ContainsKey($State)) { @($vocabulary.aliases.model_action[$State]) } else { @() }
    return @(@($vocabulary.actions[$State]) + $own)
}

function Resolve-LcmLifecycleAction {
    # Canonical action of a typed action on a state (an action alias such as reopen -> continue counts where the
    # alias itself is not an action of the state); $null when the state offers neither.
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)] [string]$State,
        [Parameter(Mandatory = $true)] [string]$Action
    )
    $valid = @(Get-LcmLifecycleActions -State $State)
    if ($Action -cin $valid) { return $Action }
    $aliases = (Get-LcmLifecycleVocabulary).aliases.action
    if ($aliases.ContainsKey($Action) -and ([string]$aliases[$Action] -cin $valid)) { return [string]$aliases[$Action] }
    return $null
}

function Test-LcmLifecycleTransition {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)] [string]$FromState,
        [Parameter(Mandatory = $true)] [string]$ToState
    )
    $transitions = (Get-LcmLifecycleVocabulary).transitions
    if (-not $transitions.ContainsKey($FromState)) { return $false }
    return ($ToState -cin @($transitions[$FromState]))
}

function Get-LcmLifecycleAliasValues {
    # Accepted values of a legacy vocabulary (legacy_state, progress_state, action).
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('legacy_state', 'progress_state', 'action')]
        [string]$Kind
    )
    return @((Get-LcmLifecycleVocabulary).aliases[$Kind].Keys)
}

function Resolve-LcmLifecycleAlias {
    # Lifecycle state of a legacy state or progress value; throws when the value has no equivalent.
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)]
        [ValidateSet('legacy_state', 'progress_state')]
        [string]$Kind,
        [Parameter(Mandatory = $true)] [string]$Value
    )
    $map = (Get-LcmLifecycleVocabulary).aliases[$Kind]
    if (-not $map.ContainsKey($Value)) {
        $label = if ($Kind -eq 'legacy_state') { 'state' } else { 'progress' }
        throw ("Legacy {0} value '{1}' has no lifecycle transition equivalent; valid: {2}." -f $label, $Value, (@($map.Keys) -join ', '))
    }
    return [string]$map[$Value]
}

function Get-LcmLifecycleLegacyValues {
    # Derived compatibility columns of a state (legacy progress_state and disposition).
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)] [string]$State)
    $row = @((Get-LcmLifecycleVocabulary).states | Where-Object { [string]$_.state -ceq $State })
    if ($row.Count -ne 1) { throw "Unknown lifecycle state '$State'." }
    return [pscustomobject]@{
        ProgressState = $row[0].legacy_progress_state
        Disposition   = $row[0].legacy_disposition
    }
}

function Register-LcmLifecycleArgumentCompleter {
    # Shell completion for parameters that take a lifecycle state or a legacy value (replaces the ValidateSet lists).
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)] [string[]]$CommandName,
        [Parameter(Mandatory = $true)] [string]$ParameterName,
        [ValidateSet('state', 'legacy_state', 'progress_state')]
        [string]$Kind = 'state'
    )
    # the script block stays bound to this module (no GetNewClosure, which would lose the module scope); the kind is
    # looked up per command and parameter
    foreach ($name in $CommandName) { $script:LcmCompleterKinds[('{0}|{1}' -f $name, $ParameterName)] = $Kind }
    $completer = {
        param($commandName, $parameterName, $wordToComplete)
        $completerKind = $script:LcmCompleterKinds[('{0}|{1}' -f $commandName, $parameterName)]
        $values = if ($completerKind -eq 'state') { @(Get-LcmLifecycleStates) } else { @(Get-LcmLifecycleAliasValues -Kind $completerKind) }
        foreach ($value in $values) {
            $text = [string]$value
            if ($text -like "$wordToComplete*") {
                $quoted = if ($text -match '\s') { "'" + $text + "'" } else { $text }
                [System.Management.Automation.CompletionResult]::new($quoted, $text, 'ParameterValue', $text)
            }
        }
    }
    Register-ArgumentCompleter -CommandName $CommandName -ParameterName $ParameterName -ScriptBlock $completer
}

Export-ModuleMember -Function Get-LcmLifecycleVocabulary, Get-LcmLifecycleStates, Test-LcmLifecycleState, Assert-LcmLifecycleState,
    Get-LcmLifecycleActions, Resolve-LcmLifecycleAction, Test-LcmLifecycleTransition, Get-LcmLifecycleAliasValues,
    Resolve-LcmLifecycleAlias, Get-LcmLifecycleLegacyValues, Register-LcmLifecycleArgumentCompleter
