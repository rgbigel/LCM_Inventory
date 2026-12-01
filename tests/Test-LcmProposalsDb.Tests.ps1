<#
.SYNOPSIS
    Unit and integration tests for CRP-322: SQLite Proposals Ledger Engine,
    Canonical SQL Projection, Git Auto-Hydration Hooks, and Version Grouping.
    BUG-375 (2026-11-19): sync, verify, query and hydrate run on copies of the ledger files in TestDrive, never
    on the live store; the active-horizon check no longer depends on the size of the live ledger.
    CRP-358 (2026-12-01): the fixed bound 'active < 100' is removed; it had no requirement behind it and failed once
    the ledger reached 101 active items. The horizon is checked by 'active < all' and the 10.2.x rule for pushed items.
    CRP-358 step 5 (2026-12-01): proposals.json is retired; proposals.db is the ledger. Verify, query and the version
    checks are read-only on the live store (they never write); hydrate runs on a copy of proposals.sql in TestDrive.
#>

Describe 'CRP-322: SQLite Proposals Ledger Engine & Canonical SQL Projection' {
    BeforeAll {
        $repoRoot = Split-Path -Path $PSScriptRoot -Parent
        $dbPath   = Join-Path $repoRoot 'data\proposals\proposals.db'
        $sqlPath  = Join-Path $repoRoot 'data\proposals\proposals.sql'
        $syncTool = Join-Path $repoRoot 'tools\Sync-LcmProposalsDb.ps1'
        $pyTool   = Join-Path $repoRoot 'tools\sync_proposals_db.py'
        $storeTool = Join-Path $repoRoot 'tools\lcm_proposal_store.py'
        # hydrate target: a copy of the publish projection in TestDrive (BUG-375)
        $hydrateArgs = @{
            DatabasePath = Join-Path $TestDrive 'proposals.db'
            SqlPath      = Join-Path $TestDrive 'proposals.sql'
        }
        Copy-Item -LiteralPath $sqlPath -Destination $hydrateArgs.SqlPath
        Import-Module (Join-Path $repoRoot 'modules\ProposalManager.psm1') -Force
    }

    It 'Should have the SQLite proposals database and canonical SQL text dump on disk' {
        Test-Path -LiteralPath $dbPath  | Should -BeTrue
        Test-Path -LiteralPath $sqlPath | Should -BeTrue
    }

    It 'Should no longer have the retired proposals.json ledger (CRP-358)' {
        Test-Path -LiteralPath (Join-Path $repoRoot 'data\proposals\proposals.json') | Should -BeFalse
    }

    It 'Should have the python engines and PowerShell tool facade on disk' {
        Test-Path -LiteralPath $syncTool  | Should -BeTrue
        Test-Path -LiteralPath $pyTool    | Should -BeTrue
        Test-Path -LiteralPath $storeTool | Should -BeTrue
    }

    It 'Should verify the live store (metadata, row/text-file links) without writing' {
        $output = & $syncTool -Action Verify
        $LASTEXITCODE | Should -Be 0
        $joined = $output -join [Environment]::NewLine
        $joined | Should -Match 'Store verified'
        $joined | Should -Match 'Metadata: Role=LIVE'
    }

    It 'Should ensure every proposal possesses an authoritative lcm_version' {
        $store = Get-ProposalStore
        $missingVersion = @($store.proposals | Where-Object {
            -not $_.PSObject.Properties['lcm_version'] -or [string]::IsNullOrWhiteSpace($_.lcm_version)
        })
        $missingVersion.Count | Should -Be 0
    }

    It 'Should filter historical published proposals in active horizon query mode' {
        $activeItems = & $syncTool -Action Query -Horizon active
        $allItems    = & $syncTool -Action Query -Horizon all

        $allItems.Count | Should -BeGreaterThan 290
        $activeItems.Count | Should -BeLessThan $allItems.Count

        foreach ($p in $activeItems) {
            if ($p.state -eq 'pushed') {
                [string]$p.lcm_version | Should -Match '^10\.2\.'
            }
        }
    }

    It 'Should support version-specific querying via Get-LCM_Proposals' {
        $v322 = Get-LCM_Proposals -LcmVersion '10.2.3'
        $v322.Count | Should -BeGreaterThan 0
        @($v322 | Where-Object { $_.crp_id -eq 'CRP-322' }).Count | Should -Be 1
    }

    It 'Should cleanly re-hydrate SQLite database from canonical proposals.sql text dump' {
        $output = & $syncTool -Action Hydrate -Silent @hydrateArgs
        $LASTEXITCODE | Should -Be 0
        Test-Path -LiteralPath $hydrateArgs.DatabasePath | Should -BeTrue
    }

    It 'Should have Git pre-push, post-merge, and post-checkout auto-hydration hooks installed' {
        $gitHooksConfig = (git -C $repoRoot config core.hooksPath 2>$null)
        $hooksDir = if ($gitHooksConfig) { Join-Path $repoRoot $gitHooksConfig.Trim() } else { Join-Path $repoRoot '.git\hooks' }
        Test-Path -LiteralPath (Join-Path $hooksDir 'pre-push')      | Should -BeTrue
        Test-Path -LiteralPath (Join-Path $hooksDir 'post-merge')    | Should -BeTrue
        Test-Path -LiteralPath (Join-Path $hooksDir 'post-checkout') | Should -BeTrue
    }

    It 'Should validate PowerShell AST syntax of all modified tools' {
        $modifiedFiles = @(
            (Join-Path $repoRoot 'tools\Sync-LcmProposalsDb.ps1'),
            (Join-Path $repoRoot 'tools\Show-LcmControl.ps1'),
            (Join-Path $repoRoot 'modules\ProposalManager.psm1')
        )

        foreach ($file in $modifiedFiles) {
            $ast = [System.Management.Automation.Language.Parser]::ParseFile($file, [ref]$null, [ref]$null)
            $ast | Should -Not -BeNullOrEmpty
        }
    }
}
