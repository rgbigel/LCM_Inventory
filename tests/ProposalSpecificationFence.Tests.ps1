# BUG-336 (2026-11-15, Rolf, Claude): looks up New-LCM_Proposal (New-WorkspaceProposal is its alias) and the CRP-334 template heading.
# CRP-398 T3 (2026-12-14, Rolf, Claude): the Specification text is the document template proposal-specification
# (docs/DataDesign-Proposals/blobs/templates/); a template file is plain Markdown, so the yaml fence is written as it is and
# the BUG-302 escape trap (a backtick in an expandable here-string) no longer exists. The tests check that the modules hold
# no scaffold here-string any more and that the template expands into an intact yaml block.
Describe 'New-WorkspaceProposal Specification template fences (BUG-302)' {
  BeforeAll {
    Import-Module -Name (Join-Path $PSScriptRoot '..\modules\ProposalCatalogData.psm1') -Force
    $script:moduleSources = @{}
    foreach ($name in @('ProposalManager', 'LcmAppCatalog')) {
      $script:moduleSources[$name] = Join-Path $PSScriptRoot "..\modules\$name.psm1"
    }
  }

  It 'finds the Specification template as a registered document template' {
    $template = Get-LcmDocumentTemplate -TemplateId 'proposal-specification'
    $template | Should -Match '(?m)^# Specification: \{\{Identity\}\}$'
  }

  It 'does not hold scaffold text in an expandable here-string (escape character)' {
    foreach ($name in $script:moduleSources.Keys) {
      $tokens = $null
      $errors = $null
      $null = [System.Management.Automation.Language.Parser]::ParseFile($script:moduleSources[$name], [ref]$tokens, [ref]$errors)
      @($tokens | Where-Object { $_.Kind -eq 'HereStringExpandable' }).Count | Should -Be 0 -Because "$name keeps its scaffold texts in document templates (CRP-398 T3)"
    }
  }

  It 'writes the yaml fence literally in the template' {
    $lines = (Get-LcmDocumentTemplate -TemplateId 'proposal-specification') -split "`n"
    ($lines -contains '```yaml') | Should -BeTrue
    ($lines | Where-Object { $_ -eq '```' }).Count | Should -BeGreaterOrEqual 1
  }

  It 'expands the template into an intact yaml block' {
    $values = @{
      Identity = 'CRP-999'; BundleRelPath = 'docs/Proposals/999_CRP-X'; SpecName = 'Specification CRP-999.md'; Title = 'X'
      RepoLeaf = 'LCM_Inventory'; Author = 'Rolf'; LcmVersion = '10.8.0'; Timestamp = '2026-12-14 12:00:00'
      OriginRepo = 'LCM_Inventory'; Priority = 5; AppId = 'None'; Details = 'Uses `code` and {{NotAPlaceholder}}.'
    }
    $expanded = Expand-LcmDocumentTemplate -TemplateId 'proposal-specification' -Values $values
    $lines = $expanded -split "`r?`n"
    ($lines -contains '```yaml') | Should -BeTrue
    ($lines | Where-Object { $_ -eq '```' }).Count | Should -BeGreaterOrEqual 1
    ($lines | Where-Object { $_ -match '^`[a-z]' }).Count | Should -Be 0
    # a value is inserted once and never scanned again
    $expanded | Should -Match ([regex]::Escape('Uses `code` and {{NotAPlaceholder}}.'))
    { Expand-LcmDocumentTemplate -TemplateId 'proposal-specification' -Values @{ Identity = 'CRP-999' } } | Should -Throw '*needs value(s) for*'
  }
}
