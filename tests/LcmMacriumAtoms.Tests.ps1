<#
.SYNOPSIS
  Tests the LcmMacriumAtoms PowerShell module.
.DESCRIPTION
  Module: LcmMacriumAtoms.Tests
  Purpose: Verifies the exported automation atoms, candidate drive normalization,
  read-only baseline telemetry extraction, and backup status evaluations.
  Path: LCM_Inventory/tests/LcmMacriumAtoms.Tests.ps1
  Authors: Rolf, LCM_AI Engine, Claude
  Version: 10.8.3
  Date: 2026-12-14 18:17:27
.NOTES
  Part of CRP-308 verification suite; BUG-402 adds the disk-based completed-image cases; CRP-397 the identity and catalog cases.
#>

Describe 'LcmMacriumAtoms module' {
  BeforeAll {
    $script:wsRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    $script:modulePath = Join-Path $script:wsRoot 'LCM_Inventory\modules\LcmMacriumAtoms.psm1'
    Import-Module -Name $script:modulePath -Force
  }

  It 'exports all expected modular automation atoms' {
    $commands = @(Get-Command -Module LcmMacriumAtoms | Select-Object -ExpandProperty Name)
    $commands | Should -Contain 'ConvertTo-LcmCandidateDrives'
    $commands | Should -Contain 'Get-MacriumBaselineState'
    $commands | Should -Contain 'Get-MacriumBackupStatus'
    $commands | Should -Contain 'Start-MacriumBackup'
    $commands | Should -Contain 'Mount-MacriumBaseline'
    $commands | Should -Contain 'Dismount-MacriumBaseline'
  }

  It 'normalizes candidate drive letters from various inputs' {
    $fromArray = ConvertTo-LcmCandidateDrives -Drives @('f:', 'G', 'h:\', ' i ')
    $fromArray | Should -Be @('F', 'G', 'H', 'I')

    $fromString = ConvertTo-LcmCandidateDrives -Drives 'F;G;H;I'
    $fromString | Should -Be @('F', 'G', 'H', 'I')

    $fromComma = ConvertTo-LcmCandidateDrives -Drives 'F, G, H'
    $fromComma | Should -Be @('F', 'G', 'H')

    $defaultDrives = ConvertTo-LcmCandidateDrives
    $defaultDrives | Should -Be @('F', 'G', 'H', 'I')
  }

  It 'evaluates active baseline state and extracts physical mount details' {
    $state = Get-MacriumBaselineState -CandidateDrives @('F', 'G', 'H', 'I') -ExpectedVolumeLabel 'D4P3-WDB850-D'
    $state | Should -Not -BeNullOrEmpty
    $state.CandidateDrives | Should -Be @('F', 'G', 'H', 'I')

    if ($state.Plausible) {
      $state.MountedDrive | Should -Match '^[F-I]:$'
      $state.VolumeLabel | Should -Be 'D4P3-WDB850-D'
      $state.WorkspacePath | Should -Match '^[F-I]:\\Git_Repositories$'
      Test-Path -LiteralPath $state.WorkspacePath | Should -Be $true
    }
  }

  It 'evaluates backup status gracefully when directories are missing or populated' {
    $status = Get-MacriumBackupStatus -BackupDirectory 'Z:\NonExistentBackupDir_Test_12345'
    $status | Should -Not -BeNullOrEmpty
    $status.CompletedToday | Should -Be $false
    $status.LatestImage | Should -BeNullOrEmpty
  }

  It 'BUG-402: takes the newest image from disk and skips an image a writer still holds open' {
    $dir = Join-Path $TestDrive 'backups'
    New-Item -ItemType Directory -Path $dir | Out-Null
    $older = Join-Path $dir 'A-@B_Test-01-01.mrimgx'
    $newer = Join-Path $dir 'A-@B_Test-02-02.mrimgx'
    [IO.File]::WriteAllText($older, 'older')
    [IO.File]::WriteAllText($newer, 'newer')
    (Get-Item -LiteralPath $older).LastWriteTime = (Get-Date).Date.AddHours(1)
    (Get-Item -LiteralPath $newer).LastWriteTime = (Get-Date).Date.AddHours(2)

    $status = Get-MacriumBackupStatus -BackupDirectory $dir
    $status.CompletedToday | Should -Be $true
    $status.LatestImage | Should -Be $newer
    $status.InProgressImage | Should -BeNullOrEmpty

    $writer = [IO.File]::Open($newer, [IO.FileMode]::Open, [IO.FileAccess]::ReadWrite, [IO.FileShare]::Read)
    try {
      Test-MacriumImageInUse -ImagePath $newer | Should -Be $true
      $busy = Get-MacriumBackupStatus -BackupDirectory $dir
      $busy.LatestImage | Should -Be $older
      $busy.InProgressImage | Should -Be $newer
    } finally {
      $writer.Dispose()
    }
    Test-MacriumImageInUse -ImagePath $newer | Should -Be $false
  }

  It 'BUG-402: ignores images older than the cutoff' {
    $dir = Join-Path $TestDrive 'old'
    New-Item -ItemType Directory -Path $dir | Out-Null
    $img = Join-Path $dir 'A-@B_Test-03-03.mrimgx'
    [IO.File]::WriteAllText($img, 'x')
    (Get-Item -LiteralPath $img).LastWriteTime = (Get-Date).Date.AddDays(-1)
    (Get-MacriumBackupStatus -BackupDirectory $dir).CompletedToday | Should -Be $false
  }

  Context 'CRP-397 baseline identity and catalog' {
    BeforeAll {
      $script:ws = Join-Path $TestDrive 'Git_Repositories'
      New-Item -ItemType Directory -Path (Join-Path $script:ws 'LCM_Inventory\logs') -Force | Out-Null
      $script:catalogPath = Join-Path $TestDrive 'bcr_baselines.json'
    }

    It 'reads the reference volume label of D: live' {
      $label = Get-LcmReferenceVolumeLabel -Drive 'D'
      $label | Should -Be ([string](Get-CimInstance Win32_LogicalDisk -Filter "DeviceID='D:'").VolumeName)
    }

    It 'identifies a baseline by the last cm_activity.log entry inside it' {
      $log = Join-Path $script:ws 'LCM_Inventory\logs\cm_activity.log'
      [IO.File]::WriteAllText($log, "[2026-12-10 13:55:55] GOOD_NIGHT`n[2026-12-09 10:00:00] older`nnot a log line`n")
      Get-LcmBaselineIdentity -WorkspacePath $script:ws | Should -Be '2026-12-10 13:55:55'
    }

    It 'gives an empty identity when the log is missing' {
      Get-LcmBaselineIdentity -WorkspacePath (Join-Path $TestDrive 'nowhere') | Should -Be ''
    }

    It 'starts with an empty catalog and round-trips pin, mounts and images atomically' {
      $catalog = Read-LcmBaselineCatalog -Path $script:catalogPath
      @($catalog.Images).Count | Should -Be 0
      $catalog.Pin | Should -BeNullOrEmpty
      Add-LcmBaselineImage -Catalog $catalog -ImagePath 'B:\x\img-07-07.mrimgx' -Identity '2026-12-10 13:55:55'
      Add-LcmBaselineImage -Catalog $catalog -ImagePath 'B:\x\img-07-07.mrimgx' -Identity '2026-12-10 13:55:55'
      @($catalog.Images).Count | Should -Be 1
      $catalog.Pin = [pscustomobject]@{ Identity = '2026-12-10 13:55:55'; ImagePath = 'B:\x\img-07-07.mrimgx'; PinnedAt = '2026-12-12 20:00:00' }
      $catalog.Mounts = @([pscustomobject]@{ Drive = 'F:'; Identity = '2026-12-10 13:55:55'; ImageFileName = 'img-07-07.mrimgx'; MountedBy = 'LCM'; SeenAt = '2026-12-12 20:00:00' })
      Save-LcmBaselineCatalog -Catalog $catalog -Path $script:catalogPath
      Test-Path -LiteralPath "$($script:catalogPath).tmp" | Should -Be $false
      [IO.File]::ReadAllBytes($script:catalogPath)[0] | Should -Not -Be 0xEF
      $back = Read-LcmBaselineCatalog -Path $script:catalogPath
      $back.Pin.Identity | Should -Be '2026-12-10 13:55:55'
      @($back.Mounts)[0].Drive | Should -Be 'F:'
      @($back.Images)[0].ImageFileName | Should -Be 'img-07-07.mrimgx'
    }

    It 'lists the live mounted baselines with their identity' {
      $label = Get-LcmReferenceVolumeLabel -Drive 'D'
      foreach ($m in @(Get-LcmMountedBaselines -ExpectedVolumeLabel $label)) {
        $m.Drive | Should -Match '^[F-I]:$'
        $m.Identity | Should -Match '^\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2}$'
      }
    }
  }
  It 'exposes Start-MacriumDailyBackup.ps1 as a discrete decoupled backup atom with -Mount option' {
    $backupScriptPath = Join-Path $script:wsRoot 'LCM_Inventory\tools\Start-MacriumDailyBackup.ps1'
    Test-Path -LiteralPath $backupScriptPath | Should -Be $true

    $backupScript = Get-Content -LiteralPath $backupScriptPath -Raw -Encoding UTF8
    $backupScript | Should -Match '\[switch\]\$Mount'
    $backupScript | Should -Match '\[switch\]\$ForceNewBackup'
    $backupScript | Should -Match '\[string\]\$ReviewScope'
    $backupScript | Should -Match '\[switch\]\$NoLaunchReview'
    $backupScript | Should -Match 'MRMTimeStamp'
    $backupScript | Should -Match 'Mount-MacriumLatestBaseline\.ps1'

    # GoodMorning must be decoupled from backup creation (no -StartBackupIfMissing in GoodMorning)
    $morningScriptPath = Join-Path $script:wsRoot 'LCM_Inventory\tools\Invoke-LCM_GoodMorning.ps1'
    $morningScript = Get-Content -LiteralPath $morningScriptPath -Raw -Encoding UTF8
    $morningScript | Should -Not -Match '-StartBackupIfMissing'
  }
}

Describe 'Test-LcmReviewFolders' {
  BeforeAll {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmMacriumAtoms.psm1') -Force
    $script:live = 'D:\Git_Repositories'
    $script:base = 'G:\Git_Repositories'
  }
  It 'accepts the two trees and folders below them' {
    Test-LcmReviewFolders -Folders @($script:live, $script:base) -BaselineRoot $script:base -LiveRoot $script:live | Should -BeTrue
    Test-LcmReviewFolders -Folders @('D:\Git_Repositories\LCM_AI', 'g:\git_repositories\LCM_AI') -BaselineRoot $script:base -LiveRoot $script:live | Should -BeTrue
  }
  It 'rejects another baseline, one side only and unreadable folders' {
    Test-LcmReviewFolders -Folders @($script:live, 'F:\Git_Repositories') -BaselineRoot $script:base -LiveRoot $script:live | Should -BeFalse
    Test-LcmReviewFolders -Folders @($script:live) -BaselineRoot $script:base -LiveRoot $script:live | Should -BeFalse
    Test-LcmReviewFolders -Folders @() -BaselineRoot $script:base -LiveRoot $script:live | Should -BeFalse
  }
}

