<#
.SYNOPSIS
  Operator confirmation before a review is accepted or a publication leaves the computer (CRP-535).
.DESCRIPTION
  Module: modules/LcmOperatorConfirm.psm1
  Purpose: Asks the DO daemon (POST /review/confirm). The daemon allows a caller with no AI agent on its process
           chain; with one it asks the operator by dialog and Windows elevation prompt.
  Path: LCM_Inventory/modules/LcmOperatorConfirm.psm1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2027-01-01 14:00:00
.NOTES
  Caveats: only the live tree (machine variable Git_Root) is guarded, so that tests on copies run unattended. With
  no daemon an AI or non-interactive caller is refused; the operator's own shell goes on with a warning. The gate
  covers the governed scripts only: a program that writes the ledger or runs git itself is not stopped by it.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Test-LcmLiveRoot {
  [CmdletBinding()]
  param([Parameter(Mandatory)][string]$Root)
  $live = [Environment]::GetEnvironmentVariable('Git_Root', 'Machine')
  if ([string]::IsNullOrWhiteSpace($live)) { return $true }
  [IO.Path]::GetFullPath($Root).TrimEnd('\') -ieq [IO.Path]::GetFullPath($live).TrimEnd('\')
}

function Assert-LcmOperatorConfirmed {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory)][string]$Text,
    [Parameter(Mandatory)][string]$Root,
    [int]$Port = 9876
  )
  if (-not (Test-LcmLiveRoot -Root $Root)) { return }
  try {
    $key = [IO.File]::ReadAllText((Join-Path $env:LOCALAPPDATA 'LCM\do.key')).Trim()
    $answer = Invoke-RestMethod -Uri "http://127.0.0.1:$Port/review/confirm" -Method Post -TimeoutSec 240 -Headers @{ 'X-LCM-Key' = $key } -ContentType 'application/json' -Body (@{ text = $Text } | ConvertTo-Json -Compress) -SkipHttpErrorCheck
  } catch {
    if ($env:CLAUDECODE -or -not [Environment]::UserInteractive) {
      throw "Not confirmed (no change made): the DO daemon cannot ask the operator ($($_.Exception.Message))."
    }
    Write-Warning "The DO daemon cannot be asked; continuing in the operator's own shell."
    return
  }
  if ([string]$answer.status -ne 'OK') { throw "Not confirmed (no change made): $($answer.error)" }
}

function Request-LcmTicket {
  # CRP-540: ask for the 12 h session ticket; asked from an AI chat it is bound to that chat's agent process.
  [CmdletBinding()]
  param([ValidateSet('start', 'end', 'status')][string]$Action = 'start', [int]$Port = 9876)
  $key = [IO.File]::ReadAllText((Join-Path $env:LOCALAPPDATA 'LCM\do.key')).Trim()
  Invoke-RestMethod -Uri "http://127.0.0.1:$Port/review/ticket" -Method Post -TimeoutSec 240 -Headers @{ 'X-LCM-Key' = $key } -ContentType 'application/json' -Body (@{ action = $Action } | ConvertTo-Json -Compress) -SkipHttpErrorCheck
}

Export-ModuleMember -Function Assert-LcmOperatorConfirmed, Test-LcmLiveRoot, Request-LcmTicket
