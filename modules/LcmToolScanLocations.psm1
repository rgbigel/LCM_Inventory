<#
.SYNOPSIS
  Shared catalog discovery locations for generation and display invalidation.
.NOTES
  Module: LcmToolScanLocations
  Purpose: Share canonical discovery locations between generation and invalidation.
  Path: modules/LcmToolScanLocations.psm1
  Authors: Rolf, Copilot
  Version: 11.0.0
  Date: 2026-12-31 11:52:20
  Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-LcmToolScanLocations {
  [CmdletBinding()]
  param()
  $explicit = @(
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools'; Filter='*.ps1' }
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools'; Filter='*.py' }
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools\automation'; Filter='*.ahk' }  # CRP-345: AHK atoms
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='*.ps1' }
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='*.py' }  # CRP-505
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='CmdAdm.cmd' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='DoShell.cmd' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='WakeUpLog.cmd' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='Get_Indexing_Status.vbs' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='elsewhere.cmd' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='getPathAndOwner.cmd' }  # CRP-508
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools\AHK'; Filter='CapsOff.ahk' }  # CRP-442: the resident CapsOff atom only
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\tools'; Filter='@*' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\tools'; Filter='*.ps1' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\tools'; Filter='*.cmd' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\tools'; Filter='*.reg' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\tools'; Filter='*.txt' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools'; Filter='*.py' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools\subsystem'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06_Inventory'; Path='HaSSD06_Inventory\tools'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06_Inventory'; Path='HaSSD06_Inventory\tools'; Filter='*.py' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06'; Filter='*.py' }
    @{ Group='LCM_Supervision'; Domain='LCM_Supervision'; Path='LCM_Supervision\tools'; Filter='*.ps1' }
    @{ Group='LCM_Supervision'; Domain='LCM_Supervision_Inventory'; Path='LCM_Supervision_Inventory\tools'; Filter='*.py' }  # CRP-416
  )
  # CRP-392: the user programs of the other governed repositories, one file each; their helpers are internal
  $apps = foreach ($app in 'AuthorizeMasterUser\Source\AuthorizeMasterUser.ps1', 'BackgroundModifier\Source\BackgroundModifier.ps1',
    'BootEntryManager\Source\BootEntryManager.ps1', 'VolumeInventory\src\VolumeInventory.ps1', 'VolumeInventory\src\Get-RecoveryVolume.ps1',
    'InstallFonts\Source\InstallFonts.ps1', 'TimeStamper\Source\TimeStamper.ps1', 'NextBootTray\NextBootTray.cmd',
    'MacriumTemplateUpdater\Source\MacriumTemplateUpdater.ps1') {
    $repository = $app.Split('\')[0]
    @{ Group = $repository; Domain = $repository; Path = (Split-Path $app -Parent); Filter = (Split-Path $app -Leaf) }
  }
  # CRP-392: the tools folder of every governed repository of inventory.json that has no entry of its own
  $root = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
  $inventoryFile = Join-Path (Split-Path $PSScriptRoot -Parent) 'data\inventory.json'
  $derived = if (Test-Path -LiteralPath $inventoryFile) {
    foreach ($entry in (Get-Content -LiteralPath $inventoryFile -Raw | ConvertFrom-Json).repositories) {
      if ($entry.Classification -ne 'lcm-governed') { continue }
      $path = $entry.RepositoryName + '\tools'
      if (@($explicit | Where-Object { $_.Path -eq $path }).Count -or -not (Test-Path -LiteralPath (Join-Path $root $path))) { continue }
      foreach ($filter in '*.ps1', '*.py') {
        @{ Group = $entry.RepositoryName; Domain = $entry.RepositoryName; Path = $path; Filter = $filter
          Exclude = @('Test-RepoReadiness.ps1', 'Invoke-ElevatedTest.ps1') }
      }
    }
  }
  @($explicit) + @($apps) + @($derived | Where-Object { $_ })
}

Export-ModuleMember -Function Get-LcmToolScanLocations
