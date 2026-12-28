Set-StrictMode -Version Latest

Describe 'Test-LcmSandboxDrive (CRP-253)' {
  BeforeAll {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmMacriumAtoms.psm1') -Force
  }

  It 'is false without a sandbox state file' {
    Test-LcmSandboxDrive -DriveLetter 'F' -RootPath $TestDrive | Should -BeFalse
  }

  It 'is true with a sandbox state file' {
    Set-Content -LiteralPath (Join-Path $TestDrive 'sandbox-state.json') -Value '{}'
    Test-LcmSandboxDrive -DriveLetter 'F:' -RootPath $TestDrive | Should -BeTrue
  }

  It 'guards the discovery and the dismount tool' {
    (Get-Content -Raw (Join-Path $PSScriptRoot '..\modules\LcmMacriumAtoms.psm1')) | Should -Match 'CRP-253: a sandbox drive is no review baseline'
    (Get-Content -Raw (Join-Path $PSScriptRoot '..\tools\Dismount-MacriumCurrentBaseline.ps1')) | Should -Match 'Test-LcmSandboxDrive'
  }
}
