<#
.SYNOPSIS
  Modular automation atoms for Macrium Reflect baseline management.
.DESCRIPTION
  Module: LcmMacriumAtoms
  Purpose: Decomposes monolithic Macrium baseline operations into discrete, reusable
  automation atoms for inspection, status querying, backup launching, mounting, and dismounting.
  Path: LCM_Inventory/modules/LcmMacriumAtoms.psm1
  Authors: Rolf, LCM_AI Engine, Claude
  Version: 10.8.6
  Date: 2026-12-12 20:12:12
  Implementation Choices (BUG-402): Get-MacriumBackupStatus is the disk-based authority for today's completed
  image: the newest .mrimgx not older than the cutoff that no writer holds open (Test-MacriumImageInUse); an image
  still being written is reported as InProgressImage. Macrium HTML reports are not consulted.
  Implementation Choices (CRP-397, operator 2026-12-12): a baseline is identified solely by its content, the last
  entry of LCM_Inventory/logs/cm_activity.log inside the mounted image (Get-LcmBaselineIdentity), read live from the
  drive; mounts and unmounts outside LCM are therefore recognised. What LCM learns (image file -> identity, the pin,
  the mounts last seen) is kept in the JSON catalog LCM_Inventory/bcr_baselines.json (operator choice); it states the
  current situation only and never grows into a log; it never decides what is mounted. The only drive check is the volume label of D:.
.NOTES
  Caveats: Drive mounting and dismounting require administrative elevation and Session 1
  interactive desktop access when automated through Macrium UI Automation. Telemetry and
  read-only inspection atoms execute non-elevated.
#>

Set-StrictMode -Version Latest

function ConvertTo-LcmCandidateDrives {
  <#
  .SYNOPSIS
    Normalizes candidate drive letters from various input types.
  .DESCRIPTION
    Converts arrays, lists, or delimited strings of drive letters into a cleaned,
    uppercase array of drive letters without trailing colons.
  .PARAMETER Drives
    Input drive collection or delimited string (semicolon or comma).
  .NOTES
    Part of LcmMacriumAtoms.
  #>
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Input drive letters or delimited string')]
    [object]$Drives
  )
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

function Get-MacriumBaselineState {
  <#
  .SYNOPSIS
    Fast, read-only inspection of Macrium BCR baseline telemetry and physical drive mounts.
  .DESCRIPTION
    Inspects registry keys in HKLM:\SOFTWARE\LCM\MacriumBaseline (and HKLM:\SOFTWARE\LCM),
    queries candidate drives for the expected volume label, verifies the Git_Repositories
    container, and extracts snapshot timestamps from ACTIVE_CONTEXT.md and cm_activity.log.
  .PARAMETER CandidateDrives
    Candidate drive letters to evaluate for mounted baseline partition (Default: F, G, H, I).
  .PARAMETER ExpectedVolumeLabel
    Expected volume label of the mounted baseline image (Default: D4P3-WDB850-D).
  .NOTES
    Zero administrative elevation required. Safe to call unconditionally in GoodMorning.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Candidate drive letters to evaluate')]
    [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

    [Parameter(Mandatory = $false, HelpMessage = 'Expected volume label')]
    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D'
  )

  $normalizedDrives = ConvertTo-LcmCandidateDrives -Drives $CandidateDrives

  # Registry telemetry inspection
  $regBaseKey = 'HKLM:\SOFTWARE\LCM\MacriumBaseline'
  $regLcmKey = 'HKLM:\SOFTWARE\LCM'

  $mrmTimeStamp = ''
  $mrmDrive = ''
  $mrmImagePath = ''
  $mrmImageLeaf = ''
  $actMTimeStamp = ''
  $actMDrive = ''
  $actMImagePath = ''
  $actMImageLeaf = ''
  $mrPushTimeStamp = ''

  if (Test-Path -LiteralPath $regBaseKey) {
    try {
      $props = Get-ItemProperty -Path $regBaseKey -ErrorAction SilentlyContinue
      if ($null -ne $props) {
        if ($props.PSObject.Properties['MRMTimeStamp']) { $mrmTimeStamp = [string]$props.MRMTimeStamp }
        if ($props.PSObject.Properties['MRMdrive']) { $mrmDrive = [string]$props.MRMdrive }
        if ($props.PSObject.Properties['MRMImagePath']) { $mrmImagePath = [string]$props.MRMImagePath }
        if ($props.PSObject.Properties['MRMImageLeaf']) { $mrmImageLeaf = [string]$props.MRMImageLeaf }
        if ($props.PSObject.Properties['ActMTimeStamp']) { $actMTimeStamp = [string]$props.ActMTimeStamp }
        if ($props.PSObject.Properties['actMdrive']) { $actMDrive = [string]$props.actMdrive }
        if ($props.PSObject.Properties['actMImagePath']) { $actMImagePath = [string]$props.actMImagePath }
        if ($props.PSObject.Properties['actMImageLeaf']) { $actMImageLeaf = [string]$props.actMImageLeaf }
      }
    } catch { }
  }

  if (Test-Path -LiteralPath $regLcmKey) {
    try {
      $propsLcm = Get-ItemProperty -Path $regLcmKey -ErrorAction SilentlyContinue
      if ($null -ne $propsLcm) {
        if ([string]::IsNullOrWhiteSpace($mrmTimeStamp) -and $propsLcm.PSObject.Properties['MRMTimeStamp']) {
          $mrmTimeStamp = [string]$propsLcm.MRMTimeStamp
        }
        if ([string]::IsNullOrWhiteSpace($mrmDrive) -and $propsLcm.PSObject.Properties['MRMdrive']) {
          $mrmDrive = [string]$propsLcm.MRMdrive
        }
        if ([string]::IsNullOrWhiteSpace($mrmImagePath) -and $propsLcm.PSObject.Properties['MRMImagePath']) {
          $mrmImagePath = [string]$propsLcm.MRMImagePath
        }
        if ([string]::IsNullOrWhiteSpace($mrmImageLeaf) -and $propsLcm.PSObject.Properties['MRMImageLeaf']) {
          $mrmImageLeaf = [string]$propsLcm.MRMImageLeaf
        }
        if ($propsLcm.PSObject.Properties['MRPushTimeStamp']) {
          $mrPushTimeStamp = [string]$propsLcm.MRPushTimeStamp
        }
      }
    } catch { }
  }

  # Physical mount probe
  $mountedCandidates = [System.Collections.Generic.List[PSCustomObject]]::new()
  foreach ($letter in $normalizedDrives) {
    $disk = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$letter`:'" -ErrorAction SilentlyContinue
    if ($null -eq $disk -or $disk.DriveType -ne 3 -or $disk.VolumeName -ne $ExpectedVolumeLabel) {
      continue
    }

    $workspacePath = "$letter`:\Git_Repositories"
    $contextPath = Join-Path $workspacePath 'LCM_AI\.agents\ACTIVE_CONTEXT.md'
    $activityPath = Join-Path $workspacePath 'LCM_Inventory\logs\cm_activity.log'
    $savedAt = ''
    if (Test-Path -LiteralPath $contextPath -PathType Leaf) {
      try {
        $context = Get-Content -LiteralPath $contextPath -Raw -Encoding utf8
        $savedMatch = [regex]::Match($context, '(?m)^Saved:\s*(.+)$')
        if ($savedMatch.Success) {
          $savedAt = $savedMatch.Groups[1].Value.Trim()
        }
      } catch { }
    }

    $goodNight = $false
    if (Test-Path -LiteralPath $activityPath -PathType Leaf) {
      try {
        $goodNight = [bool](Select-String -LiteralPath $activityPath -Pattern '\[GOOD_NIGHT\].*SAVE_ALL_AND_GOOD_NIGHT' -Quiet)
      } catch { }
    }

    $mountedCandidates.Add([pscustomobject]@{
      MountedDrive = "$letter`:"
      VolumeLabel = $disk.VolumeName
      WorkspacePath = $workspacePath
      Plausible = (Test-Path -LiteralPath $workspacePath -PathType Container)
      SnapshotSavedAt = $savedAt
      GoodNightObserved = $goodNight
    })
  }

  $primaryMount = if ($mountedCandidates.Count -gt 0) { $mountedCandidates[0] } else { $null }

  return [pscustomobject]@{
    Plausible = ($null -ne $primaryMount -and $primaryMount.Plausible)
    MountedDrive = if ($null -ne $primaryMount) { $primaryMount.MountedDrive } else { '' }
    VolumeLabel = if ($null -ne $primaryMount) { $primaryMount.VolumeLabel } else { '' }
    WorkspacePath = if ($null -ne $primaryMount) { $primaryMount.WorkspacePath } else { '' }
    SnapshotSavedAt = if ($null -ne $primaryMount) { $primaryMount.SnapshotSavedAt } else { '' }
    GoodNightObserved = if ($null -ne $primaryMount) { $primaryMount.GoodNightObserved } else { $false }
    RegistryMRMTimeStamp = $mrmTimeStamp
    RegistryMRMdrive = $mrmDrive
    RegistryMRMImagePath = $mrmImagePath
    RegistryMRMImageLeaf = $mrmImageLeaf
    RegistryActMTimeStamp = $actMTimeStamp
    RegistryActMdrive = $actMDrive
    RegistryActMImagePath = $actMImagePath
    RegistryActMImageLeaf = $actMImageLeaf
    ImagePath = if (-not [string]::IsNullOrWhiteSpace($actMImagePath)) { $actMImagePath } elseif (-not [string]::IsNullOrWhiteSpace($mrmImagePath)) { $mrmImagePath } else { '' }
    ImageFileName = if (-not [string]::IsNullOrWhiteSpace($actMImageLeaf)) { $actMImageLeaf } elseif (-not [string]::IsNullOrWhiteSpace($mrmImageLeaf)) { $mrmImageLeaf } else { '' }
    RegistryMRPushTimeStamp = $mrPushTimeStamp
    CandidateDrives = @($normalizedDrives)
    CandidateCount = $mountedCandidates.Count
  }
}

function Test-MacriumImageInUse {
  <#
  .SYNOPSIS
    Tests whether a Macrium image file is still held open for writing (backup running).
  .PARAMETER ImagePath
    Full path of the .mrimgx file.
  .NOTES
    Part of LcmMacriumAtoms (BUG-402). Opening with FileShare.Read fails while a writer has the file open.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true, HelpMessage = 'Full path of the .mrimgx file')]
    [string]$ImagePath
  )
  try {
    $stream = [System.IO.File]::Open($ImagePath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::Read)
    $stream.Dispose()
    return $false
  } catch [System.IO.IOException] {
    return $true
  }
}

function Get-MacriumBackupStatus {
  <#
  .SYNOPSIS
    Evaluates completed Macrium backup images and active backup process status.
  .DESCRIPTION
    Scans the designated backup directory for completed .mrimgx image files matching
    the backup definition timestamp requirements, and checks if Macrium Reflect is running.
  .PARAMETER BackupDefinitionPath
    Path to the Macrium backup definition XML file.
  .PARAMETER BackupDirectory
    Directory containing .mrimgx backup images.
  .PARAMETER NotBefore
    Cutoff timestamp; images completed prior to this time are ignored (Default: today at 00:00:00).
  .NOTES
    Part of LcmMacriumAtoms.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Path to backup definition XML')]
    [string]$BackupDefinitionPath = 'D:\OneDrive\Documents\Reflect\@B_D4P3+4-WDB850-AD.xml',

    [Parameter(Mandatory = $false, HelpMessage = 'Directory containing .mrimgx images')]
    [string]$BackupDirectory = 'B:\Backups\D4P3+4-WDB850-AD',

    [Parameter(Mandatory = $false, HelpMessage = 'Earliest allowable image completion time')]
    [datetime]$NotBefore = (Get-Date).Date
  )

  $reflectRunning = $false
  try {
    $procs = @(Get-Process -Name 'Reflect' -ErrorAction SilentlyContinue)
    $reflectRunning = ($procs.Count -gt 0)
  } catch { }

  $latestImage = $null
  $latestTime = $null
  $inProgressImage = $null

  if (Test-Path -LiteralPath $BackupDirectory -PathType Container) {
    try {
      $images = @(Get-ChildItem -LiteralPath $BackupDirectory -Filter '*.mrimgx' -File -ErrorAction SilentlyContinue |
        Where-Object { $_.LastWriteTime -ge $NotBefore } |
        Sort-Object -Property LastWriteTime -Descending)

      # BUG-402: an image a writer still holds open is not completed; the newest closed image is the result
      foreach ($image in $images) {
        if (Test-MacriumImageInUse -ImagePath $image.FullName) {
          if ($null -eq $inProgressImage) { $inProgressImage = $image.FullName }
          continue
        }
        $latestImage = $image.FullName
        $latestTime = $image.LastWriteTime
        break
      }
    } catch { }
  }

  return [pscustomobject]@{
    CompletedToday = ($null -ne $latestImage)
    LatestImage = $latestImage
    CompletionTime = $latestTime
    InProgressImage = $inProgressImage
    ActiveBackupRunning = $reflectRunning
  }
}

function Start-MacriumBackup {
  <#
  .SYNOPSIS
    Initiates Macrium Reflect backup execution using the configured definition.
  .DESCRIPTION
    Launches Reflect.exe with the specified XML definition in automated mode.
  .PARAMETER BackupDefinitionPath
    Path to the Macrium Reflect backup definition XML file.
  .PARAMETER ReflectPath
    Path to Reflect.exe executable.
  .PARAMETER Wait
    Whether to wait synchronously for Reflect execution to finish.
  .NOTES
    Part of LcmMacriumAtoms.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Path to Macrium backup definition XML')]
    [string]$BackupDefinitionPath = 'D:\OneDrive\Documents\Reflect\@B_D4P3+4-WDB850-AD.xml',

    [Parameter(Mandatory = $false, HelpMessage = 'Path to Reflect.exe')]
    [string]$ReflectPath = 'C:\Program Files\Macrium\Reflect\Reflect.exe',

    [Parameter(Mandatory = $false, HelpMessage = 'Waits for process termination')]
    [switch]$Wait
  )

  if (-not (Test-Path -LiteralPath $ReflectPath -PathType Leaf)) {
    throw "Macrium Reflect executable was not found: $ReflectPath"
  }
  if (-not (Test-Path -LiteralPath $BackupDefinitionPath -PathType Leaf)) {
    throw "Macrium backup definition XML was not found: $BackupDefinitionPath"
  }

  $proc = Start-Process -FilePath $ReflectPath -ArgumentList @('-e', '-w', $BackupDefinitionPath) -PassThru
  if ($Wait) {
    $proc.WaitForExit()
  }
  return $proc
}

function Mount-MacriumBaseline {
  <#
  .SYNOPSIS
    Mounts a completed Macrium Reflect image partition at an available candidate drive.
  .DESCRIPTION
    Delegates elevated image mounting to Invoke-MacriumDailyBcrBaseline.ps1 with worker parameters.
  .PARAMETER ImagePath
    Full path to the .mrimgx image to mount.
  .PARAMETER CandidateDrives
    Candidate drive letters to evaluate for mounting.
  .PARAMETER ExpectedVolumeLabel
    Expected volume label for the mounted baseline partition.
  .PARAMETER MountTimeoutSeconds
    Maximum timeout in seconds for mounting dialog completion.
  .PARAMETER ToolScriptPath
    Path to Invoke-MacriumDailyBcrBaseline.ps1.
  .NOTES
    Part of LcmMacriumAtoms.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true, HelpMessage = 'Path to .mrimgx image to mount')]
    [string]$ImagePath,

    [Parameter(Mandatory = $false, HelpMessage = 'Candidate drive letters')]
    [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

    [Parameter(Mandatory = $false, HelpMessage = 'Expected volume label')]
    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D',

    [Parameter(Mandatory = $false, HelpMessage = 'Mount timeout in seconds')]
    [int]$MountTimeoutSeconds = 120,

    [Parameter(Mandatory = $false, HelpMessage = 'Path to Invoke-MacriumDailyBcrBaseline.ps1')]
    [string]$ToolScriptPath = ''
  )

  if ([string]::IsNullOrWhiteSpace($ToolScriptPath)) {
    $inventoryRoot = Split-Path $PSScriptRoot -Parent
    $ToolScriptPath = Join-Path $inventoryRoot 'tools\Invoke-MacriumDailyBcrBaseline.ps1'
  }

  if (-not (Test-Path -LiteralPath $ToolScriptPath -PathType Leaf)) {
    throw "Macrium daily baseline tool was not found at '$ToolScriptPath'."
  }

  & $ToolScriptPath -ImagePath $ImagePath -CandidateDrives $CandidateDrives -ExpectedVolumeLabel $ExpectedVolumeLabel -MountTimeoutSeconds $MountTimeoutSeconds -NewBaseline -Confirm:$false
}

function Dismount-MacriumBaseline {
  <#
  .SYNOPSIS
    Detaches Macrium baseline partitions mounted within candidate drive letters.
  .DESCRIPTION
    Invokes Reflect.exe -d across candidate drives matching ExpectedVolumeLabel, or
    delegates to Dismount-MacriumCurrentBaseline.ps1.
  .PARAMETER CandidateDrives
    Candidate drive letters to check and dismount.
  .PARAMETER ExpectedVolumeLabel
    Expected volume label of mounted partition.
  .PARAMETER DetachTimeoutSeconds
    Timeout in seconds for unmount operations.
  .PARAMETER ToolScriptPath
    Path to Dismount-MacriumCurrentBaseline.ps1.
  .NOTES
    Part of LcmMacriumAtoms.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Candidate drive letters to dismount')]
    [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

    [Parameter(Mandatory = $false, HelpMessage = 'Expected volume label')]
    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D',

    [Parameter(Mandatory = $false, HelpMessage = 'Detach timeout in seconds')]
    [int]$DetachTimeoutSeconds = 120,

    [Parameter(Mandatory = $false, HelpMessage = 'Path to Dismount-MacriumCurrentBaseline.ps1')]
    [string]$ToolScriptPath = ''
  )

  if ([string]::IsNullOrWhiteSpace($ToolScriptPath)) {
    $inventoryRoot = Split-Path $PSScriptRoot -Parent
    $ToolScriptPath = Join-Path $inventoryRoot 'tools\Dismount-MacriumCurrentBaseline.ps1'
  }

  if (Test-Path -LiteralPath $ToolScriptPath -PathType Leaf) {
    & $ToolScriptPath -ExpectedVolumeLabel $ExpectedVolumeLabel -DetachTimeoutSeconds $DetachTimeoutSeconds -ConfirmDetach
  } else {
    $normalized = ConvertTo-LcmCandidateDrives -Drives $CandidateDrives
    $reflectPath = 'C:\Program Files\Macrium\Reflect\Reflect.exe'
    foreach ($letter in $normalized) {
      if (Test-LcmSandboxDrive -DriveLetter $letter) { continue }
      $disk = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$letter`:'" -ErrorAction SilentlyContinue
      if ($null -ne $disk -and $disk.DriveType -eq 3 -and $disk.VolumeName -eq $ExpectedVolumeLabel) {
        if (Test-Path -LiteralPath $reflectPath -PathType Leaf) {
          Start-Process -FilePath $reflectPath -ArgumentList @("$letter`:", '-u') -Wait | Out-Null
        }
      }
    }
  }
}

function Test-LcmBaselineModifications {
  <#
  .SYNOPSIS
    Detects modifications, untracked files, and review markers on the mounted baseline drive.
  .DESCRIPTION
    Scans child repositories on the mounted baseline volume using git status --porcelain.
    Returns a PSObject with HasModifications ($true/$false), TotalModifiedFiles, and ModifiedRepositories.
    Part of LcmMacriumAtoms (RULE-REV-013).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $false, HelpMessage = 'Candidate drive letters to inspect')]
    [object]$CandidateDrives = @('F', 'G', 'H', 'I'),

    [Parameter(Mandatory = $false, HelpMessage = 'Expected volume label for Macrium baseline')]
    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D'
  )

  $normalized = ConvertTo-LcmCandidateDrives -Drives $CandidateDrives
  $results = @()
  $totalModCount = 0

  foreach ($letter in $normalized) {
    $driveRoot = "$letter`:"
    $disk = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$driveRoot'" -ErrorAction SilentlyContinue
    if ($null -eq $disk -or $disk.DriveType -ne 3) { continue }
    if (-not [string]::IsNullOrWhiteSpace($ExpectedVolumeLabel) -and $disk.VolumeName -ne $ExpectedVolumeLabel) { continue }

    $reposBase = Join-Path $driveRoot 'Git_Repositories'
    $repoDirs = if (Test-Path -LiteralPath $reposBase -PathType Container) {
      Get-ChildItem -LiteralPath $reposBase -Directory | Where-Object { Test-Path (Join-Path $_.FullName '.git') }
    } else {
      Get-ChildItem -LiteralPath $driveRoot -Directory | Where-Object { Test-Path (Join-Path $_.FullName '.git') }
    }

    foreach ($rd in $repoDirs) {
      $gitStatus = @(& git -C $rd.FullName status --porcelain 2>$null)
      if ($LASTEXITCODE -eq 0 -and $gitStatus.Count -gt 0) {
        $nonEmpty = @($gitStatus | Where-Object { -not [string]::IsNullOrWhiteSpace($_) })
        if ($nonEmpty.Count -gt 0) {
          $totalModCount += $nonEmpty.Count
          $results += [PSCustomObject]@{
            DriveLetter    = $letter
            RepositoryName = $rd.Name
            RepositoryPath = $rd.FullName
            ModifiedFiles  = $nonEmpty
            Count          = $nonEmpty.Count
          }
        }
      }
    }
  }

  return [PSCustomObject]@{
    HasModifications     = ($totalModCount -gt 0)
    TotalModifiedFiles   = $totalModCount
    ModifiedRepositories = $results
  }
}

# --- Shared baseline discovery helpers (moved from Invoke-MacriumDailyBcrBaseline.ps1, CRP-343) ---
function Test-LcmSandboxDrive {
  <#
  .SYNOPSIS
    True when a drive holds an LCM sandbox (CRP-253): bcr neither uses nor dismounts it.
  .PARAMETER DriveLetter
    Drive letter, with or without colon.
  .PARAMETER RootPath
    Folder to look in instead of <drive>:\Git_Repositories.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$DriveLetter,

    [string]$RootPath = ''
  )
  if ([string]::IsNullOrWhiteSpace($RootPath)) { $RootPath = '{0}:\Git_Repositories' -f $DriveLetter.TrimEnd(':', '\') }
  return [System.IO.File]::Exists([System.IO.Path]::Combine($RootPath, 'sandbox-state.json'))
}

function Find-MountedMacriumBaselineCandidates {
  param(
    [string[]]$Drives = @('F', 'G', 'H', 'I'),

    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D'
  )
  $candidates = [System.Collections.Generic.List[PSCustomObject]]::new()
  foreach ($letter in $Drives) {
    $disk = Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='$letter`:'" -ErrorAction SilentlyContinue
    if ($null -eq $disk -or $disk.DriveType -ne 3 -or $disk.VolumeName -ne $ExpectedVolumeLabel) {
      continue
    }
    $workspacePath = "$letter`:\Git_Repositories"
    if (-not (Test-Path -LiteralPath $workspacePath -PathType Container)) {
      continue
    }
    # CRP-253: a sandbox drive is no review baseline.
    if (Test-LcmSandboxDrive -DriveLetter $letter) {
      continue
    }
    $newestLogTime = $null
    $newestLogStr = ''
    $internalLogDir = Join-Path $workspacePath 'LCM_Inventory\data\logs\lcm-internal'
    if (Test-Path -LiteralPath $internalLogDir -PathType Container) {
      $logFiles = @(Get-ChildItem -LiteralPath $internalLogDir -Filter '*.log' -File -ErrorAction SilentlyContinue |
        Sort-Object LastWriteTime -Descending)
      if ($logFiles.Count -gt 0) {
        $newestLogTime = $logFiles[0].LastWriteTime
        $newestLogStr = $newestLogTime.ToString('yyyy-MM-dd HH:mm:ss')
      }
    }
    $candidates.Add([pscustomobject]@{
      DriveLetter = $letter
      MountedDrive = "$letter`:"
      WorkspacePath = $workspacePath
      NewestLogTimestamp = $newestLogStr
      NewestLogDate = $newestLogTime
    })
  }
  return @($candidates)
}

function Find-MountedMacriumBaseline {
  param(
    [string[]]$Drives = @('F', 'G', 'H', 'I'),
    [string[]]$ExcludeDrives = @(),

    [string]$ExpectedVolumeLabel = 'D4P3-WDB850-D'
  )
  $all = @(Find-MountedMacriumBaselineCandidates -Drives $Drives -ExpectedVolumeLabel $ExpectedVolumeLabel)
  $filtered = @($all | Where-Object { $_.MountedDrive -notin $ExcludeDrives -and "$($_.DriveLetter):" -notin $ExcludeDrives })
  if ($filtered.Count -gt 0) {
    $sorted = @($filtered | Sort-Object { if ($null -ne $_.NewestLogDate) { $_.NewestLogDate } else { [datetime]::MinValue } } -Descending)
    return $sorted[0]
  }
  return $null
}

function Get-MountedBaselineEvidence {
  param(
    [Parameter(Mandatory)]
    [PSCustomObject]$MountedBaseline,

    [string[]]$DetachedDrives = @()
  )

  $contextPath = Join-Path $MountedBaseline.WorkspacePath 'LCM_AI\.agents\ACTIVE_CONTEXT.md'
  $activityPath = Join-Path $MountedBaseline.WorkspacePath 'LCM_Inventory\logs\cm_activity.log'
  $savedAt = ''
  $goodNightObserved = $false

  if (Test-Path -LiteralPath $contextPath -PathType Leaf) {
    $context = Get-Content -LiteralPath $contextPath -Raw -Encoding utf8
    if (-not [string]::IsNullOrWhiteSpace($context)) {
      $savedMatch = [regex]::Match($context, '(?m)^Saved:\s*(.+)$')
      if ($savedMatch.Success) {
        $savedAt = $savedMatch.Groups[1].Value.Trim()
      }
    }
  }

  if (Test-Path -LiteralPath $activityPath -PathType Leaf) {
    $goodNightObserved = Select-String -LiteralPath $activityPath -Pattern '\[GOOD_NIGHT\].*SAVE_ALL_AND_GOOD_NIGHT' -Quiet
  }

  return [pscustomobject]@{
    DetachedDrives = @($DetachedDrives)
    ReappearedDrive = $MountedBaseline.MountedDrive
    WorkspacePath = $MountedBaseline.WorkspacePath
    SnapshotSavedAt = $savedAt
    GoodNightObserved = $goodNightObserved
  }
}

function Get-LcmActivityLogTimes {
  # BUG-348 item 6: timestamps of the append-only cm_activity.log entries ('[yyyy-MM-dd HH:mm:ss] ...').
  param(
    [Parameter(Mandatory)]
    [string]$LogPath
  )
  $times = [System.Collections.Generic.List[datetime]]::new()
  if (-not (Test-Path -LiteralPath $LogPath -PathType Leaf)) {
    return @()
  }
  $stream = [System.IO.FileStream]::new($LogPath, [System.IO.FileMode]::Open, [System.IO.FileAccess]::Read, [System.IO.FileShare]::ReadWrite)
  try {
    $reader = [System.IO.StreamReader]::new($stream, [System.Text.Encoding]::UTF8)
    while ($null -ne ($line = $reader.ReadLine())) {
      $match = [regex]::Match($line, '^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]')
      if ($match.Success) {
        $times.Add([datetime]::ParseExact($match.Groups[1].Value, 'yyyy-MM-dd HH:mm:ss', [System.Globalization.CultureInfo]::InvariantCulture))
      }
    }
  } finally {
    $stream.Dispose()
  }
  return @($times)
}

function Test-MountedBaselineCurrency {
  # BUG-348 item 6: proves from the mounted image itself that it holds the workspace state of the completed backup.
  # The mounted cm_activity.log ends at entry Tm; the live log is append-only, so the image is current when the live
  # log has no entry after Tm up to the backup completion (minus GraceMinutes for entries written while the backup ran).
  param(
    [Parameter(Mandatory)]
    [PSCustomObject]$MountedBaseline,

    [Parameter(Mandatory)]
    [string]$LiveWorkspacePath,

    [Parameter(Mandatory)]
    [datetime]$CompletionTime,

    [int]$GraceMinutes = 15
  )
  $mountedTimes = @(Get-LcmActivityLogTimes -LogPath (Join-Path $MountedBaseline.WorkspacePath 'LCM_Inventory\logs\cm_activity.log'))
  if ($mountedTimes.Count -eq 0) {
    return [pscustomobject]@{ IsCurrent = $false; MountedLastEntry = $null; MissingEntries = -1 }
  }
  $mountedLast = ($mountedTimes | Measure-Object -Maximum).Maximum
  $limit = $CompletionTime.AddMinutes(-$GraceMinutes)
  $liveTimes = @(Get-LcmActivityLogTimes -LogPath (Join-Path $LiveWorkspacePath 'LCM_Inventory\logs\cm_activity.log'))
  $missing = @($liveTimes | Where-Object { $_ -gt $mountedLast -and $_ -le $limit }).Count
  return [pscustomobject]@{
    IsCurrent = ($missing -eq 0 -and $mountedLast -le $CompletionTime)
    MountedLastEntry = $mountedLast
    MissingEntries = $missing
  }
}

# --- BCR baseline identity and catalog (CRP-397) ---
$script:LcmBaselineCatalogPath = Join-Path (Split-Path $PSScriptRoot -Parent) 'bcr_baselines.json'

function Get-LcmReferenceVolumeLabel {
  # CRP-397: the only drive check is "volume label equals that of D:" (read live, never hard-coded)
  [CmdletBinding()]
  param(
    [string]$Drive = 'D'
  )
  $letter = $Drive.TrimEnd(':').ToUpperInvariant()
  $disk = Get-CimInstance -ClassName Win32_LogicalDisk -Filter "DeviceID='$letter`:'" -ErrorAction SilentlyContinue
  if ($null -eq $disk -or [string]::IsNullOrWhiteSpace([string]$disk.VolumeName)) {
    throw "The volume label of ${letter}: could not be read."
  }
  return [string]$disk.VolumeName
}

function Get-LcmBaselineIdentity {
  <#
  .SYNOPSIS
    Baseline identity (CRP-397): timestamp of the last cm_activity.log entry inside a workspace ('' when unreadable).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$WorkspacePath
  )
  $times = @(Get-LcmActivityLogTimes -LogPath (Join-Path $WorkspacePath 'LCM_Inventory\logs\cm_activity.log'))
  if ($times.Count -eq 0) {
    return ''
  }
  return ($times | Measure-Object -Maximum).Maximum.ToString('yyyy-MM-dd HH:mm:ss')
}

function Get-LcmMountedBaselines {
  <#
  .SYNOPSIS
    Live list of mounted baselines (CRP-397): every candidate drive with the expected label and a Git_Repositories
    folder, with the identity read from the drive itself (whoever mounted it).
  #>
  [CmdletBinding()]
  param(
    [string[]]$Drives = @('F', 'G', 'H', 'I'),

    [Parameter(Mandatory = $true)]
    [string]$ExpectedVolumeLabel
  )
  $result = [System.Collections.Generic.List[pscustomobject]]::new()
  foreach ($c in @(Find-MountedMacriumBaselineCandidates -Drives $Drives -ExpectedVolumeLabel $ExpectedVolumeLabel)) {
    $result.Add([pscustomobject]@{
      Drive = $c.MountedDrive
      DriveLetter = $c.DriveLetter
      WorkspacePath = $c.WorkspacePath
      Identity = Get-LcmBaselineIdentity -WorkspacePath $c.WorkspacePath
    })
  }
  return @($result)
}

function Read-LcmBaselineCatalog {
  <#
  .SYNOPSIS
    Reads the BCR baseline catalog (CRP-397); a missing file gives an empty catalog.
  #>
  [CmdletBinding()]
  param(
    [string]$Path = $script:LcmBaselineCatalogPath
  )
  $catalog = [pscustomobject]@{
    _comment = 'BCR baseline catalog (CRP-397). Identity = last cm_activity.log entry inside a baseline image, only the key that recognises a mounted image, never its date (CRP-461). Current situation only, no history: Pin = the baseline chosen by the operator (bcr -Drive / -Image) until bcr -UseDrive; Mounts = baselines mounted at the last BCR run; Images = image file -> identity for those mounted baselines and the pinned one. Written by tools/Invoke-MacriumDailyBcrBaseline.ps1; the drives decide, this file only remembers.'
    Images = @()
    Pin = $null
    Mounts = @()
    UpdatedAt = ''
  }
  if (Test-Path -LiteralPath $Path -PathType Leaf) {
    $stored = Get-Content -LiteralPath $Path -Raw -Encoding utf8 | ConvertFrom-Json
    if ($stored.PSObject.Properties['Images']) { $catalog.Images = @($stored.Images) }
    if ($stored.PSObject.Properties['Pin']) { $catalog.Pin = $stored.Pin }
    if ($stored.PSObject.Properties['Mounts']) { $catalog.Mounts = @($stored.Mounts) }
    if ($stored.PSObject.Properties['UpdatedAt']) { $catalog.UpdatedAt = [string]$stored.UpdatedAt }
  }
  return $catalog
}

function Save-LcmBaselineCatalog {
  <#
  .SYNOPSIS
    Writes the BCR baseline catalog atomically (.tmp + move, RULE-PS-017), UTF-8 without BOM.
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [pscustomobject]$Catalog,

    [string]$Path = $script:LcmBaselineCatalogPath
  )
  $Catalog.UpdatedAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  $ordered = [ordered]@{
    _comment = $Catalog._comment
    UpdatedAt = $Catalog.UpdatedAt
    Pin = $Catalog.Pin
    Mounts = @($Catalog.Mounts)
    Images = @($Catalog.Images | Sort-Object { [string]$_.Identity } -Descending)
  }
  $json = ($ordered | ConvertTo-Json -Depth 6) -replace "`r`n", "`n"
  $tmp = "$Path.tmp"
  [System.IO.File]::WriteAllText($tmp, $json + "`n", [System.Text.UTF8Encoding]::new($false))
  [System.IO.File]::Move($tmp, $Path, $true)
}

function Add-LcmBaselineImage {
  <#
  .SYNOPSIS
    Records the fact "image file -> identity" in the catalog (learned when LCM mounted the image).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [pscustomobject]$Catalog,

    [Parameter(Mandatory = $true)]
    [string]$ImagePath,

    [Parameter(Mandatory = $true)]
    [string]$Identity
  )
  $others = @($Catalog.Images | Where-Object { [string]$_.ImagePath -ne $ImagePath })
  $Catalog.Images = @($others) + @([pscustomobject]@{
    ImageFileName = Split-Path $ImagePath -Leaf
    ImagePath = $ImagePath
    Identity = $Identity
    LearnedAt = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
  })
}
function Get-LcmWindowFolderPaths {
  <#
  .SYNOPSIS
    Drive paths shown in the visible path boxes of a window (read only, WM_GETTEXT).
  #>
  param([Parameter(Mandatory = $true)] [IntPtr]$Handle)
  if (-not ('Lcm.WindowText' -as [type])) {
    $members = @'
public delegate bool EnumProc(System.IntPtr h, System.IntPtr l);
[DllImport("user32.dll")] public static extern bool EnumChildWindows(System.IntPtr h, EnumProc f, System.IntPtr l);
[DllImport("user32.dll")] public static extern bool IsWindowVisible(System.IntPtr h);
[DllImport("user32.dll", CharSet = CharSet.Unicode)]
public static extern System.IntPtr SendMessage(System.IntPtr h, uint m, System.IntPtr w, System.Text.StringBuilder l);
'@
    Add-Type -Namespace Lcm -Name WindowText -MemberDefinition $members
  }
  $children = [System.Collections.Generic.List[IntPtr]]::new()
  $null = [Lcm.WindowText]::EnumChildWindows($Handle, { param($child, $state) $children.Add($child); $true }, [IntPtr]::Zero)
  $paths = @(foreach ($child in $children) {
      if (-not [Lcm.WindowText]::IsWindowVisible($child)) { continue }
      $buffer = [System.Text.StringBuilder]::new(1024)
      $null = [Lcm.WindowText]::SendMessage($child, 0x000D, [IntPtr]1023, $buffer)
      $text = $buffer.ToString()
      if ($text -match '^[A-Za-z]:\\') { $text }
    })
  return @($paths | Select-Object -Unique)
}

function Test-LcmReviewFolders {
  <#
  .SYNOPSIS
    True when the shown folders are the two compare trees of a review: both present, nothing outside them.
  #>
  param(
    [string[]]$Folders = @(),
    [Parameter(Mandatory = $true)] [string]$BaselineRoot,
    [Parameter(Mandatory = $true)] [string]$LiveRoot
  )
  $roots = @($BaselineRoot.TrimEnd('\'), $LiveRoot.TrimEnd('\'))
  $seen = @{}
  foreach ($folder in @($Folders)) {
    $path = $folder.TrimEnd('\')
    $root = @($roots | Where-Object { $path -eq $_ -or $path.StartsWith($_ + '\', [System.StringComparison]::OrdinalIgnoreCase) })
    if ($root.Count -eq 0) { return $false }
    $seen[$root[0]] = $true
  }
  return ($seen.Count -eq 2)
}

Export-ModuleMember -Function @(
  'Get-LcmWindowFolderPaths',
  'Test-LcmReviewFolders',
  'Get-LcmReferenceVolumeLabel',
  'Get-LcmBaselineIdentity',
  'Get-LcmMountedBaselines',
  'Read-LcmBaselineCatalog',
  'Save-LcmBaselineCatalog',
  'Add-LcmBaselineImage',
  'Test-LcmSandboxDrive',
  'Find-MountedMacriumBaselineCandidates',
  'Find-MountedMacriumBaseline',
  'Get-MountedBaselineEvidence',
  'Get-LcmActivityLogTimes',
  'Test-MountedBaselineCurrency',
  'ConvertTo-LcmCandidateDrives',
  'Get-MacriumBaselineState',
  'Get-MacriumBackupStatus',
  'Test-MacriumImageInUse',
  'Start-MacriumBackup',
  'Mount-MacriumBaseline',
  'Dismount-MacriumBaseline',
  'Test-LcmBaselineModifications'
)
