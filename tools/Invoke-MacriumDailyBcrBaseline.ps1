<#
.SYNOPSIS
  Prepares today's Macrium image as the writable Beyond Compare baseline with AutoHotkey (AHK) automation.
.DESCRIPTION
  Module: tools/Invoke-MacriumDailyBcrBaseline.ps1
  Purpose: Finds today's completed Macrium image, optionally starts the configured
  definition when today's image is absent, verifies and unmounts only known baseline candidates,
  mounts D: within candidate drive letters with AutoHotkey (AHK) UI automation for restricted folders
  and temporary write permissions, and opens the operator-owned _LCM Beyond Compare profile.
  Reuses an existing mounted baseline by default unless -NewBaseline is set.
  Implementation Choices (CRP-346 revision): the review window record is matched by start time as an instant
  (Test-LcmSameProcessStart); before, the JSON date conversion made it never match.
  Implementation Choices (CRP-307 / CRP-308): Uses dynamic CandidateDrives evaluation instead of hardcoded
  drive ranges; persists baseline telemetry in registry (MRMdrive, MRMTimeStamp, actMdrive, ActMTimeStamp);
  reuses existing healthy baseline to eliminate redundant unmount/remount cycles.
  Implementation Choices (BUG-341): baseline currency is decided by the mounted image identity
  (registry MRMImagePath equals today's completed image and MRMdrive equals the candidate drive);
  the newest lcm-internal log date inside the image is only the fallback heuristic. Before, an image
  whose internal logs predate its completion by more than 36 h was judged stale on every call and
  remounted again (6 remounts for one cohort BCR on 2026-11-16).
  Path: LCM_Inventory/tools/Invoke-MacriumDailyBcrBaseline.ps1
  Authors: Rolf, LCM_AI Engine, Claude
  Implementation Choices (CRP-346): BCR records the review window it starts (process ID, start time, handle,
  mounted drive) in scratch/BC_Review/review-window.json and tags only that window. A later run - also after
  a remount of a newer image on the same drive - refreshes its _LCM tab through the registered AHK tab atom
  instead of launching; a new window is launched only when no reusable window or no _LCM tab exists. Windows
  started before CRP-346 are adopted when exactly one window shows the _LCM tab.
  Version: 10.8.18
  Implementation Choices (CRP-461, operator 2026-12-27): -Unpin is replaced by -UseDrive <X:> (clear the pin, review
  the newest backup file on that drive, unmounting an older baseline there after the RULE-REV-013 check). Every date
  shown or recorded for a baseline is the backup file's time; the log entry inside the image stays only the key that
  recognises a mounted image.
  .DEPENDENCIES: Dismount-MacriumCurrentBaseline.ps1 (elevated, through DO) for -UseDrive.
  Implementation Choices (CRP-398 T1): the open states for the review scope (main path up to in_review) come from the
  lifecycle tables (Get-LcmLifecycleStates), no state list literal.
  Implementation Choices (CRP-358 step 4): the ledger is read through Read-LcmProposalDocument (live path = proposals.db).
  Date: 2026-12-22 00:00:00
  Implementation Choices (BUG-432): when a window record exists, a window BCR did not start is never adopted (its
  baseline is unknown; 2026-12-22 a foreign window was taken over after the recorded one had closed); a recorded window
  that compares another baseline stays open and is marked "[STALE: compares <drive>, current baseline <drive> - close it]".
  Implementation Choices (BUG-402): today's completed image is taken from the backup directory on disk through the
  atom Get-MacriumBackupStatus; Macrium HTML reports are no longer parsed (their first image path can be a purged file).
  The mount child process output goes to the host (Out-Host); before, its console lines were returned with the result object and
  Invoke-MacriumBcrReview.ps1 failed on $baseline.ImagePath under StrictMode.
  Implementation Choices (CRP-397, operator 2026-12-12 Q1-Q3 A): the baseline is chosen by the operator and stays as
  chosen. -Drive <X:> or -Image <path|file|yyyy-MM-dd> pins a baseline until -Unpin; without a pin the image selected
  by backup date (newest) is used, mounted on a free drive when not mounted yet. A baseline is identified solely by
  its content: the last cm_activity.log entry inside the mounted image, read live from each drive, so mounts and
  unmounts outside LCM are recognised; a pinned baseline that is no longer mounted is mounted again when its image is
  known, else the pin is cleared with a notice (operator Q1 A / Q2 A). What LCM knows (pin, current mounts, image
  file of those baselines) is in LCM_Inventory/bcr_baselines.json, current situation only (operator Q3). Several
  baselines stay mounted side by side; BCR never dismounts (only the operator does); when F: .. I: are all in use it
  stops with the list. The only drive check is the volume label of D:. Replaced: the log-based currency decision
  (BUG-348 item 6, 36 h tolerance), the newest-log candidate ranking and the detach-all remount.
  Implementation Choices (BUG-367): the check that required directory handling dirCompareFilesOnly in the _LCM profile
  was removed on operator instruction 2026-11-19 ("this check is not rq'd"); the value is only logged. The original
  purpose of the check is not documented. Left path, right path and content comparison stay checked.
.NOTES
  Caveats: Drive mounting requires administrative elevation (delegated to elevated worker via Invoke-ElevatedTest.ps1
  or Port 9876 daemon); Macrium Reflect UI automation requires Session 1 interactive desktop access. Mount operations
  time out after MountTimeoutSeconds (default: 120s).
  BUG-341: the identity check trusts the registry written by this tool's own mount; an image mounted
  manually on the same drive letter outside this tool is not detected (use -NewBaseline).
  CRP-397: the identity is read from the drive, so a manual mount or remount is recognised; its image file stays
  unknown until LCM mounts that image itself (a manual mount of the newest image may then be mounted a second time).
  Elevated Operations:
    - Set-LcmRegistryValue: Persists baseline telemetry to HKLM:\SOFTWARE\LCM\MacriumBaseline.
    - Mount-MacriumBaseline: Mounts completed Macrium backup image via elevated worker or daemon.
    - Dismount-MacriumBaseline: Detaches baseline candidate drive via elevated worker or daemon.
.PARAMETER BackupDefinitionPath
  Path to the Macrium Reflect XML backup definition file to monitor or execute.
.PARAMETER BackupDirectory
  Directory containing the completed Macrium .mrimgx backup images.
.PARAMETER ExpectedVolumeLabel
  Expected volume label for the mounted baseline partition (default: read live from D:, CRP-397).
.PARAMETER CandidateDrives
  List or delimited string of acceptable drive letters for mounting (length >= 1).
.PARAMETER PollSeconds
  Polling interval in seconds when awaiting Macrium backup completion.
.PARAMETER TimeoutMinutes
  Maximum wait time in minutes before timing out an in-progress Macrium backup.
.PARAMETER MountTimeoutSeconds
  Timeout in seconds for drive mount dialog interaction and volume appearance.
.PARAMETER ReviewScope
  Active CRP or BUG identifier to associate with the Beyond Compare window title.
.PARAMETER StartBackupIfMissing
  Automatically initiates the configured backup definition if today's image is not found.
.PARAMETER ForceNewBackup
  Forces execution of a fresh Macrium backup definition regardless of same-day images.
.PARAMETER NewBaseline
  Mounts the selected image again even when it is already mounted; no other baseline is detached (CRP-397).
.PARAMETER Drive
  Uses and pins the baseline mounted on this drive (e.g. G:), CRP-397.
.PARAMETER Image
  Uses and pins this image (full path, file name in the backup directory, or backup date yyyy-MM-dd); mounts it on a free drive when needed.
.PARAMETER UseDrive
  Reviews the newest backup file on this drive (e.g. F:): clears the pin and unmounts an older baseline there first
  (RULE-REV-013 applies). CRP-461; replaces -Unpin.
.PARAMETER ListBaselines
  Lists the mounted baselines (drive, image, pin) and exits.
.PARAMETER NoLaunchReview
  Mounts the baseline image and sets registry telemetry without opening Beyond Compare.
.PARAMETER ElevatedWorker
  Internal switch executed under administrative elevation to perform drive mounting.
.PARAMETER ReceiptPath
  Temporary JSON receipt path used by the elevated worker process.
.PARAMETER ImagePath
  Explicit path to the .mrimgx image to mount when executing as the elevated worker.
.PARAMETER Confirm
  Suppresses confirmation dialogs or provides explicit approval for baseline operations.
.PARAMETER Help
  Displays comprehensive usage instructions, parameter references, and copy-paste examples.
#>
[CmdletBinding()]
param(
  [ValidateNotNullOrEmpty()]
  [string]$BackupDefinitionPath = 'D:\OneDrive\Documents\Reflect\@B_D4P3+4-WDB850-AD.xml',

  [ValidateNotNullOrEmpty()]
  [string]$BackupDirectory = 'B:\Backups\D4P3+4-WDB850-AD',

  [string]$ExpectedVolumeLabel = '',

  [Parameter(Mandatory = $false, HelpMessage = 'List or delimited string of acceptable drive letters (length >= 1)')]
  [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

  [ValidateRange(1, 240)]
  [int]$PollSeconds = 60,

  [ValidateRange(1, 1440)]
  [int]$TimeoutMinutes = 240,

  [ValidateRange(30, 600)]
  [int]$MountTimeoutSeconds = 120,

  [string]$ReviewScope = '',

  [switch]$StartBackupIfMissing,

  [switch]$ForceNewBackup,

  [switch]$NewBaseline,

  [string]$Drive = '',

  [string]$Image = '',

  [string]$UseDrive = '',

  [switch]$ListBaselines,

  [switch]$NoLaunchReview,

  [switch]$ElevatedWorker,

  [string]$ReceiptPath = '',

  [string]$ImagePath = '',

  [Parameter(Mandatory = $false, HelpMessage = 'Suppresses confirmation dialogs')]
  [switch]$Confirm,

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$toolName = Split-Path $PSCommandPath -LeafBase
$inventoryRoot = Split-Path $PSScriptRoot -Parent
$logDirectory = Join-Path $inventoryRoot 'logs'
$reflectPath = 'C:\Program Files\Macrium\Reflect\Reflect.exe'
$bcompareCandidates = @(
  'C:\Program Files\Beyond Compare 5\BCompare.exe',
  'D:\Tools\Beyond Compare 5\BCompare.exe'
)
$bcomparePath = @($bcompareCandidates | Where-Object { Test-Path -LiteralPath $_ })[0]
$MacriumRegistryKey = 'HKLM:\SOFTWARE\LCM\MacriumBaseline'
$LcmRootRegistryKey = 'HKLM:\SOFTWARE\LCM'

# Shared Macrium discovery helpers and DO client (CRP-343)
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmMacriumAtoms.psm1') -Force
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmDoClient.psm1') -Force

$ahkModulePath = Join-Path $inventoryRoot 'modules\LcmAhkAtoms.psm1'
if (Test-Path -LiteralPath $ahkModulePath -PathType Leaf) {
  Import-Module -Name $ahkModulePath -Force -ErrorAction SilentlyContinue
}

# Approved elevated operations for this tool (RULE-ELEV-007)
New-Variable -Name ElevatedOperations -Value ([string[]]@(
  'Set-LcmRegistryValue',
  'Mount-MacriumBaseline',
  'Dismount-MacriumBaseline'
)) -Option ReadOnly -Scope Script -Force

function Write-BaselineLog {
  param(
    [ValidateSet('INFO', 'WARN', 'ERROR')]
    [string]$Level,

    [string]$Message
  )

  $entry = '{0} [{1}] {2}' -f (Get-Date).ToString('yyyy-MM-dd HH:mm:ss.fff'), $Level, $Message
  if ($WhatIfPreference) {
    Write-Host $entry
    return
  }
  if (-not (Test-Path -LiteralPath $logDirectory)) {
    New-Item -ItemType Directory -Path $logDirectory -Force | Out-Null
  }
  $logPath = Join-Path $logDirectory ('{0}-{1}.log' -f $toolName, (Get-Date).ToString('yyyyMMdd_HHmmss'))
  Add-Content -LiteralPath $logPath -Value $entry -Encoding utf8
  Write-Host $entry
}

function Write-WorkerReceipt {
  param(
    [bool]$Succeeded,
    [string]$Message,
    [string]$ImagePath = '',
    [string]$MountedDrive = '',
    [object]$MountEvidence = $null
  )

  if ([string]::IsNullOrWhiteSpace($ReceiptPath)) {
    return
  }
  [pscustomobject]@{
    Succeeded = $Succeeded
    Message = $Message
    ImagePath = $ImagePath
    MountedDrive = $MountedDrive
    MountEvidence = $MountEvidence
    Timestamp = (Get-Date).ToString('o')
  } | ConvertTo-Json | Set-Content -LiteralPath $ReceiptPath -Encoding utf8
}

function Set-LcmReviewWindowTitle {
  param(
    [Parameter(Mandatory = $true)]
    [System.Diagnostics.Process]$Window,

    [Parameter(Mandatory = $true)]
    [string]$Scope
  )

  if (-not ('LcmBcrWindowTitle' -as [type])) {
    Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;

public static class LcmBcrWindowTitle
{
    [DllImport("user32.dll", CharSet = CharSet.Unicode, SetLastError = true)]
    public static extern bool SetWindowText(IntPtr hWnd, string lpString);
}
'@
  }

  $baseTitle = $Window.MainWindowTitle -replace '\s+\[(?:CRP|BUG|COH)-[^\]]+\]$', ''
  $title = '{0} [{1}]' -f $baseTitle, $Scope

  $deadline = (Get-Date).AddSeconds(5)
  do {
    [void][LcmBcrWindowTitle]::SetWindowText($Window.MainWindowHandle, $title)
    Start-Sleep -Milliseconds 250
    $Window.Refresh()
  } while ($Window.MainWindowTitle -ne $title -and (Get-Date) -lt $deadline)

  if ($Window.MainWindowTitle -ne $title -and -not [string]::IsNullOrWhiteSpace($Window.MainWindowTitle)) {
    throw "Beyond Compare did not retain the review title. Expected '$title'; actual '$($Window.MainWindowTitle)'."
  }
  return $title
}

function Get-CompletedTodayImage {
  # BUG-402: the disk decides. The newest .mrimgx of today in the backup directory that no writer holds open is the
  # completed image (atom Get-MacriumBackupStatus). Macrium HTML reports are not read: a report lists purged images
  # ("Delete Diff File: ...") before the new one, so its first image path is not the produced image.
  param(
    [datetime]$NotBefore = [datetime]::MinValue
  )

  if (-not (Test-Path -LiteralPath $BackupDirectory)) {
    Write-BaselineLog -Level WARN -Message "Macrium backup directory is unavailable: $BackupDirectory"
    return $null
  }
  $cutoff = if ($NotBefore -gt (Get-Date).Date) { $NotBefore } else { (Get-Date).Date }
  $status = Get-MacriumBackupStatus -BackupDefinitionPath $BackupDefinitionPath -BackupDirectory $BackupDirectory -NotBefore $cutoff
  if (-not $status.CompletedToday) {
    if ($null -ne $status.InProgressImage) {
      Write-BaselineLog -Level INFO -Message "Backup image still being written: $($status.InProgressImage)"
    }
    return $null
  }
  return [pscustomobject]@{
    ImagePath = $status.LatestImage
    ReportPath = ''
    CompletionTime = $status.CompletionTime
  }
}

function Get-AutomaticBackupStartReceiptPath {
  $directory = Join-Path $inventoryRoot 'data\artifacts'
  return Join-Path $directory 'macrium-automatic-backup-start.json'
}

function Test-AutomaticBackupAlreadyStartedToday {
  $receiptPath = Get-AutomaticBackupStartReceiptPath
  if (-not (Test-Path -LiteralPath $receiptPath)) {
    return $false
  }
  try {
    $receipt = Get-Content -LiteralPath $receiptPath -Raw -Encoding utf8 | ConvertFrom-Json
    return [string]$receipt.requested_date -eq (Get-Date).ToString('yyyy-MM-dd') -and
      [string]$receipt.backup_definition_path -eq $BackupDefinitionPath
  } catch {
    throw "Automatic Macrium backup-start receipt is unreadable: $receiptPath. Correct or remove it before retrying."
  }
}

function Save-AutomaticBackupStartReceipt {
  $receiptPath = Get-AutomaticBackupStartReceiptPath
  $directory = Split-Path $receiptPath -Parent
  if (-not (Test-Path -LiteralPath $directory)) {
    New-Item -ItemType Directory -Path $directory -Force | Out-Null
  }
  [ordered]@{
    requested_at = (Get-Date).ToString('o')
    requested_date = (Get-Date).ToString('yyyy-MM-dd')
    backup_definition_path = $BackupDefinitionPath
    backup_directory = $BackupDirectory
  } | ConvertTo-Json | Set-Content -LiteralPath $receiptPath -Encoding utf8
}

function Start-MacriumBackupAndWait {
  param(
    [switch]$Automatic
  )

  if ($Automatic -and (Test-AutomaticBackupAlreadyStartedToday)) {
    throw "An automatic Macrium backup was already requested today. Automatic baseline creation is limited to once per local calendar day; use -ForceNewBackup for an explicit additional baseline."
  }
  if ($WhatIfPreference) {
    Write-BaselineLog -Level INFO -Message 'WhatIf: would start the configured Macrium backup definition and wait for today''s completed Macrium report.'
    return $null
  }

  $requestedAt = Get-Date
  Write-BaselineLog -Level INFO -Message "Starting configured Macrium definition '$BackupDefinitionPath'."
  Start-Process -FilePath $reflectPath -ArgumentList @('-e', $BackupDefinitionPath) | Out-Null
  if ($Automatic) {
    Save-AutomaticBackupStartReceipt
  }

  $deadline = $requestedAt.AddMinutes($TimeoutMinutes)
  do {
    Start-Sleep -Seconds $PollSeconds
    $completedImage = Get-CompletedTodayImage -NotBefore $requestedAt
  } while ($null -eq $completedImage -and (Get-Date) -lt $deadline)
  if ($null -eq $completedImage) {
    throw "No completed Macrium backup for today was found within $TimeoutMinutes minute(s) of the request."
  }
  return $completedImage
}

function Resolve-BaselineReviewScope {
  if (-not [string]::IsNullOrWhiteSpace($ReviewScope)) {
    return $ReviewScope
  }
  $proposalFile = Join-Path $inventoryRoot 'data\proposals\proposals.db'
  Import-Module -Name (Join-Path $inventoryRoot 'modules\ProposalManager.psm1')
  if (-not (Test-LcmProposalDocument -Path $proposalFile)) {  # CRP-358: the live ledger is proposals.db
    return 'BCR-BASELINE-DUMMY'
  }
  Import-Module -Name (Join-Path $inventoryRoot 'modules\ProposalManager.psm1')
  $store = Read-LcmProposalDocument -Path $proposalFile  # CRP-358: the live ledger is proposals.db
  Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmLifecycleData.psm1')  # CRP-398
  $openStates = @(Get-LcmLifecycleStates -Through in_review)  # main path up to the review gate
  $activeProposals = @($store.proposals | Where-Object {
    $_.state -in $openStates
  } | Sort-Object id)
  if ($activeProposals.Count -eq 0) {
    return 'BCR-BASELINE-DUMMY'
  }
  return $activeProposals[0].crp_id
}

function Set-LcmRegistryValue {
  param(
    [string]$KeyPath,
    [string]$Name,
    [object]$Value,
    [string]$PropertyType = 'String'
  )
  if ($WhatIfPreference) {
    Write-BaselineLog -Level INFO -Message "WhatIf: would set registry $KeyPath\$Name = '$Value'"
    return
  }

  # Legitimacy validation (RULE-ELEV-007)
  $isLcmKey = $KeyPath -match '^(?i)HKLM:\\SOFTWARE\\LCM(?:\\[^\\]+)*$' -or
              $KeyPath -match '^(?i)HKLM:\\SYSTEM\\CurrentControlSet\\Control\\Session Manager\\Environment$'
  if (-not $isLcmKey) {
    throw "Registry write rejected: '$KeyPath' is outside legitimate LCM namespaces (RULE-ELEV-007)."
  }

  # Skip write if registry already holds this exact value
  $currentVal = Get-LcmRegistryValue -KeyPath $KeyPath -Name $Name
  if ($null -ne $currentVal -and [string]$currentVal -eq [string]$Value) {
    return
  }

  # Check if current process is elevated
  $isElevated = $false
  try {
    $identity = [System.Security.Principal.WindowsIdentity]::GetCurrent()
    $principal = [System.Security.Principal.WindowsPrincipal]::new($identity)
    $isElevated = $principal.IsInRole([System.Security.Principal.WindowsBuiltInRole]::Administrator)
  } catch {}

  if ($isElevated) {
    try {
      if (-not (Test-Path -LiteralPath $KeyPath)) {
        New-Item -Path $KeyPath -Force | Out-Null
      }
      Set-ItemProperty -Path $KeyPath -Name $Name -Value $Value -Type $PropertyType -Force | Out-Null
      Write-BaselineLog -Level INFO -Message "Registry updated (in-process elevated): $KeyPath\$Name = '$Value'"
      return
    } catch {
      Write-BaselineLog -Level WARN -Message "Failed to write registry $KeyPath\${Name}: $($_.Exception.Message)"
      return
    }
  }

  # Un-elevated execution: Verify operation is in immutable allowlist
  if ('Set-LcmRegistryValue' -notin $script:ElevatedOperations) {
    throw "Operation 'Set-LcmRegistryValue' is not in the approved `$ElevatedOperations allowlist for this tool."
  }

  # Atomic delegation to Port 9876 Elevated Desktop Daemon
  $daemonPort = if ($env:LCM_DAEMON_PORT -match '^\d+$') { [int]$env:LCM_DAEMON_PORT } else { 9876 }
  $daemonUrl = "http://127.0.0.1:$daemonPort/execute"
  try {
    # CRP-343: the write runs in the registered elevated atom Set-LcmMachineRegistry.ps1 (admin tool),
    # authenticated with the daemon key (LcmDoClient.psm1); an inline command is never elevated.
    $registryAtom = Join-Path $PSScriptRoot 'Set-LcmMachineRegistry.ps1'
    $regCmd = "& pwsh -NoProfile -ExecutionPolicy Bypass -File '$registryAtom' -KeyPath '$KeyPath' -Name '$Name' -Value '$Value' -PropertyType '$PropertyType'"
    Write-Verbose ('Registry atom via daemon {0}' -f $daemonUrl)
    $res = Invoke-LcmDaemonCommand -Command $regCmd -Sync -Elevated -TimeoutSeconds 30
    if ($res.status -in @('COMPLETED', 'DISPATCHED') -or $res.exitCode -eq 0) {
      Write-BaselineLog -Level INFO -Message "Registry updated (atomic daemon delegation): $KeyPath\$Name = '$Value'"
      return
    }
    Write-BaselineLog -Level WARN -Message "Atomic elevation delegation failed for $KeyPath\${Name}: $($res.stderr)"
  } catch {
    Write-BaselineLog -Level WARN -Message "Atomic elevation delegation unreachable for $KeyPath\${Name}: $($_.Exception.Message)"
  }
}

function Get-LcmRegistryValue {
  param(
    [string]$KeyPath,
    [string]$Name
  )
  try {
    if (Test-Path -LiteralPath $KeyPath) {
      $prop = Get-ItemProperty -Path $KeyPath -Name $Name -ErrorAction SilentlyContinue
      if ($null -ne $prop -and $prop.PSObject.Properties[$Name]) {
        return $prop.$Name
      }
    }
  } catch {
    Write-Verbose "Could not read registry value: $_"
  }
  return $null
}

function ConvertTo-LcmCandidateDrives {
  param([object]$Drives)
  $list = [System.Collections.Generic.List[string]]::new()
  if ($null -eq $Drives) {
    return @('F', 'G', 'H', 'I')
  }
  if ($Drives -is [string]) {
    $split = $Drives -split '[;,]'
    foreach ($s in $split) {
      $clean = $s.Trim().TrimEnd('\', '/').TrimEnd(':').ToUpperInvariant()
      if (-not [string]::IsNullOrWhiteSpace($clean)) { $list.Add($clean) }
    }
  } elseif ($Drives -is [System.Collections.IEnumerable]) {
    foreach ($item in $Drives) {
      $clean = [string]$item.Trim().TrimEnd('\', '/').TrimEnd(':').ToUpperInvariant()
      if (-not [string]::IsNullOrWhiteSpace($clean)) { $list.Add($clean) }
    }
  }
  if ($list.Count -lt 1) {
    throw 'The candidate drives list must have a length >= 1.'
  }
  return @($list)
}
Set-Alias -Name Normalize-LcmCandidateDrives -Value ConvertTo-LcmCandidateDrives
Set-Alias -Name ConvertTo-LcmCandidateDrive -Value ConvertTo-LcmCandidateDrives

# Find-MountedMacriumBaselineCandidates: moved (CRP-343) - shared helper in modules/LcmMacriumAtoms.psm1

# Find-MountedMacriumBaseline: moved (CRP-343) - shared helper in modules/LcmMacriumAtoms.psm1

function Get-LcmReviewWindows {
  return @(Get-Process -Name 'BCompare' -ErrorAction SilentlyContinue | Where-Object {
    $_.MainWindowTitle -and
    ($_.MainWindowTitle -match '^_LCM\*?\s*-\s*Folder Compare')
  })
}

# CRP-346: BCR owns the review window it starts. The record identifies it by process ID, process start time and
# window handle (not by title, which shows only the active tab); the mounted drive is the compare root of the
# _LCM session (F:\Git_Repositories against Git_Repositories); the folder focused below the roots is irrelevant.
$script:ReviewWindowRecordPath = Join-Path $PSScriptRoot '..\scratch\BC_Review\review-window.json'

function Save-LcmReviewWindowRecord {
  param(
    [Parameter(Mandatory = $true)] [System.Diagnostics.Process]$Window,
    [Parameter(Mandatory = $true)] [string]$MountedDrive,
    [string]$Scope = ''
  )
  $record = [ordered]@{
    ProcessId    = $Window.Id
    StartTime    = $Window.StartTime.ToString('o')
    Handle       = [int64]$Window.MainWindowHandle
    MountedDrive = $MountedDrive.TrimEnd(':').ToUpperInvariant() + ':'
    ReviewScope  = $Scope
    RecordedAt   = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  }
  $dir = Split-Path $script:ReviewWindowRecordPath -Parent
  if (-not (Test-Path -LiteralPath $dir)) { $null = New-Item -ItemType Directory -Path $dir -Force }
  $record | ConvertTo-Json | Set-Content -LiteralPath $script:ReviewWindowRecordPath -Encoding UTF8
}

function Test-LcmSameProcessStart {
  # CRP-346: ConvertFrom-Json returns the recorded ISO start time as a DateTime; [string] cut it to seconds, so the
  # record never matched and reuse depended on the active-tab fallback. Compare both as instants (UTC, 1 ms).
  param([Parameter(Mandatory = $true)] $Recorded, [Parameter(Mandatory = $true)] [datetime]$Actual)
  try {
    $recordedUtc = if ($Recorded -is [datetime]) { ([datetime]$Recorded).ToUniversalTime() } else { [datetimeoffset]::Parse([string]$Recorded, [Globalization.CultureInfo]::InvariantCulture).UtcDateTime }
  } catch {
    return $false
  }
  return [math]::Abs(($recordedUtc - $Actual.ToUniversalTime()).TotalMilliseconds) -lt 1
}

# BUG-432: a recorded window that compares another baseline is left open (never closed by a tool, RULE-REV-012) and
# marked stale in its title once the new window is open, so the operator does not review in it by mistake.
$script:StaleReviewWindow = $null

function Find-LcmReusableReviewWindow {
  param([Parameter(Mandatory = $true)] [string]$MountedDrive)
  $drive = $MountedDrive.TrimEnd(':').ToUpperInvariant() + ':'
  if (Test-Path -LiteralPath $script:ReviewWindowRecordPath) {
    try {
      $record = Get-Content -LiteralPath $script:ReviewWindowRecordPath -Raw | ConvertFrom-Json
      $window = Get-Process -Id ([int]$record.ProcessId) -ErrorAction SilentlyContinue
      if ($null -ne $window -and $window.ProcessName -eq 'BCompare' -and $window.MainWindowHandle -ne 0 -and
          (Test-LcmSameProcessStart -Recorded $record.StartTime -Actual $window.StartTime)) {
        if ([string]$record.MountedDrive -eq $drive) { return $window }
        Write-BaselineLog -Level INFO -Message "Recorded review window (PID $($window.Id)) compares $($record.MountedDrive), not $drive; a new window is needed."
        $script:StaleReviewWindow = [pscustomobject]@{ Window = $window; Drive = [string]$record.MountedDrive }
        return $null
      }
      # BUG-432: the recorded window is gone; a window BCR did not start compares an unknown baseline and is not adopted.
      Write-BaselineLog -Level INFO -Message "Recorded review window (PID $($record.ProcessId)) is no longer open; a new window is launched (other Beyond Compare windows are not adopted: their baseline is unknown)."
      return $null
    } catch {
      Write-BaselineLog -Level WARN -Message "Review window record unreadable ($($_.Exception.Message)); falling back to title search."
    }
  }
  # Windows started before CRP-346 have no record: adopt exactly one window whose active tab is _LCM.
  $legacy = @(Get-LcmReviewWindows)
  if ($legacy.Count -eq 1) { return $legacy[0] }
  return $null
}

function Invoke-LcmReviewWindowRefresh {
  param([Parameter(Mandatory = $true)] [System.Diagnostics.Process]$Window)
  try {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmAhkAtoms.psm1') -Force
    $result = Invoke-LcmAhkAtom -Intent 'select-beyondcomparetab' -ArgumentList @([string][int64]$Window.MainWindowHandle, 'refresh', '_LCM') -TimeoutSeconds 30
    foreach ($line in @(([string]$result.Output) -split "`r?`n" | Where-Object { $_ })) { Write-BaselineLog -Level INFO -Message "[AHK] $line" }
    # CRP-346: 0 refreshed, 3 no _LCM tab (launch allowed); anything else is a failure that must not cause a relaunch.
    return $(if ($result.ExitCode -eq 0) { 'Refreshed' } elseif ($result.ExitCode -eq 3) { 'NoLcmTab' } else { 'Failed' })
  } catch {
    Write-BaselineLog -Level WARN -Message "Tab refresh atom failed ($($_.Exception.Message))."
    return 'Failed'
  }
}

function Open-LcmReviewWindow {
  param(
    [Parameter(Mandatory = $true)] [string]$BComparePath,
    [Parameter(Mandatory = $true)] [string]$MountedDrive,
    [string]$Scope = ''
  )
  $existing = Find-LcmReusableReviewWindow -MountedDrive $MountedDrive
  if ($null -ne $existing) {
    $refreshStatus = Invoke-LcmReviewWindowRefresh -Window $existing
    if ($refreshStatus -eq 'Failed') {
      Write-BaselineLog -Level WARN -Message "Could not refresh the review window (PID $($existing.Id)); no new window is launched. Press Ctrl+F5 (Full Refresh) in its _LCM tab."
      return [pscustomobject]@{ Launched = $false; Reused = $true }
    }
    if ($refreshStatus -eq 'Refreshed') {
      $existing.Refresh()
      # The record says what BCR started, not what the window shows now: the operator or another session can change
      # the folders of its _LCM tab. Reuse only on the folders really shown (the refresh has selected that tab).
      Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmMacriumAtoms.psm1')
      $shown = @(Get-LcmWindowFolderPaths -Handle $existing.MainWindowHandle)
      $baselineRoot = $MountedDrive.TrimEnd(':').ToUpperInvariant() + ':\Git_Repositories'
      $liveRoot = [System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))
      if (-not (Test-LcmReviewFolders -Folders $shown -BaselineRoot $baselineRoot -LiveRoot $liveRoot)) {
        $shownText = if ($shown.Count) { $shown -join ' and ' } else { 'folders that cannot be read' }
        Write-BaselineLog -Level WARN -Message "Review window (PID $($existing.Id)) shows $shownText, not $baselineRoot and $liveRoot; a new window is needed."
        $script:StaleReviewWindow = [pscustomobject]@{ Window = $existing; Drive = $shownText }
      } else {
      Save-LcmReviewWindowRecord -Window $existing -MountedDrive $MountedDrive -Scope $Scope
      $reviewTitle = Set-LcmReviewWindowTitle -Window $existing -Scope $Scope
      Write-BaselineLog -Level INFO -Message "Refreshed the _LCM tab of the existing review window (PID $($existing.Id)) instead of launching; title '$reviewTitle'."
      return [pscustomobject]@{ Launched = $false; Reused = $true }
      }
    } else {
      Write-BaselineLog -Level INFO -Message "Existing review window (PID $($existing.Id)) has no _LCM tab; launching a new review window."
    }
  }
  $before = @(Get-Process -Name 'BCompare' -ErrorAction SilentlyContinue | ForEach-Object { $_.Id })
  Start-LcmBCompareProcess -BComparePath $BComparePath -Arguments @('/solo', '_LCM')
  $deadline = (Get-Date).AddSeconds(60)
  $window = $null
  do {
    Start-Sleep -Milliseconds 250
    $window = @(Get-Process -Name 'BCompare' -ErrorAction SilentlyContinue | Where-Object { $_.Id -notin $before -and $_.MainWindowHandle -ne 0 -and $_.MainWindowTitle -match '^_LCM' }) | Select-Object -First 1
  } while ($null -eq $window -and (Get-Date) -lt $deadline)
  if ($null -ne $window) {
    Save-LcmReviewWindowRecord -Window $window -MountedDrive $MountedDrive -Scope $Scope
    $reviewTitle = Set-LcmReviewWindowTitle -Window $window -Scope $Scope
    Write-BaselineLog -Level INFO -Message "Set Beyond Compare review title to '$reviewTitle' (own window, PID $($window.Id))."
    if ($null -ne $script:StaleReviewWindow -and -not $script:StaleReviewWindow.Window.HasExited) {
      $staleTitle = Set-LcmReviewWindowTitle -Window $script:StaleReviewWindow.Window -Scope ("STALE: compares {0}, current baseline {1} - close it" -f $script:StaleReviewWindow.Drive, ($MountedDrive.TrimEnd(':').ToUpperInvariant() + ':'))
      Write-BaselineLog -Level WARN -Message "Former review window (PID $($script:StaleReviewWindow.Window.Id)) still compares $($script:StaleReviewWindow.Drive); marked '$staleTitle'. It stays open until the operator closes it (RULE-REV-012)."
    }
  } else {
    Write-BaselineLog -Level INFO -Message 'Beyond Compare launched; the new window did not appear within 60 s, so it was not recorded or tagged.'
  }
  return [pscustomobject]@{ Launched = $true; Reused = $false }
}

function Start-LcmBCompareProcess {
  param(
    [Parameter(Mandatory = $true)]
    [string]$BComparePath,
    [string[]]$Arguments = @('/solo', '_LCM')
  )

  # RULE-DSP-007 / RULE-PS-008: Always dispatch BCompare to Session 1 via Desktop Daemon
  # This guarantees the GUI opens on the interactive desktop without elevated token poisoning.
  $daemonUrl = 'http://127.0.0.1:9876/execute'
  $argListArray = @($Arguments | ForEach-Object { "'$_'" }) -join ', '
  $dispatchedViaDaemon = $false

  try {
    $ping = Invoke-RestMethod -Uri 'http://127.0.0.1:9876/ping' -TimeoutSec 1 -ErrorAction Stop
    if ($ping.status -eq 'ONLINE') {
      $body = @{
        command  = "Start-Process -FilePath `"$BComparePath`" -ArgumentList @($argListArray)"
        elevated = $false
        sync     = $false
      } | ConvertTo-Json
      Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmDoClient.psm1')
      $resp = Invoke-RestMethod -Uri $daemonUrl -Method Post -Headers (Get-LcmDaemonHeaders -Port ([uri]$daemonUrl).Port) -Body $body -ContentType 'application/json' -TimeoutSec 5 -ErrorAction Stop
      if ($resp.status -eq 'DISPATCHED') {
        $dispatchedViaDaemon = $true
        Write-BaselineLog -Level INFO -Message 'Dispatched Beyond Compare 5 to Session 1 via Desktop Daemon.'
      }
    }
  } catch {
    Write-BaselineLog -Level WARN -Message "Desktop Daemon dispatch unavailable ($($_.Exception.Message)); falling back to local Start-Process."
  }

  if (-not $dispatchedViaDaemon) {
    Start-Process -FilePath $BComparePath -ArgumentList $Arguments | Out-Null
  }
}

function Remove-OrphanedBCompareProcesses {
  # RULE-REV-012 Window Non-Interference: Automated tools must not kill initializing or existing BCompare instances.
}

# Get-MountedBaselineEvidence: moved (CRP-343) - shared helper in modules/LcmMacriumAtoms.psm1

function Close-MountedImageReview {
  # RULE-REV-012: Non-interference with operator BC windows. Do not forcefully close operator sessions.
}

function Test-LcmBcrProfile {
  param(
    [ValidateSet('F', 'G', 'H', 'I')]
    [string]$MountedDriveLetter
  )
  $sessionRegistryPath = Join-Path $env:APPDATA 'Scooter Software\Beyond Compare 5\BCSessions.xml'
  if (-not (Test-Path -LiteralPath $sessionRegistryPath -PathType Leaf)) {
    throw "Beyond Compare session registry was not found: $sessionRegistryPath"
  }

  [xml]$sessionRegistry = Get-Content -LiteralPath $sessionRegistryPath
  $session = $sessionRegistry.SelectSingleNode("//TDirCompareSession[@Value='_LCM']")
  if ($null -eq $session) {
    throw 'The required _LCM Beyond Compare profile was not found.'
  }

  $expectedLeftPath = "$MountedDriveLetter`:\Git_Repositories"
  $leftPath = $session.SelectSingleNode('./Specs/Left').GetAttribute('Value')
  $rightPath = $session.SelectSingleNode('./Specs/Right').GetAttribute('Value')
  $contentComparison = $session.SelectSingleNode('./Rules/UseContentComparison').GetAttribute('Value')
  $directoryHandlingNode = $session.SelectSingleNode('./State/DirHandling')
  $directoryHandling = if ($null -eq $directoryHandlingNode) {
    'implicit default'
  } else {
    $directoryHandlingNode.GetAttribute('Value')
  }

  if ($leftPath -ne $expectedLeftPath) {
    $leftDrive = ($leftPath -split ':')[0].Trim().ToUpperInvariant()
    if ($leftDrive -in @('F', 'G', 'H', 'I')) {
      $session.SelectSingleNode('./Specs/Left').SetAttribute('Value', $expectedLeftPath)
      $sessionRegistry.Save($sessionRegistryPath)
      Write-BaselineLog -Level INFO -Message "Synchronized _LCM Beyond Compare profile left path from '$leftPath' to '$expectedLeftPath'."
      $leftPath = $expectedLeftPath
    } else {
      throw "The _LCM Beyond Compare profile specifies left path '$leftPath'; expected '$expectedLeftPath'."
    }
  }
  if ($rightPath -ne ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))) {
    throw "The _LCM Beyond Compare profile specifies right path '$rightPath'; expected '$([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))'."
  }
  if ($contentComparison -ne 'True') {
    throw "The _LCM Beyond Compare profile requires content comparison enabled; actual value is '$contentComparison'."
  }
  # BUG-367: check removed on operator instruction 2026-11-19; the value is logged only.
  if ($null -ne $directoryHandlingNode -and $directoryHandling -ne 'dirCompareFilesOnly') {
    Write-BaselineLog -Level INFO -Message "_LCM Beyond Compare profile directory handling is '$directoryHandling' (operator choice, BUG-367)."
  }

  return [pscustomobject]@{
    Name = '_LCM'
    LeftPath = $leftPath
    RightPath = $rightPath
    ContentComparison = ($contentComparison -eq 'True')
    DirectoryHandling = $directoryHandling
  }
}

# Invoke-ElevatedBaselineWorker: moved (CRP-343) - now the elevated atom tools/Invoke-MacriumMountWorker.ps1

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " MACRIUM DAILY BCR BASELINE MOUNT & VALIDATOR ENGINE" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Prepares today's Macrium Reflect backup as the writable Beyond Compare baseline,"
  Write-Host "  validates candidate drive labels, tracks host registry telemetry, and opens _LCM."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Invoke-MacriumDailyBcrBaseline.ps1 [-Drive <X:> | -Image <path|file|yyyy-MM-dd>] [-UseDrive <X:>] [-ListBaselines] [-CandidateDrives <list>] [-NewBaseline] [-ForceNewBackup] [-StartBackupIfMissing] [-ReviewScope <CRP|BUG>] [-NoLaunchReview] [-h]"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -CandidateDrives <list>   : List/delimited string of drive letters to check (Default: F;G;H;I)."
  Write-Host "  -Drive <X:>               : Uses and pins the baseline mounted on this drive (until -Unpin)."
  Write-Host "  -Image <path|file|date>   : Uses and pins this image; mounts it on a free drive when needed."
  Write-Host "  -UseDrive <X:>            : Clears the pin and reviews the newest backup file on this drive (unmounts an older baseline)."
  Write-Host "  -ListBaselines            : Lists mounted baselines (drive, image, pin) and exits."
  Write-Host "  -NewBaseline              : Mounts the selected image again even if mounted; nothing is dismounted."
  Write-Host "  -ForceNewBackup           : Forces starting a new Macrium backup even if one exists today."
  Write-Host "  -StartBackupIfMissing     : Automatically starts backup if no completed report exists today."
  Write-Host "  -ExpectedVolumeLabel <str>: Expected volume label on candidate drives (Default: label of D:)."
  Write-Host "  -BackupDefinitionPath <str>: Path to Macrium XML backup definition."
  Write-Host "  -BackupDirectory <str>    : Path to backup storage folder containing .mrimgx files."
  Write-Host "  -ReviewScope <CRP|BUG>    : Proposal identifier to stamp into Beyond Compare title."
  Write-Host "  -NoLaunchReview           : Mounts baseline and records registry without opening Beyond Compare."
  Write-Host "  -MountTimeoutSeconds <int>: Timeout in seconds for drive mount operations (Default: 120)."
  Write-Host "  -h, -Help, -?             : Displays this parameter reference."
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

if (-not (Test-Path -LiteralPath $reflectPath -PathType Leaf)) {
  throw "Macrium Reflect executable was not found: $reflectPath"
}

$normalizedDrives = ConvertTo-LcmCandidateDrives -Drives $CandidateDrives

if ($ElevatedWorker) {
  # CRP-343: legacy entry point; the elevated worker is the atom tools/Invoke-MacriumMountWorker.ps1.
  $legacyDrives = (@(ConvertTo-LcmCandidateDrives -Drives $CandidateDrives) -join ';')
  & (Join-Path $PSScriptRoot 'Invoke-MacriumMountWorker.ps1') -ImagePath $ImagePath -CandidateDrives $legacyDrives -ExpectedVolumeLabel $ExpectedVolumeLabel -MountTimeoutSeconds $MountTimeoutSeconds -ReceiptPath $ReceiptPath
  exit $LASTEXITCODE
}

# CRP-397: the only drive check is "volume label equals that of D:", read live unless given explicitly
if ([string]::IsNullOrWhiteSpace($ExpectedVolumeLabel)) {
  $ExpectedVolumeLabel = Get-LcmReferenceVolumeLabel -Drive 'D'
}

function Get-BaselineImageInfo {
  param([Parameter(Mandatory = $true)][string]$Path)
  $item = Get-Item -LiteralPath $Path -ErrorAction SilentlyContinue
  return [pscustomobject]@{
    ImagePath = $Path
    CompletionTime = if ($null -ne $item) { $item.LastWriteTime } else { $null }
  }
}

function Resolve-BaselineImage {
  # CRP-397: -Image accepts a full path, a file name in the backup directory, or a backup date (yyyy-MM-dd: newest image of that day)
  param([Parameter(Mandatory = $true)][string]$Selector)
  if (Test-Path -LiteralPath $Selector -PathType Leaf) {
    return Get-BaselineImageInfo -Path (Resolve-Path -LiteralPath $Selector).Path
  }
  $inDirectory = Join-Path $BackupDirectory $Selector
  if (Test-Path -LiteralPath $inDirectory -PathType Leaf) {
    return Get-BaselineImageInfo -Path $inDirectory
  }
  $day = [datetime]::MinValue
  if ($Selector -match '^\d{4}-\d{2}-\d{2}$' -and [datetime]::TryParseExact($Selector, 'yyyy-MM-dd', [cultureinfo]::InvariantCulture, [System.Globalization.DateTimeStyles]::None, [ref]$day)) {
    $ofDay = @(Get-ChildItem -LiteralPath $BackupDirectory -Filter '*.mrimgx' -File -ErrorAction SilentlyContinue |
      Where-Object { $_.LastWriteTime.Date -eq $day.Date -and -not (Test-MacriumImageInUse -ImagePath $_.FullName) } |
      Sort-Object LastWriteTime -Descending)
    if ($ofDay.Count -gt 0) {
      return Get-BaselineImageInfo -Path $ofDay[0].FullName
    }
    throw "No completed Macrium image of $Selector was found in $BackupDirectory."
  }
  throw "-Image '$Selector' is neither an image path, an image file name in $BackupDirectory, nor a date (yyyy-MM-dd)."
}

# CRP-397 (operator 2026-12-12): a baseline is identified solely by its content, the last cm_activity.log entry inside
# the image, read live from each drive; what LCM learned (image -> identity, pin, mounts seen) is in bcr_baselines.json.
$catalogPath = Join-Path $inventoryRoot 'bcr_baselines.json'
$catalog = Read-LcmBaselineCatalog -Path $catalogPath
$mounted = @(Get-LcmMountedBaselines -Drives $normalizedDrives -ExpectedVolumeLabel $ExpectedVolumeLabel)
$adoptedDrive = ''

function Find-CatalogImageByIdentity {
  param([string]$Identity)
  if ([string]::IsNullOrWhiteSpace($Identity)) { return $null }
  return @($catalog.Images | Where-Object { [string]$_.Identity -eq $Identity -and (Test-Path -LiteralPath ([string]$_.ImagePath) -PathType Leaf) } | Sort-Object { [string]$_.LearnedAt } -Descending) | Select-Object -First 1
}

function Find-CatalogIdentityByImage {
  param([string]$Path)
  $entry = @($catalog.Images | Where-Object { [string]$_.ImagePath -eq $Path }) | Select-Object -First 1
  if ($null -eq $entry) { return '' }
  return [string]$entry.Identity
}

function Get-BaselineDateText {
  # CRP-461: a baseline's date is the backup file's time, never a log entry inside the image
  param([string]$ImagePath)
  if (-not [string]::IsNullOrWhiteSpace($ImagePath) -and (Test-Path -LiteralPath $ImagePath -PathType Leaf)) {
    return 'backup ' + (Get-Item -LiteralPath $ImagePath).LastWriteTime.ToString('yyyy-MM-dd HH:mm:ss')
  }
  return 'backup date unknown'
}

function Format-BaselineList {
  $lines = [System.Collections.Generic.List[string]]::new()
  foreach ($m in @(Get-LcmMountedBaselines -Drives $normalizedDrives -ExpectedVolumeLabel $ExpectedVolumeLabel)) {
    $known = Find-CatalogImageByIdentity -Identity $m.Identity
    $file = if ($null -ne $known) { [string]$known.ImageFileName } else { 'image unknown' }
    $mark = if ($null -ne $catalog.Pin -and [string]$catalog.Pin.Identity -eq $m.Identity) { ' [PINNED]' } else { '' }
    $state = Get-BaselineDateText -ImagePath $(if ($null -ne $known) { [string]$known.ImagePath } else { '' })
    $lines.Add(('  {0} {1}, {2}{3}' -f $m.Drive, $state, $file, $mark))
  }
  if ($lines.Count -eq 0) {
    $lines.Add('  (no baseline mounted)')
  }
  return ($lines -join "`n")
}

function Limit-CatalogToCurrent {
  # Operator 2026-12-12: the catalog states the current situation only (no log, no growth): image entries are kept
  # only for baselines mounted now and for the pinned one
  param([object[]]$Live = @())
  $keep = @(@($Live | ForEach-Object { [string]$_.Identity }) + @(if ($null -ne $catalog.Pin) { [string]$catalog.Pin.Identity }) | Where-Object { $_ })
  $catalog.Images = @($catalog.Images | Where-Object { [string]$_.Identity -in $keep })
}

if (@($catalog.Images).Count -eq 0) {
  # One-time seed: the image mounted by the previous design is known from its HKLM telemetry
  $telemetryDrive = [string](Get-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMdrive')
  $telemetryImage = [string](Get-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMImagePath')
  $seed = @($mounted | Where-Object { $_.Drive -eq $telemetryDrive -and -not [string]::IsNullOrWhiteSpace($_.Identity) }) | Select-Object -First 1
  if ($null -ne $seed -and -not [string]::IsNullOrWhiteSpace($telemetryImage) -and (Test-Path -LiteralPath $telemetryImage -PathType Leaf)) {
    Add-LcmBaselineImage -Catalog $catalog -ImagePath $telemetryImage -Identity $seed.Identity
    $adoptedDrive = $seed.Drive
    Write-BaselineLog -Level INFO -Message "Catalog seeded: '$telemetryImage' = identity $($seed.Identity) (mounted on $($seed.Drive) by the previous design)."
  }
}
if (Test-Path -LiteralPath 'HKCU:\Software\LCM\BcrBaselines') {
  # Retire the per-boot registry store of the first CRP-397 draft (replaced by the content identity)
  Remove-Item -LiteralPath 'HKCU:\Software\LCM\BcrBaselines' -Recurse -Force
}

$useLetter = ''
if (-not [string]::IsNullOrWhiteSpace($UseDrive)) {
  if (-not [string]::IsNullOrWhiteSpace($Drive) -or -not [string]::IsNullOrWhiteSpace($Image)) { throw '-UseDrive cannot be combined with -Drive or -Image.' }
  $useLetter = $UseDrive.TrimEnd(':').ToUpperInvariant()
  if (Test-LcmSandboxDrive -DriveLetter $useLetter) { throw "-UseDrive {useLetter}: holds an LCM sandbox (CRP-253); bcr does not use or dismount it." }
  if ($useLetter -notin $normalizedDrives) { throw "-UseDrive ${useLetter}: is not a candidate drive ($($normalizedDrives -join ', '))." }
  $catalog.Pin = $null
  Write-BaselineLog -Level INFO -Message "Baseline pin cleared by the operator (-UseDrive ${useLetter}:)."
}

if ($ListBaselines) {
  Write-Host "`n[BASELINES] Mounted BCR baselines (label '$ExpectedVolumeLabel'):" -ForegroundColor Cyan
  Write-Host (Format-BaselineList)
  if ($null -ne $catalog.Pin -and -not (@($mounted | Where-Object { $_.Identity -eq [string]$catalog.Pin.Identity }).Count)) {
    Write-Host "  Pin: $(Get-BaselineDateText -ImagePath ([string]$catalog.Pin.ImagePath)) (not mounted)" -ForegroundColor Yellow
  }
  $catalog.Mounts = @($mounted | ForEach-Object {
    $m = $_
    $prev = @($catalog.Mounts | Where-Object { [string]$_.Drive -eq $m.Drive -and [string]$_.Identity -eq $m.Identity }) | Select-Object -First 1
    $known = Find-CatalogImageByIdentity -Identity $m.Identity
    [pscustomobject]@{
      Drive = $m.Drive
      Identity = $m.Identity
      ImageFileName = if ($null -ne $known) { [string]$known.ImageFileName } else { '' }
      MountedBy = if ($m.Drive -eq $adoptedDrive) { 'LCM (adopted)' } elseif ($null -ne $prev) { [string]$prev.MountedBy } else { 'outside LCM' }
      SeenAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
    }
  })
  Limit-CatalogToCurrent -Live $mounted
  Save-LcmBaselineCatalog -Catalog $catalog -Path $catalogPath
  return
}

$target = $null
$selectedImage = $null
$pinAfterMount = $false
if (-not [string]::IsNullOrWhiteSpace($Drive)) {
  $wanted = $Drive.TrimEnd(':').ToUpperInvariant() + ':'
  $target = @($mounted | Where-Object { $_.Drive -eq $wanted -and -not [string]::IsNullOrWhiteSpace($_.Identity) }) | Select-Object -First 1
  if ($null -eq $target) {
    throw ("No BCR baseline with a readable identity is mounted on {0}. Mounted baselines:`n{1}" -f $wanted, (Format-BaselineList))
  }
  $known = Find-CatalogImageByIdentity -Identity $target.Identity
  $catalog.Pin = [pscustomobject]@{ Identity = $target.Identity; ImagePath = if ($null -ne $known) { [string]$known.ImagePath } else { '' }; PinnedAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') }
  Write-BaselineLog -Level INFO -Message "Baseline pinned by the operator on $($target.Drive) ($(Get-BaselineDateText -ImagePath ([string]$catalog.Pin.ImagePath)))."
} elseif (-not [string]::IsNullOrWhiteSpace($Image)) {
  $selectedImage = Resolve-BaselineImage -Selector $Image
  $knownIdentity = Find-CatalogIdentityByImage -Path $selectedImage.ImagePath
  if (-not [string]::IsNullOrWhiteSpace($knownIdentity) -and -not $NewBaseline) {
    $target = @($mounted | Where-Object { $_.Identity -eq $knownIdentity }) | Select-Object -First 1
  }
  $pinAfterMount = $true
} elseif ($null -ne $catalog.Pin) {
  $pinIdentity = [string]$catalog.Pin.Identity
  $target = @($mounted | Where-Object { $_.Identity -eq $pinIdentity }) | Select-Object -First 1
  if ($null -ne $target) {
    Write-BaselineLog -Level INFO -Message "Using the pinned baseline on $($target.Drive)."
  } else {
    # Operator Q2 A: a pinned baseline that is no longer mounted is mounted again when its image is known
    $pinImage = if (-not [string]::IsNullOrWhiteSpace([string]$catalog.Pin.ImagePath) -and (Test-Path -LiteralPath ([string]$catalog.Pin.ImagePath) -PathType Leaf)) { [string]$catalog.Pin.ImagePath } else { $k = Find-CatalogImageByIdentity -Identity $pinIdentity; if ($null -ne $k) { [string]$k.ImagePath } else { '' } }
    if (-not [string]::IsNullOrWhiteSpace($pinImage)) {
      Write-Host "`n[NOTICE] The pinned baseline is no longer mounted; mounting its image again: $(Split-Path $pinImage -Leaf)`n" -ForegroundColor Yellow
      Write-BaselineLog -Level WARN -Message "Pinned baseline not mounted; mounting '$pinImage' again."
      $selectedImage = Get-BaselineImageInfo -Path $pinImage
    } else {
      Write-Host "`n[NOTICE] The pinned baseline is no longer mounted and its image is unknown; the pin was cleared.`n" -ForegroundColor Yellow
      Write-BaselineLog -Level WARN -Message 'Pin cleared: not mounted, image unknown.'
      $catalog.Pin = $null
    }
  }
}
if ($null -eq $target -and $null -eq $selectedImage) {
  # Default: the image selected by backup date, newest first (disk evidence, BUG-402)
  if ($ForceNewBackup) {
    $selectedImage = Start-MacriumBackupAndWait
  } else {
    $newest = Get-MacriumBackupStatus -BackupDefinitionPath $BackupDefinitionPath -BackupDirectory $BackupDirectory -NotBefore ([datetime]::MinValue)
    $selectedImage = if ($newest.CompletedToday) { Get-BaselineImageInfo -Path $newest.LatestImage } else { $null }
    if ($StartBackupIfMissing -and ($null -eq $selectedImage -or $selectedImage.CompletionTime.Date -ne (Get-Date).Date)) {
      $selectedImage = Start-MacriumBackupAndWait -Automatic
    }
  }
  if ($null -eq $selectedImage) {
    if ($WhatIfPreference) { return }
    throw "No completed Macrium image was found in $BackupDirectory."
  }
  if ($selectedImage.CompletionTime.Date -ne (Get-Date).Date) {
    # RULE-REV-012: an older image is never used silently
    Write-Host "`n[NOTICE] The newest completed Macrium image is from $($selectedImage.CompletionTime.ToString('yyyy-MM-dd HH:mm:ss')), not from today: $(Split-Path $selectedImage.ImagePath -Leaf)`n" -ForegroundColor Yellow
    Write-BaselineLog -Level WARN -Message "Newest completed image is not from today: '$($selectedImage.ImagePath)'."
  }
  $knownIdentity = Find-CatalogIdentityByImage -Path $selectedImage.ImagePath
  if (-not [string]::IsNullOrWhiteSpace($knownIdentity) -and -not $NewBaseline) {
    $target = @($mounted | Where-Object { $_.Identity -eq $knownIdentity }) | Select-Object -First 1
  }
}

$mountDrives = $normalizedDrives
if ($useLetter) {
  # CRP-461: the newest backup file is reviewed on the named drive
  $wanted = $useLetter + ':'
  $mountDrives = @($useLetter)
  $newestIdentity = Find-CatalogIdentityByImage -Path $selectedImage.ImagePath
  $target = @($mounted | Where-Object { $_.Drive -eq $wanted -and $newestIdentity -and $_.Identity -eq $newestIdentity }) | Select-Object -First 1
  if ($null -eq $target -and @($mounted | Where-Object { $_.Drive -eq $wanted }).Count) {
    # RULE-REV-013: changes and review markers on the drive need the operator's yes
    $check = Test-LcmBaselineModifications -CandidateDrives @($useLetter) -ExpectedVolumeLabel $ExpectedVolumeLabel
    $discard = ''
    if ($check.HasModifications) {
      if (-not [Environment]::UserInteractive) { throw "[RULE-REV-013] $wanted holds $($check.TotalModifiedFiles) modified file(s); unmount it yourself or run bcr in an interactive console." }
      $choices = [System.Management.Automation.Host.ChoiceDescription[]]@('&Yes', '&No')
      if ($host.UI.PromptForChoice('RULE-REV-013', "$wanted holds $($check.TotalModifiedFiles) modified file(s) (review markers). Discard them and unmount?", $choices, 1) -ne 0) { return }
      $discard = ' -Force'
    }
    if ($WhatIfPreference) {
      Write-BaselineLog -Level INFO -Message "WhatIf: would unmount $wanted."
    } else {
      Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmDoClient.psm1') -Force
      $dismountTool = Join-Path $PSScriptRoot 'Dismount-MacriumCurrentBaseline.ps1'
      $dismount = "& pwsh -NoProfile -ExecutionPolicy Bypass -File '$dismountTool' -DriveLetter $useLetter -ExpectedVolumeLabel '$ExpectedVolumeLabel' -ConfirmDetach$discard"
      Write-BaselineLog -Level INFO -Message "Unmounting the older baseline on $wanted (-UseDrive)."
      try {
        $null = Invoke-LcmDaemonCommand -Command $dismount -Sync -Elevated -TimeoutSeconds $MountTimeoutSeconds
      } catch [System.Net.Http.HttpRequestException], [System.Threading.Tasks.TaskCanceledException] {
        Write-BaselineLog -Level WARN -Message "No answer from the unmount call ($($_.Exception.Message)); checking the drive."
      }
      if ($null -ne (Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$wanted'" -ErrorAction SilentlyContinue)) {
        throw "$wanted could not be unmounted."
      }
      $mounted = @($mounted | Where-Object { $_.Drive -ne $wanted })
    }
  }
}

$reviewIdentity = Resolve-BaselineReviewScope
$mountedNow = $false
$mountEvidence = $null
if ($null -eq $target) {
  $freeLetters = @($mountDrives | Where-Object { $null -eq (Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$_`:'" -ErrorAction SilentlyContinue) })
  if ($useLetter -and $freeLetters.Count -eq 0 -and -not $WhatIfPreference) {
    throw "Drive ${useLetter}: is in use by something that is not a BCR baseline."
  }
  if ($freeLetters.Count -eq 0) {
    throw ("All candidate drives ({0}) are in use; BCR does not dismount baselines (operator 2026-12-12). Mounted baselines:`n{1}`nDismount one you no longer need, then retry." -f (($normalizedDrives | ForEach-Object { "$_`:" }) -join ', '), (Format-BaselineList))
  }
  if ($WhatIfPreference) {
    Write-BaselineLog -Level INFO -Message "WhatIf: would mount '$($selectedImage.ImagePath)' on a free drive ($($freeLetters -join ', ')) and launch _LCM for '$reviewIdentity'."
    return [pscustomobject]@{
      ImagePath = $selectedImage.ImagePath
      CompletionTime = $selectedImage.CompletionTime
      PlannedMountDrive = "first free of $($freeLetters -join ', ')"
      ReviewScope = $reviewIdentity
      Launched = $false
    }
  }

  Close-MountedImageReview
  $receiptPath = Join-Path $env:TEMP ('{0}-{1}.json' -f $toolName, [guid]::NewGuid().ToString('N'))
  try {
    $pwshPath = (Get-Command pwsh -ErrorAction Stop).Source
    # CRP-343: the elevated mount runs only in the atom Invoke-MacriumMountWorker.ps1, dispatched through
    # the DO daemon by the admin tool Mount-MacriumLatestBaseline.ps1, started here as a child process
    # (non-admin tool -> admin tool -> elevated atom). This tool and Beyond Compare stay non-elevated.
    $mountTool = Join-Path $PSScriptRoot 'Mount-MacriumLatestBaseline.ps1'
    Write-BaselineLog -Level INFO -Message "Mounting '$($selectedImage.ImagePath)' through $mountTool (elevated atom Invoke-MacriumMountWorker.ps1)."
    & $pwshPath -NoProfile -ExecutionPolicy Bypass -File $mountTool -ConfirmMount -ImagePath $selectedImage.ImagePath -CandidateDrives ($mountDrives -join ';') -ExpectedVolumeLabel $ExpectedVolumeLabel -MountTimeoutSeconds $MountTimeoutSeconds -ReceiptPath $receiptPath | Out-Host  # BUG-402: child console output must not become this tool's return value
    $mountExit = $LASTEXITCODE
    if (-not (Test-Path -LiteralPath $receiptPath)) {
      throw "The Macrium mount atom exited with code $mountExit without a receipt."
    }
    $receipt = Get-Content -LiteralPath $receiptPath -Raw | ConvertFrom-Json
    if (-not $receipt.Succeeded) {
      throw "The elevated Macrium worker failed: $($receipt.Message)"
    }
  }
  finally {
    if (Test-Path -LiteralPath $receiptPath) {
      Remove-Item -LiteralPath $receiptPath -Force
    }
  }
  $newDrive = [string]$receipt.MountedDrive
  $newIdentity = Get-LcmBaselineIdentity -WorkspacePath "$newDrive\Git_Repositories"
  if ([string]::IsNullOrWhiteSpace($newIdentity)) {
    Write-BaselineLog -Level WARN -Message "The identity of the baseline mounted on $newDrive could not be read (no cm_activity.log entries)."
  } else {
    Add-LcmBaselineImage -Catalog $catalog -ImagePath $selectedImage.ImagePath -Identity $newIdentity
    $twin = @($mounted | Where-Object { $_.Identity -eq $newIdentity }) | Select-Object -First 1
    if ($null -ne $twin) {
      Write-Host "`n[NOTICE] The same baseline is also mounted on $($twin.Drive), mounted outside LCM; its image is now known.`n" -ForegroundColor Yellow
    }
  }
  $target = [pscustomobject]@{
    Drive = $newDrive
    DriveLetter = $newDrive.TrimEnd(':')
    WorkspacePath = "$newDrive\Git_Repositories"
    Identity = $newIdentity
  }
  $mountedNow = $true
  $mountEvidence = $receipt.MountEvidence
  Write-BaselineLog -Level INFO -Message "Mounted '$($selectedImage.ImagePath)' at $newDrive ($(Get-BaselineDateText -ImagePath $selectedImage.ImagePath)); other baselines kept mounted."
}
if ($pinAfterMount -and -not [string]::IsNullOrWhiteSpace($target.Identity)) {
  $catalog.Pin = [pscustomobject]@{ Identity = $target.Identity; ImagePath = [string]$selectedImage.ImagePath; PinnedAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss') }
  Write-BaselineLog -Level INFO -Message "Baseline pinned by the operator: '$($selectedImage.ImagePath)'."
}

$knownImage = Find-CatalogImageByIdentity -Identity $target.Identity
$targetImagePath = if ($null -ne $knownImage) { [string]$knownImage.ImagePath } elseif ($mountedNow) { [string]$selectedImage.ImagePath } else { '' }
$targetImageFile = if (-not [string]::IsNullOrWhiteSpace($targetImagePath)) { Split-Path $targetImagePath -Leaf } else { 'image unknown' }
$isPinned = ($null -ne $catalog.Pin -and [string]$catalog.Pin.Identity -eq $target.Identity -and -not [string]::IsNullOrWhiteSpace($target.Identity))

# Mounts seen at this run (informational); the drives decide, the catalog only remembers
$liveNow = @(Get-LcmMountedBaselines -Drives $normalizedDrives -ExpectedVolumeLabel $ExpectedVolumeLabel)
$catalog.Mounts = @($liveNow | ForEach-Object {
  $m = $_
  $prev = @($catalog.Mounts | Where-Object { [string]$_.Drive -eq $m.Drive -and [string]$_.Identity -eq $m.Identity }) | Select-Object -First 1
  $known = Find-CatalogImageByIdentity -Identity $m.Identity
  [pscustomobject]@{
    Drive = $m.Drive
    Identity = $m.Identity
    ImageFileName = if ($null -ne $known) { [string]$known.ImageFileName } else { '' }
    MountedBy = if ($mountedNow -and $m.Drive -eq $target.Drive) { 'LCM' } elseif ($m.Drive -eq $adoptedDrive) { 'LCM (adopted)' } elseif ($null -ne $prev) { [string]$prev.MountedBy } else { 'outside LCM' }
    SeenAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  }
})
Limit-CatalogToCurrent -Live $liveNow
Save-LcmBaselineCatalog -Catalog $catalog -Path $catalogPath

$verb = if ($mountedNow) { 'Mounted' } else { 'Using mounted' }
$pinText = if ($isPinned) { ' [PINNED]' } else { '' }
Write-Host "`n[BASELINE] $verb Macrium baseline ($($target.Drive))${pinText}: $(Get-BaselineDateText -ImagePath $targetImagePath), $targetImageFile" -ForegroundColor Green
if (-not [string]::IsNullOrWhiteSpace($targetImagePath)) {
  Write-Host "           Full Path: $targetImagePath`n" -ForegroundColor Green
}

# Notice when the live repositories were pushed after the backup in use (registry telemetry MRPushTimeStamp)
$mrPushTimestampStr = Get-LcmRegistryValue -KeyPath $LcmRootRegistryKey -Name 'MRPushTimeStamp'
$pushDate = [datetime]::MinValue
if ($targetImagePath -and (Test-Path -LiteralPath $targetImagePath) -and [datetime]::TryParse([string]$mrPushTimestampStr, [ref]$pushDate) -and $pushDate -gt (Get-Item -LiteralPath $targetImagePath).LastWriteTime) {
  Write-Host "`n[NOTICE] Live repositories were pushed at $mrPushTimestampStr, after the backup in use ($(Get-BaselineDateText -ImagePath $targetImagePath)).`n" -ForegroundColor Yellow
  Write-BaselineLog -Level INFO -Message "Pushed state ($mrPushTimestampStr) is newer than the backup in use."
}

$profileContract = $null
$launchedReviewWindow = $false
$reusedReviewWindow = $false
if (-not $NoLaunchReview) {
  if ([string]::IsNullOrWhiteSpace($bcomparePath)) {
    throw 'Beyond Compare 5 executable was not found.'
  }
  # Strict allocation gate: Verify the baseline drive and repository container are fully ready before launching BCR
  $baselineWorkspacePath = "$($target.Drive)\Git_Repositories"
  if (-not (Test-Path -LiteralPath $baselineWorkspacePath -PathType Container)) {
    throw "Mounted baseline at $($target.Drive) does not contain a verified Git_Repositories container. Aborting Beyond Compare launch to prevent review locks."
  }
  # RULE-REV-012 / CRP-346: refresh the own review window; launch only when none is reusable.
  $profileContract = Test-LcmBcrProfile -MountedDriveLetter $target.DriveLetter
  $windowResult = Open-LcmReviewWindow -BComparePath $bcomparePath -MountedDrive $target.Drive -Scope $reviewIdentity
  $launchedReviewWindow = [bool]$windowResult.Launched
  $reusedReviewWindow = [bool]$windowResult.Reused
}

# Telemetry (HKLM:\SOFTWARE\LCM\MacriumBaseline): MRM* = last mount by this tool, actM* = baseline in use
$imageInfo = if (-not [string]::IsNullOrWhiteSpace($targetImagePath)) { Get-BaselineImageInfo -Path $targetImagePath } else { $null }
if ($mountedNow) {
  if ($null -ne $imageInfo -and $null -ne $imageInfo.CompletionTime) {
    Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMTimeStamp' -Value ($imageInfo.CompletionTime.ToString('yyyy-MM-dd HH:mm:ss'))
  }
  Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMdrive' -Value $target.Drive
  Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMImagePath' -Value $targetImagePath
  Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'MRMImageLeaf' -Value $targetImageFile
}
Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'actMdrive' -Value $target.Drive
Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'actMImagePath' -Value $targetImagePath
Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'actMImageLeaf' -Value $targetImageFile
if ($null -ne $imageInfo -and $null -ne $imageInfo.CompletionTime) {
  Set-LcmRegistryValue -KeyPath $MacriumRegistryKey -Name 'ActMTimeStamp' -Value ($imageInfo.CompletionTime.ToString('yyyy-MM-dd HH:mm:ss'))
}

$windowDisposition = if ($reusedReviewWindow) { 'reused the existing _LCM review window' } elseif ($launchedReviewWindow) { 'opened one _LCM review window' } else { 'did not launch a review window' }
Write-BaselineLog -Level INFO -Message "Baseline $($target.Drive) ($(Get-BaselineDateText -ImagePath $targetImagePath), $targetImageFile, pinned=$isPinned) for '$reviewIdentity'; $windowDisposition."

[pscustomobject]@{
  ImagePath = $targetImagePath
  ImageFileName = $targetImageFile
  CompletionTime = if ($null -ne $imageInfo) { $imageInfo.CompletionTime } else { $null }
  BaselineIdentity = [string]$target.Identity
  MountedDrive = $target.Drive
  ReviewScope = $reviewIdentity
  Profile = $profileContract
  Launched = $launchedReviewWindow
  ReusedExistingReviewWindow = $reusedReviewWindow
  ReusedMountedBaseline = (-not $mountedNow)
  Pinned = $isPinned
  MountEvidence = $mountEvidence
}

# Superseded comments (CRP-397; preserved per RULE-DOC-009, their code was replaced by the identity/catalog selection above):
# 1. Resolve today's completed backup image upfront (RULE-REV-012)
# Verify baseline currency against today's backup
# BUG-348 item 6: evidence from the mounted image itself (its cm_activity.log against the live log) decides
# currency; the registry values MRMImagePath / MRMdrive are LCM telemetry only and prove nothing.
# Candidate is confirmed from today's backup
# Candidate is stale; newer image exists for today
# No completed backup found for today; reuse prior candidate as fallback with explicit notice
# Backfill MRMImagePath if absent
