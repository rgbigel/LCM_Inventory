<#
Module: LcmPackageVersion.Tests
Purpose: Verify the LCM method version gate (major.minor for every component of an LCM core repository, CRP-405).
Path: tests/LcmPackageVersion.Tests.ps1
Authors: Rolf, Copilot, Claude
Version: 11.0.0
Date: 2026-12-29 18:45:17
#>
BeforeAll {
  Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmPackageVersion.psm1') -Force
  function Write-Fixture {
    param([string]$Path, [string]$Text)
    $null = New-Item -ItemType Directory -Force -Path (Split-Path $Path -Parent)
    [IO.File]::WriteAllText($Path, $Text)
  }
}

Describe 'LCM method version gate (CRP-405)' {
  BeforeEach {
    $root = Join-Path $TestDrive ([guid]::NewGuid().ToString('N'))
    Write-Fixture (Join-Path $root 'LCM_AI\.agents\version.json') '{ "version": "10.8" }'
    $repo = Join-Path $root 'LCM_Inventory'
    $null = New-Item -ItemType Directory -Force -Path $repo
    git -C $repo init --quiet
    Write-Fixture (Join-Path $repo 'docs\Architecture.md') "# Architecture`nVersion: 10.8.5`n"
    Write-Fixture (Join-Path $repo 'tools\Tool.ps1') "<#`nVersion: 10.8.0`n#>`n"
    git -C $repo add -A
    if ($LASTEXITCODE -ne 0) { throw 'Unable to stage fixture' }
  }

  It 'accepts components with different patch digits within the method version' {
    $result = Assert-LcmPackageVersion $repo
    $result.MethodVersion | Should -Be '10.8'
    $result.Version | Should -Be '10.8.5'
    $result.ComponentCount | Should -Be 2
  }

  It 'blocks a component outside the method version and names it' {
    Write-Fixture (Join-Path $repo 'tools\Old.ps1') "# Version: 10.2.4`n"
    git -C $repo add -A
    { Assert-LcmPackageVersion $repo } | Should -Throw '*method version 10.8*tools/Old.ps1:1 (10.2.4)*'
  }

  It 'reads the method version from a three-digit authority as major.minor' {
    Write-Fixture (Join-Path $root 'LCM_AI\.agents\version.json') '{ "version": "10.8.5" }'
    Get-LcmMethodVersion -WorkspaceRoot $root | Should -Be '10.8'
  }

  It 'validates staged bytes, the working tree only on request' {
    Write-Fixture (Join-Path $repo 'tools\Tool.ps1') "<#`nVersion: 10.9.0`n#>`n"
    { Assert-LcmPackageVersion $repo -WorkingTree } | Should -Throw '*Tool.ps1*'
    (Assert-LcmPackageVersion $repo).ComponentCount | Should -Be 2
  }

  It 'ignores exempt paths, lines after 30 and top-level JSON format versions' {
    Write-Fixture (Join-Path $repo 'scratch\x.md') "Version: 1.0.0`n"
    Write-Fixture (Join-Path $repo 'docs\Proposals\1_CRP-X\Specification.md') "Version: 9.0.0`n"
    Write-Fixture (Join-Path $repo 'templates\t.md') "Version: 1.0.0`n"
    Write-Fixture (Join-Path $repo '.vscode\tasks.json') "{`n  ""meta"": {`n    ""version"": ""10.8.1""`n  },`n  ""version"": ""2.0.0""`n}`n"
    Write-Fixture (Join-Path $repo 'docs\Long.md') ((1..31 | ForEach-Object { 'line' }) -join "`n") + "`nVersion: 1.0.0`n"
    git -C $repo add -A
    $result = Assert-LcmPackageVersion $repo
    $result.ComponentCount | Should -Be 3
  }

  It 'checks the meta version of a JSON component' {
    Write-Fixture (Join-Path $repo 'config\c.json') "{`n  ""meta"": {`n    ""version"": ""8.1.2""`n  }`n}`n"
    git -C $repo add -A
    { Assert-LcmPackageVersion $repo } | Should -Throw '*config/c.json:3 (8.1.2)*'
  }

  It 'accepts JSDoc and hash comment header lines and a SemVer suffix' {
    Write-Fixture (Join-Path $repo 'assets\a.js') "/**
 * Version: 10.8.3
 */
"
    Write-Fixture (Join-Path $repo 'tools\b.ps1') "#  Version:     10.8.1
"
    git -C $repo add -A
    Write-Fixture (Join-Path $repo 'tools\c.ps1') "    Version: 10.8.0-DEPRECATED
"
    git -C $repo add -A
    (Assert-LcmPackageVersion $repo).ComponentCount | Should -Be 5
  }

  It 'fails malformed component metadata explicitly' {
    Write-Fixture (Join-Path $repo 'tools\Tool.ps1') "Version: broken`n"
    git -C $repo add -A
    { Assert-LcmPackageVersion $repo } | Should -Throw '*Invalid component version*'
  }

  It 'resolves a relative repository path as Submit-ReviewResult passes it' {
    Push-Location $root
    try { (Assert-LcmPackageVersion 'LCM_Inventory').MethodVersion | Should -Be '10.8' } finally { Pop-Location }
  }

  It 'knows the LCM core repositories' {
    Test-LcmCoreRepository -RepositoryName 'General_Tools' | Should -BeTrue
    Test-LcmCoreRepository -RepositoryName 'BootEntryManager' | Should -BeFalse
  }
}
