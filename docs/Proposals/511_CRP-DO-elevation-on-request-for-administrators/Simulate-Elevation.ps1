<#
  Simulate-Elevation.ps1 - SIMULATION of the CRP-511 dialog flow. Elevates nothing, runs nothing, writes nothing.
  Module: CRP-511 prototype
  Authors: Rolf, Claude
#>
Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Windows.Forms
$script = 'D:\Git_Repositories\NextBootTray\Install-NextBootTray.ps1'
$hash = (Get-FileHash -LiteralPath $script).Hash.Substring(0, 12)
$owner = [System.Windows.Forms.Form]::new(); $owner.TopMost = $true
function Show-Step([string]$Title, [string]$Text) {
  $answer = [System.Windows.Forms.MessageBox]::Show($owner, $Text, "SIMULATION - $Title", 'YesNo', 'Warning', 'Button2')
  Write-Host "$Title -> $answer"
  return $answer -eq 'Yes'
}
function Show-Result([string]$Text) {
  [void][System.Windows.Forms.MessageBox]::Show($owner, "$Text`n`nNothing was elevated, run or written.", 'SIMULATION - result', 'OK', 'Information')
  Write-Host "Result: $Text"
}
if (-not (Show-Step 'Step 1 of 3: LCM DO asks' @"
DO cannot run this command elevated: it has no permission for it.

Command:  pwsh -File $script
Called by:  Claude Code (agent shell)
Purpose (from the tool catalog):  unknown - the script is not catalogued
File version:  $hash
It gets:  full administrator rights, not limited by LCM.

Continue to the Windows prompt?
"@)) { Show-Result 'Refused at step 1. The DO is aborted.'; exit 1 }
if (-not (Show-Step 'Step 2 of 3: Windows prompt (stand-in)' @"
Do you want to allow this app to make changes to your device?

PowerShell 7
Verified publisher: Microsoft Corporation

(The real prompt shows only this; it cannot show the LCM text.)
"@)) { Show-Result 'Elevation not granted. The DO is aborted.'; exit 1 }
# a script without catalog entry can only be elevated once (proposed condition)
$always = Show-Step 'Step 3 of 3: keep the permission?' @"
Elevation granted.

Allow this permanently?
The permission would cover $([System.IO.Path]::GetFileName($script)) in file version $hash only; after a change you are asked again.

Note: because this script is not in the tool catalog, the proposal is to offer one-time elevation only. Answer Yes to see what a permanent permission would do.
"@
if ($always) { Show-Result "The command would run elevated, and a permission for this file version would be written and logged." }
else { Show-Result 'The command would run elevated this once; no permission is written.' }
