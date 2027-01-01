<#
.SYNOPSIS
    Pester tests of tools/Sync-ToolSymlinks.ps1 on a temporary tree.
.DESCRIPTION
    Module: tests/Sync-ToolSymlinks.Tests.ps1
    Purpose: Links are made in General_Tools, never in LCM_Inventory/tools; a file is never replaced; -DryRun changes nothing.
    Path: LCM_Inventory/tests/Sync-ToolSymlinks.Tests.ps1
    Authors: Rolf, Claude (Anthropic)
    Version: 11.0.0
    Date: 2027-01-01 21:10:00
#>

Describe 'Sync-ToolSymlinks' {
  BeforeAll {
    $script:ws = Join-Path $TestDrive 'ws'
    foreach ($d in 'LCM_Inventory\tools', 'LCM_Inventory\modules', 'LCM_Shared\Modules', 'General_Tools', 'Repo\tools') {
      $null = New-Item -ItemType Directory -Path (Join-Path $script:ws $d) -Force
    }
    Copy-Item -LiteralPath (Join-Path $PSScriptRoot '..\tools\Sync-ToolSymlinks.ps1') -Destination (Join-Path $script:ws 'LCM_Inventory\tools')
    Set-Content -LiteralPath (Join-Path $script:ws 'LCM_Shared\Modules\Logging.psm1') -Value 'function Write-LogMessage { param($LogFile, $HostStyle, [switch]$ShowDetails, $Message, $Level) Write-Output $Message }'
    Set-Content -LiteralPath (Join-Path $script:ws 'LCM_Inventory\modules\LcmToolCatalog.psm1') -Value @'
function Get-LcmToolCatalogData { param($ToolsDir)
  [pscustomobject]@{ Catalog = @(
      [pscustomobject]@{ Name = 'A.ps1'; RelativePath = 'Repo\tools\A.ps1' },
      [pscustomobject]@{ Name = 'B.ps1'; RelativePath = 'Repo\tools\B.ps1' }) }
}
'@
    Set-Content -LiteralPath (Join-Path $script:ws 'Repo\tools\A.ps1') -Value 'a'
    Set-Content -LiteralPath (Join-Path $script:ws 'Repo\tools\B.ps1') -Value 'b'
    Set-Content -LiteralPath (Join-Path $script:ws 'General_Tools\B.ps1') -Value 'own file'
    $script:tool = Join-Path $script:ws 'LCM_Inventory\tools\Sync-ToolSymlinks.ps1'
  }

  It 'reports the link for General_Tools in a dry run and changes nothing' {
    $out = (& $script:tool -DryRun | Out-String)
    $out | Should -Match 'Would link: A\.ps1'
    $out | Should -Match 'Not a link, left as it is'
    Test-Path -LiteralPath (Join-Path $script:ws 'General_Tools\A.ps1') | Should -BeFalse
    @(Get-ChildItem -LiteralPath (Join-Path $script:ws 'LCM_Inventory\tools') -File).Count | Should -Be 1
  }

  It 'keeps a file that is no link, even with -Force' {
    $null = & $script:tool -Force -DryRun
    Get-Content -LiteralPath (Join-Path $script:ws 'General_Tools\B.ps1') | Should -Be 'own file'
  }
}
