<#
.SYNOPSIS
  Pester v5 tests for checkpoint commits (CRP-406 revision 1, RULE-REV-001 item 7).
.DESCRIPTION
  Module: tests/CheckpointCommit.Tests.ps1
  Purpose: Verifies that a checkpoint commit (LCM_COMMIT_KIND=checkpoint) passes the review commit gate without
           authorization or version gate, that a normal commit is still refused, that GoodNight checkpoints every
           Git repository below the git root (also names with spaces), that no checkpoint tool uses --no-verify,
           and that Invoke-ProposalAction -Preview never mutates for an action other than bcr.
  Path: LCM_Inventory/tests/CheckpointCommit.Tests.ps1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
#>

Set-StrictMode -Version Latest

Describe 'Checkpoint commits (CRP-406 revision 1)' {
  BeforeAll {
    $script:toolsRoot = Join-Path (Split-Path $PSScriptRoot -Parent) 'tools'
    $script:gate = Join-Path $script:toolsRoot 'Test-ReviewCommitGate.ps1'
    $script:pwsh = (Get-Process -Id $PID).Path

    function New-StagedRepository {
      param([string]$Name)
      $path = Join-Path $TestDrive $Name
      $null = New-Item -ItemType Directory -Path $path -Force
      git -C $path init --quiet 2>&1 | Out-Null
      git -C $path config user.email 'test@example.invalid'
      git -C $path config user.name 'test'
      Set-Content -LiteralPath (Join-Path $path 'file.txt') -Value 'x' -Encoding utf8NoBOM
      git -C $path add file.txt 2>&1 | Out-Null
      return $path
    }

    function Invoke-Gate {
      param([string]$RepositoryPath, [string]$CommitKind)
      $previous = $env:LCM_COMMIT_KIND
      try {
        if ($CommitKind) { $env:LCM_COMMIT_KIND = $CommitKind } else { Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue }
        $output = & $script:pwsh -NoProfile -File $script:gate -RepositoryPath $RepositoryPath 2>&1
        return [pscustomobject]@{ ExitCode = $LASTEXITCODE; Output = ($output -join "`n") }
      } finally {
        if ($null -eq $previous) { Remove-Item Env:LCM_COMMIT_KIND -ErrorAction SilentlyContinue } else { $env:LCM_COMMIT_KIND = $previous }
      }
    }
  }

  It 'passes a checkpoint commit without review authorization' {
    $repo = New-StagedRepository -Name 'CheckpointRepo'
    $result = Invoke-Gate -RepositoryPath $repo -CommitKind 'checkpoint'
    $result.ExitCode | Should -Be 0
    $result.Output | Should -Match 'checkpoint commit'
  }

  It 'skips the version gate for a checkpoint commit of an LCM core repository name' {
    $repo = New-StagedRepository -Name 'LCM_AI'
    $result = Invoke-Gate -RepositoryPath $repo -CommitKind 'checkpoint'
    $result.ExitCode | Should -Be 0
  }

  It 'still refuses a normal commit without review authorization' {
    $repo = New-StagedRepository -Name 'ReviewRepo'
    $result = Invoke-Gate -RepositoryPath $repo -CommitKind ''
    $result.ExitCode | Should -Not -Be 0
    $result.Output | Should -Match 'REVIEW GATE BLOCKED'
  }

  It 'GoodNight checkpoints every Git repository below the git root, names with spaces included' {
    $root = Join-Path $TestDrive 'root'
    foreach ($name in @('LCM_AI', 'MSG file conversion', 'Plain')) {
      $null = New-Item -ItemType Directory -Path (Join-Path $root "$name\.git") -Force
    }
    $null = New-Item -ItemType Directory -Path (Join-Path $root 'NoRepo') -Force
    $null = New-Item -ItemType Directory -Path (Join-Path $root '.hidden\.git') -Force
    $source = Join-Path $script:toolsRoot 'Invoke-LCM_GoodNight.ps1'
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($source, [ref]$null, [ref]$null)
    $assignment = $ast.Find({
        param($node)
        $node -is [System.Management.Automation.Language.AssignmentStatementAst] -and
        $node.Left.Extent.Text -eq '$governedRepos'
      }, $true)
    $assignment | Should -Not -BeNullOrEmpty
    $gitRoot = $root
    $repos = @(& ([scriptblock]::Create($assignment.Right.Extent.Text)))
    $gitRoot | Should -Be $root
    $repos | Should -Be @('Git_Repositories', 'LCM_AI', 'MSG file conversion', 'Plain')
  }

  It 'no checkpoint tool uses git commit --no-verify' {
    foreach ($tool in @('Invoke-LCM_GoodNight.ps1', 'Invoke-LCM_Push.ps1')) {
      $ast = [System.Management.Automation.Language.Parser]::ParseFile((Join-Path $script:toolsRoot $tool), [ref]$null, [ref]$null)
      $lines = @($ast.FindAll({
          param($node)
          $node -is [System.Management.Automation.Language.CommandAst] -and
          $node.GetCommandName() -eq 'git' -and
          @($node.CommandElements.Extent.Text) -contains 'commit' -and
          @($node.CommandElements.Extent.Text) -contains '--no-verify'
        }, $true))
      $lines.Count | Should -Be 0 -Because "$tool must declare LCM_COMMIT_KIND=checkpoint instead"
    }
  }

  It 'Invoke-ProposalAction -Preview refuses a non-bcr action without changing anything' {
    $log = Join-Path (Split-Path $PSScriptRoot -Parent) 'logs\cm_activity.log'
    $before = if (Test-Path -LiteralPath $log) { (Get-Item -LiteralPath $log).Length } else { 0 }
    $output = & $script:pwsh -NoProfile -File (Join-Path $script:toolsRoot 'Invoke-ProposalAction.ps1') -Action reinstate -TargetExpression 999999 -Preview 2>&1
    $LASTEXITCODE | Should -Not -Be 0
    ($output -join "`n") | Should -Match 'Preview applies only to the bcr action'
    $after = if (Test-Path -LiteralPath $log) { (Get-Item -LiteralPath $log).Length } else { 0 }
    $after | Should -Be $before
  }
}
