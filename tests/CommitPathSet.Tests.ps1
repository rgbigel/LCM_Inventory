<#
.SYNOPSIS
    Pester tests for the disk-state commit path set (CRP-406).
.DESCRIPTION
    Module: tests/CommitPathSet.Tests.ps1
    Purpose: A review completion commits the disk state; the Git index is never a state of its own. Covers the deadlock of
             2026-12-13 (a failed attempt left every path staged, the rerun found "no committable changes").
    Path: LCM_Inventory/tests/CommitPathSet.Tests.ps1
    Authors: Rolf, Claude
    Version: 10.8.0
    Date: 2026-12-13 00:00:00
#>

BeforeAll {
  Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmReviewCompletionAtoms.psm1') -Force
  function New-TestRepository {
    $repo = Join-Path $TestDrive ([guid]::NewGuid().ToString('N'))
    $null = New-Item -ItemType Directory -Force -Path (Join-Path $repo 'tools')
    git -C $repo init -q 2>$null
    git -C $repo config user.email 'test@local'
    git -C $repo config user.name 'test'
    Set-Content -LiteralPath (Join-Path $repo 'tools\A.ps1') -Value 'a1'
    Set-Content -LiteralPath (Join-Path $repo 'tools\Gone.ps1') -Value 'g1'
    git -C $repo add -A 2>$null
    git -C $repo commit -q -m 'init' 2>$null
    return $repo
  }
}

Describe 'Disk-state commit path set (CRP-406)' {
  It 'takes changed, new and deleted paths from disk with an empty index' {
    $repo = New-TestRepository
    Set-Content -LiteralPath (Join-Path $repo 'tools\A.ps1') -Value 'a2'
    Set-Content -LiteralPath (Join-Path $repo 'tools\New.ps1') -Value 'n'
    Remove-Item -LiteralPath (Join-Path $repo 'tools\Gone.ps1')
    $set = Get-LcmCommitPathSet -RepositoryPath $repo
    @($set.Committable) | Should -Be @('tools/A.ps1', 'tools/Gone.ps1', 'tools/New.ps1')
    $set.StagedCount | Should -Be 0
  }

  It 'yields the same set when a failed attempt left everything staged' {
    $repo = New-TestRepository
    Set-Content -LiteralPath (Join-Path $repo 'tools\A.ps1') -Value 'a2'
    Set-Content -LiteralPath (Join-Path $repo 'tools\New.ps1') -Value 'n'
    Remove-Item -LiteralPath (Join-Path $repo 'tools\Gone.ps1')
    git -C $repo add -A 2>$null
    @(git -C $repo diff --name-only).Count | Should -Be 0
    $set = Get-LcmCommitPathSet -RepositoryPath $repo
    @($set.Committable) | Should -Be @('tools/A.ps1', 'tools/Gone.ps1', 'tools/New.ps1')
    $set.StagedCount | Should -Be 3
  }

  It 'combines a partly staged index with the rest of the disk' {
    $repo = New-TestRepository
    Set-Content -LiteralPath (Join-Path $repo 'tools\A.ps1') -Value 'a2'
    git -C $repo add -- tools/A.ps1 2>$null
    Set-Content -LiteralPath (Join-Path $repo 'tools\New.ps1') -Value 'n'
    @((Get-LcmCommitPathSet -RepositoryPath $repo).Committable) | Should -Be @('tools/A.ps1', 'tools/New.ps1')
  }

  It 'marks an excluded non-administrative index leftover as stale and keeps it out of the commit' {
    $repo = New-TestRepository
    $null = New-Item -ItemType Directory -Force -Path (Join-Path $repo '.venv')
    Set-Content -LiteralPath (Join-Path $repo '.venv\pyvenv.cfg') -Value 'x'
    git -C $repo add -f -- .venv/pyvenv.cfg 2>$null
    $set = Get-LcmCommitPathSet -RepositoryPath $repo
    @($set.Stale) | Should -Contain '.venv/pyvenv.cfg'
    @($set.Committable) | Should -Not -Contain '.venv/pyvenv.cfg'
  }

  It 'is what Submit-ReviewResult uses, and -StagedOnly is retired' {
    $src = Get-Content -LiteralPath (Join-Path $PSScriptRoot '..\tools\Submit-ReviewResult.ps1') -Raw
    $src | Should -Match 'Get-LcmCommitPathSet -RepositoryPath \$targetRepoPath'
    $src | Should -Not -Match '\[switch\]\$StagedOnly'
    (Get-Content -LiteralPath (Join-Path $PSScriptRoot '..\tools\Complete-Review.ps1') -Raw) | Should -Not -Match '\[switch\]\$StagedOnly'
  }
}
