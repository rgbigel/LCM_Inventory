<#
.SYNOPSIS
  One name per action: removed words are refused with the name to use (CRP-531, RULE-LCM-038).
.NOTES
  Module: ActionNames.Tests
  Purpose: The refusals of Invoke-ProposalAction.ps1; each call stops before anything is read or changed.
  Path: LCM_Inventory/tests/ActionNames.Tests.ps1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2027-01-01 10:10:00
#>
Describe 'One name per action' {
  BeforeAll { $script:tool = Join-Path $PSScriptRoot '..\tools\Invoke-ProposalAction.ps1' }
  It 'refuses <Word> and names <Use>' -ForEach @(
    @{ Word = 'continue'; Use = 'resume' }, @{ Word = 'accept'; Use = 'complete' }, @{ Word = 'completed'; Use = 'complete' },
    @{ Word = 'commit'; Use = 'complete' }, @{ Word = 'push'; Use = 'publish' }, @{ Word = 'Advance'; Use = 'proceed' }) {
    { & $script:tool $Word 'CRP-1' } | Should -Throw "*use *$Use*"
  }
  It 'refuses -Force' {
    { & $script:tool complete 'CRP-1' -Force } | Should -Throw '*-Immediately*'
  }
}