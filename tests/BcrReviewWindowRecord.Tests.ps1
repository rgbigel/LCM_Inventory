<#
.SYNOPSIS
    Pester tests for matching the recorded BCR review window by process start time (CRP-346).
.DESCRIPTION
    Module: tests/BcrReviewWindowRecord.Tests.ps1
    Purpose: Test-LcmSameProcessStart (extracted from tools/Invoke-MacriumDailyBcrBaseline.ps1 by AST) matches a start
             time read back through ConvertFrom-Json (DateTime) and as an ISO string, and rejects another instant.
    Path: LCM_Inventory/tests/BcrReviewWindowRecord.Tests.ps1
    Authors: Rolf, Claude
    Version: 11.0.0
    Date: 2026-12-29 18:45:17
    Implementation Choices (BUG-432): Find-LcmReusableReviewWindow adopts no window of unknown baseline when a record exists
    and its window is gone; without any record the single _LCM window is still adopted (windows from before CRP-346).
#>

Describe 'BCR review window record match (CRP-346)' {
  BeforeAll {
    $path = Join-Path $PSScriptRoot '..\tools\Invoke-MacriumDailyBcrBaseline.ps1'
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($path, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Test-LcmSameProcessStart' }, $true)
    if ($null -eq $fn) { throw 'Test-LcmSameProcessStart not found' }
    . ([scriptblock]::Create($fn.Extent.Text))
    $script:start = [datetime]::new(2026, 11, 18, 13, 23, 55, [DateTimeKind]::Local).AddTicks(5519615)
    $script:json = ([ordered]@{ StartTime = $script:start.ToString('o') } | ConvertTo-Json) | ConvertFrom-Json
  }

  It 'matches the start time read back from the JSON record (DateTime)' {
    $script:json.StartTime | Should -BeOfType [datetime]
    Test-LcmSameProcessStart -Recorded $script:json.StartTime -Actual $script:start | Should -BeTrue
  }

  It 'matches the start time given as ISO string' {
    Test-LcmSameProcessStart -Recorded $script:start.ToString('o') -Actual $script:start | Should -BeTrue
  }

  It 'rejects a different start time and an unreadable value' {
    Test-LcmSameProcessStart -Recorded $script:json.StartTime -Actual $script:start.AddSeconds(1) | Should -BeFalse
    Test-LcmSameProcessStart -Recorded 'not a date' -Actual $script:start | Should -BeFalse
  }
}

Describe 'BCR review window reuse (BUG-432)' {
  BeforeAll {
    $path = Join-Path $PSScriptRoot '..\tools\Invoke-MacriumDailyBcrBaseline.ps1'
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($path, [ref]$null, [ref]$null)
    foreach ($name in 'Test-LcmSameProcessStart', 'Find-LcmReusableReviewWindow') {
      $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq $name }, $true)
      if ($null -eq $fn) { throw "$name not found" }
      . ([scriptblock]::Create($fn.Extent.Text))
    }
    function Write-BaselineLog { param($Level, $Message) }
    function Get-LcmReviewWindows { return @([pscustomobject]@{ Id = 4711; Marker = 'foreign _LCM window' }) }
    $script:StaleReviewWindow = $null
  }

  It 'adopts no foreign window when the recorded window is gone' {
    $script:ReviewWindowRecordPath = Join-Path $TestDrive 'review-window.json'
    [ordered]@{ ProcessId = 999999; StartTime = (Get-Date).ToString('o'); Handle = 1; MountedDrive = 'G:' } | ConvertTo-Json | Set-Content -LiteralPath $script:ReviewWindowRecordPath
    Find-LcmReusableReviewWindow -MountedDrive 'G:' | Should -BeNullOrEmpty
  }

  It 'adopts no window whose process is not the recorded Beyond Compare window' {
    $script:ReviewWindowRecordPath = Join-Path $TestDrive 'review-window-own.json'
    [ordered]@{ ProcessId = $PID; StartTime = (Get-Process -Id $PID).StartTime.ToString('o'); Handle = 1; MountedDrive = 'G:' } | ConvertTo-Json | Set-Content -LiteralPath $script:ReviewWindowRecordPath
    Find-LcmReusableReviewWindow -MountedDrive 'G:' | Should -BeNullOrEmpty
  }

  It 'still adopts the single _LCM window when no record exists' {
    $script:ReviewWindowRecordPath = Join-Path $TestDrive 'missing.json'
    (Find-LcmReusableReviewWindow -MountedDrive 'G:').Marker | Should -Be 'foreign _LCM window'
  }
}