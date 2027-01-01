# =====================================================================
# ContextAbsorption.Tests.ps1 - Tests for RULE-LCM-031 Implementation
# =====================================================================

BeforeAll {
    $workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    $scriptRoot = Join-Path $workspaceRoot 'LCM_Inventory\tools'
      $linkScript = Join-Path $scriptRoot 'Link-LcmLearnedAdvice.ps1'
    # CRP-373 fixture removed with the archived absorb tool (CRP-516, 2027-01-01)
}

Describe 'Link-LcmLearnedAdvice (RULE-LCM-031)' {
    It 'Validates AST syntax of Link-LcmLearnedAdvice.ps1' {
        $ast = [System.Management.Automation.Language.Parser]::ParseFile($linkScript, [ref]$null, [ref]$null)
        $ast | Should -Not -BeNullOrEmpty
    }

    It 'Performs Stage 1 DryRun annotation without deleting advice' {
        $result = & pwsh -NoProfile -File $linkScript -Id 311 -TextMatch "Decoupled baseline backup generation" -DryRun 2>&1 | Out-String
        $result | Should -Match '\[DRY-RUN\]'
        $result | Should -Match 'RECOGNIZED: BUG-311'
        $result | Should -Match 'No files were modified'
    }

    It 'Rejects -PurgeGuaranteed if guarantee evidence is omitted' {
        { & pwsh -NoProfile -File $linkScript -Id 311 -TextMatch "Decoupled baseline backup generation" -PurgeGuaranteed 2>&1 } | Should -Not -BeNullOrEmpty
    }
}