# Module: tests/ToolAudience.Tests.ps1
# Purpose: audience assignment of the tool catalog (CRP-515).
Describe 'Resolve-LcmToolAudience' {
  BeforeAll {
    $script = Join-Path $PSScriptRoot '..\tools\Update-ToolCatalog.ps1'
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($script, [ref]$null, [ref]$null)
    $function = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'Resolve-LcmToolAudience' }, $true)
    . ([scriptblock]::Create($function.Extent.Text))
  }
  It 'assigns gate checks to TestSupport and keeps user checks and operator edits' {
    Resolve-LcmToolAudience -Audience 'Internal' -RelativePath 'LCM_Inventory\tools\Test-RepoReadiness.ps1' -FileName 'Test-RepoReadiness.ps1' -Role 'Utility' -OperatorEdit $false | Should -Be 'TestSupport'
    Resolve-LcmToolAudience -Audience 'Developer' -RelativePath 'HaSSD06\tools\Test-RepoReadiness.ps1' -FileName 'Test-RepoReadiness.ps1' -Role 'Utility' -OperatorEdit $false | Should -Be 'TestSupport'
    Resolve-LcmToolAudience -Audience 'User' -RelativePath 'LCM_Inventory\tools\Test-MacriumCurrentBaseline.ps1' -FileName 'Test-MacriumCurrentBaseline.ps1' -Role 'Diagnostics' -OperatorEdit $false | Should -Be 'User'
    Resolve-LcmToolAudience -Audience 'Developer' -RelativePath 'LCM_Inventory\tools\Test-Guardrail.ps1' -FileName 'Test-Guardrail.ps1' -Role 'Utility' -OperatorEdit $true | Should -Be 'Developer'
  }
}
