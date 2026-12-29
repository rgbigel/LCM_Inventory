Describe 'Macrium baseline atomic tools' {
  BeforeAll {
    $repositoryRoot = Split-Path $PSScriptRoot -Parent
    $testTool = Get-Content -LiteralPath (Join-Path $repositoryRoot 'tools\Test-MacriumCurrentBaseline.ps1') -Raw -Encoding UTF8
    $dismountTool = Get-Content -LiteralPath (Join-Path $repositoryRoot 'tools\Dismount-MacriumCurrentBaseline.ps1') -Raw -Encoding UTF8
    $mountTool = Get-Content -LiteralPath (Join-Path $repositoryRoot 'tools\Mount-MacriumLatestBaseline.ps1') -Raw -Encoding UTF8
  }

  It 'keeps the current-baseline plausibility test read-only and evidence-focused' {
    $testTool | Should -Match ([regex]::Escape("@('F', 'G', 'H', 'I')"))
    $testTool | Should -Match ([regex]::Escape('SnapshotSavedAt'))
    $testTool | Should -Match ([regex]::Escape('GoodNightObserved'))
    $testTool | Should -Not -Match 'Reflect\.exe'
  }

  It 'requires confirmation for bounded baseline detachment' {
    $dismountTool | Should -Match ([regex]::Escape('[switch]$ConfirmDetach'))
    $dismountTool | Should -Match ([regex]::Escape("Detaching a writable Macrium baseline requires explicit -ConfirmDetach."))
    $dismountTool | Should -Match ([regex]::Escape('$detachExitCode = if (Test-Path variable:global:LASTEXITCODE)'))
    $dismountTool | Should -Match ([regex]::Escape("@('F', 'G', 'H', 'I')"))
  }

  It 'requires confirmation and delegates latest-image mounting to the canonical tool' {
    $mountTool | Should -Match ([regex]::Escape('[switch]$ConfirmMount'))
    $mountTool | Should -Match ([regex]::Escape("Mounting a writable Macrium baseline requires explicit -ConfirmMount."))
    $mountTool | Should -Match ([regex]::Escape('Invoke-MacriumDailyBcrBaseline.ps1'))
    # CRP-477: the canonical tool has no -WhatIf, so a -WhatIf run ends before it is called
    $mountTool | Should -Match ([regex]::Escape('WhatIf: would run {0} to mount the latest baseline.'))
  }

  It 'inspects and returns ImagePath and ImageFileName in baseline telemetry (CRP-328)' {
    $atomsModule = Get-Content -LiteralPath (Join-Path $repositoryRoot 'modules\LcmMacriumAtoms.psm1') -Raw -Encoding UTF8
    $atomsModule | Should -Match 'MRMImagePath'
    $atomsModule | Should -Match 'MRMImageLeaf'
    $atomsModule | Should -Match 'ImagePath\s*='
    $atomsModule | Should -Match 'ImageFileName\s*='
  }
}
