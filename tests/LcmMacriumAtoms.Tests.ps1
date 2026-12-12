<#
.SYNOPSIS
  Tests the LcmMacriumAtoms PowerShell module.
.DESCRIPTION
  Module: LcmMacriumAtoms.Tests
  Purpose: Verifies the exported automation atoms, candidate drive normalization,
  read-only baseline telemetry extraction, and backup status evaluations.
  Path: LCM_Inventory/tests/LcmMacriumAtoms.Tests.ps1
  Authors: Rolf, LCM_AI Engine, Claude
  Version: 10.2.1
  Date: 2026-12-12 18:11:23
.NOTES
  Part of CRP-308 verification suite; BUG-402 adds the disk-based completed-image cases.
#>

Describe 'LcmMacriumAtoms module' {
  BeforeAll {
    $script:wsRoot = 'D:\Git_Repositories'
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

