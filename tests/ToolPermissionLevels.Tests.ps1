<#
.SYNOPSIS
    Pester tests for tools.admin yes/no and the permitted elevated actions (CRP-427).
.DESCRIPTION
    Module: tests/ToolPermissionLevels.Tests.ps1
    Purpose: ConvertTo-LcmAdminLevel (generator, extracted by AST) and admin_level (sync script) map to 1 / 0; the
             policy export checks unlisted and not eligible callers against a fixture tools.db; the own-elevation
             check of the launchers; the live catalog carries yes/no and the Macrium BCR lists.
    Path: LCM_Inventory/tests/ToolPermissionLevels.Tests.ps1
    Authors: Rolf, Claude
    Version: 11.0.0
    Date: 2026-12-29 18:45:17
    Implementation Choices (CRP-366): Python runs on the registered interpreter (Get-LcmRuntimePath, RULE-PY-010).
#>

Describe 'Tool elevation permission (CRP-427)' {
  BeforeAll {
    $script:root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
    $gen = Join-Path $script:root 'tools\Update-ToolCatalog.ps1'
    $ast = [System.Management.Automation.Language.Parser]::ParseFile($gen, [ref]$null, [ref]$null)
    $fn = $ast.Find({ param($n) $n -is [System.Management.Automation.Language.FunctionDefinitionAst] -and $n.Name -eq 'ConvertTo-LcmAdminLevel' }, $true)
    . ([scriptblock]::Create($fn.Extent.Text))
  }

  It 'maps values to yes (1) or no (0) in the generator' {
    ConvertTo-LcmAdminLevel $true | Should -Be 1
    ConvertTo-LcmAdminLevel 1 | Should -Be 1
    foreach ($v in $false, 0, 2, 3, $null, 'x') { ConvertTo-LcmAdminLevel $v | Should -Be 0 }
  }

  It 'maps values to yes or no in the sync script' {
    $code = "import importlib.util,sys; s=importlib.util.spec_from_file_location('s', r'$($script:root)\tools\sync_tool_catalog_db.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print([m.admin_level(v) for v in (True, False, 1, '1', 2, 3, None)])"
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    (& (Get-LcmRuntimePath -Key 'python') -c $code) | Should -Be '[1, 0, 1, 1, 0, 0, 0]'
  }

  It 'elevates a launcher only for an eligible tool that lists its own action' {
    Import-Module -Name (Join-Path $script:root 'modules\LcmToolCatalog.psm1') -Force
    function New-Tool($admin, $atoms) { [pscustomobject]@{ Name = 'A-B.ps1'; ShortName = 'ab'; Admin = $admin; AllowedAtoms = $atoms } }
    Test-LcmToolOwnElevation -Tool (New-Tool 1 @('a-b')) | Should -BeTrue
    Test-LcmToolOwnElevation -Tool (New-Tool 1 $null) | Should -BeTrue
    Test-LcmToolOwnElevation -Tool (New-Tool 1 @('other')) | Should -BeFalse
    Test-LcmToolOwnElevation -Tool (New-Tool 0 @('a-b')) | Should -BeFalse
  }

  It 'reports unpermitted atoms and calls' {
    $db = Join-Path $TestDrive 'tools.db'
    $ws = Join-Path $TestDrive 'ws'
    $null = New-Item -ItemType Directory -Path (Join-Path $ws 'T') -Force
    Set-Content -LiteralPath (Join-Path $ws 'T\Controlled.ps1') -Value "& `"`$PSScriptRoot\Atom.ps1`"`n& `"`$PSScriptRoot\Other.ps1`""
    Set-Content -LiteralPath (Join-Path $ws 'T\Granted.ps1') -Value "& `"`$PSScriptRoot\Atom.ps1`""
    $py = @"
import sqlite3
c = sqlite3.connect(r'$db')
c.execute('create table tools (relative_path text, admin integer, name text)')
c.execute('create table tool_intents (intent_key text, executable text, script text, parameters text, elevated integer)')
c.execute('create table tool_atom_permissions (tool_relative_path text, intent_key text)')
c.executemany('insert into tools values (?,?,?)', [('T\\Atom.ps1', 1, 'Atom'), ('T\\Other.ps1', 1, 'Other'), ('T\\Controlled.ps1', 1, 'Controlled'), ('T\\Granted.ps1', 0, 'Granted')])
c.executemany('insert into tool_intents values (?,?,?,?,?)', [('atom', 'pwsh', 'T/Atom.ps1', '', 1), ('other', 'pwsh', 'T/Other.ps1', '', 1)])
c.execute("insert into tool_atom_permissions values ('T\\Controlled.ps1', 'atom')")
c.commit()
"@
    $py | python -
    $code = "import importlib.util,json; s=importlib.util.spec_from_file_location('p', r'$($script:root)\tools\Export-LcmElevationPolicy.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); c=importlib.util.spec_from_file_location('c', r'$($script:root)\tools\Test-LcmElevationConsistency.py'); x=importlib.util.module_from_spec(c); c.loader.exec_module(x); x.export.GIT_ROOT=r'$ws'; a,t=m.load(r'$db'); print(json.dumps(sorted((v['kind'], v.get('tool',''), v['atom']) for v in x.check(a,t))))"
    Import-Module -Name (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmRuntimeAtoms.psm1')
    $kinds = (& (Get-LcmRuntimePath -Key 'python') -c $code) | ConvertFrom-Json
    $flat = @($kinds | ForEach-Object { $_ -join '|' })
    $flat | Should -Contain 'elevated-atom-without-permission||T/Other.ps1'
    $flat | Should -Contain 'eligible-tool-invokes-unlisted-atom|T\Controlled.ps1|T/Other.ps1'
    $flat | Should -Contain 'non-eligible-tool-invokes-elevated-atom|T\Granted.ps1|T/Atom.ps1'
    $flat | Should -Not -Contain 'eligible-tool-invokes-unlisted-atom|T\Controlled.ps1|T/Atom.ps1'
  }

  It 'carries yes/no and the Macrium BCR lists in the live catalog' {
    Import-Module -Name (Join-Path $script:root 'modules\LcmToolCatalog.psm1') -Force  # CRP-358: tools.db
    $catalog = @(Get-LcmToolStoreDocument -Store catalog)
    $daily = @($catalog | Where-Object Name -eq 'Invoke-MacriumDailyBcrBaseline.ps1')[0]
    $daily.Admin | Should -Be 1
    @($daily.AllowedAtoms | Sort-Object) | Should -Be @('dismount-macriumcurrentbaseline', 'invoke-macriummountworker', 'set-lcmmachineregistry')  # CRP-461
    @(@($catalog | Where-Object Name -eq 'Mount-MacriumLatestBaseline.ps1')[0].AllowedAtoms | Sort-Object) | Should -Be @('invoke-macriummountworker', 'set-lcmmachineregistry')
    @($catalog | Where-Object { "$($_.Admin)" -notin '0', '1' }).Count | Should -Be 0
  }
}
