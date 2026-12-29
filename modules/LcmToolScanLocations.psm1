<#
.SYNOPSIS
  Shared catalog discovery locations for generation and display invalidation.
.NOTES
  Module: LcmToolScanLocations
  Purpose: Share canonical discovery locations between generation and invalidation.
  Path: modules/LcmToolScanLocations.psm1
  Authors: Rolf, Copilot
  Version: 10.8.3
  Date: 2026-12-20 00:00:00
  Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-LcmToolScanLocations {
  [CmdletBinding()]
  param()
  @(
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools'; Filter='*.ps1' }
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools'; Filter='*.py' }
    @{ Group='LCM_Inventory'; Domain='LCM_Inventory'; Path='LCM_Inventory\tools\automation'; Filter='*.ahk' }  # CRP-345: AHK atoms
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools'; Filter='*.ps1' }
    @{ Group='General_Tools'; Domain='General_Tools'; Path='General_Tools\tools\AHK'; Filter='CapsOff.ahk' }  # CRP-442: the resident CapsOff atom only
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source'; Filter='@*' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source'; Filter='*.ps1' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source'; Filter='*.cmd' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source\Invariants'; Filter='*.ps1' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source\Customizations'; Filter='@*' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source\Customizations'; Filter='*.ps1' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source\Repair'; Filter='*.ps1' }
    @{ Group='SystemConfiguration'; Domain='SystemConfiguration'; Path='SystemConfiguration\Source\Repair'; Filter='*.cmd' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools'; Filter='*.py' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06\tools\subsystem'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06_Inventory'; Path='HaSSD06_Inventory\tools'; Filter='*.ps1' }
    @{ Group='HaSSD06'; Domain='HaSSD06_Inventory'; Path='HaSSD06_Inventory\tools'; Filter='*.py' }
    @{ Group='HaSSD06'; Domain='HaSSD06'; Path='HaSSD06'; Filter='*.py' }
    @{ Group='LCM_Supervision'; Domain='LCM_Supervision'; Path='LCM_Supervision\tools'; Filter='*.ps1' }
    @{ Group='LCM_Supervision'; Domain='LCM_Supervision_Inventory'; Path='LCM_Supervision_Inventory\tools'; Filter='*.py' }  # CRP-416
  )
}

Export-ModuleMember -Function Get-LcmToolScanLocations
