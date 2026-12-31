# Module: tests/NewItemAndForeignBundle.Tests.ps1
# Purpose: CRP-522: AI-authored items need a reason; bundle folders of other repositories keep their casing.
Describe 'CRP-522' {
  BeforeAll {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\ProposalManager.psm1') -Force
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmReviewCompletionAtoms.psm1') -Force
  }
  It 'needs a reason from an AI author only' {
    InModuleScope ProposalManager {
      Test-LcmNewItemAllowed -Author 'rgbig' -Reason '' | Should -BeTrue
      Test-LcmNewItemAllowed -Author 'rgbig, Claude' -Reason '' | Should -BeFalse
      Test-LcmNewItemAllowed -Author 'rgbig, Claude' -Reason 'operator asked' | Should -BeTrue
    }
  }
  It 'lists the commits of a completion' {
    Format-LcmCommitList -Commits ([ordered]@{ A = '1f'; B = '' }) | Should -Be 'A 1f, B'
  }
  It 'returns the folder of another repository as it is named on disk' {
    $root = Join-Path $TestDrive 'root'
    $null = New-Item -ItemType Directory -Path (Join-Path $root 'Repo\.git'), (Join-Path $root 'Repo\Docs\Proposals\007_CRP-x') -Force
    $member = [pscustomobject]@{ origin_repo = 'Repo'; bundle_dir = 'docs/Proposals/007_CRP-x' }
    $own = [pscustomobject]@{ origin_repo = 'LCM_Inventory'; bundle_dir = 'docs/Proposals/008_CRP-y' }
    $found = Get-LcmForeignBundlePaths -Members @($member, $own) -WorkspaceRoot $root
    @($found.Keys).Count | Should -Be 1
    @($found.Values)[0] | Should -Be 'Docs/Proposals/007_CRP-x'
  }
}
