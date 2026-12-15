# =====================================================================
# RuleHealth.Tests.ps1 - Pester Tests for LCM Rule Health & Diagnostics
# =====================================================================

Describe 'LCM Rule Health Diagnostics & Repair Engine' {
    BeforeAll {
        $script:diagTool = Join-Path $PSScriptRoot '..\tools\Test-LCMRuleHealth.ps1'
        $script:repairTool = Join-Path $PSScriptRoot '..\tools\Repair-LCMRules.ps1'
    }

    Context 'Diagnostic Engine' {
        It 'Executes Test-LCMRuleHealth and returns structured results' {
            $results = & $script:diagTool -WorkspaceRoot ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
            @($results).Count | Should -BeGreaterThan 0
        }

        It 'Validates that LCM_Inventory has a valid rule link' {
            $results = & $script:diagTool -TargetRepository 'LCM_Inventory' -WorkspaceRoot ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
            $wi = @($results | Where-Object { $_.Repository -eq 'LCM_Inventory' })
            $wi.Count | Should -Be 1
            $wi[0].LinkState | Should -Be 'Link Valid'  # CRP-408: column JunctionState renamed
        }
    }

    Context 'Repair Engine Simulation' {
        It 'Executes Repair-LCMRules in DryRun mode without errors' {
            { & $script:repairTool -TargetRepository 'BootEntryManager' -DryRun -WorkspaceRoot ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))) } | Should -Not -Throw
        }
    }
}
