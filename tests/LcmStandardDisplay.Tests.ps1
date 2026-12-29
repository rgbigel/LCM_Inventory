<#
Module: LcmStandardDisplay.Tests
Purpose: Verify HTTP launch arguments, daemon readiness and explicit failure behavior.
Path: tests/LcmStandardDisplay.Tests.ps1
Authors: Rolf, Copilot
Version: 11.0.0
Date: 2026-12-29 18:45:17
  Implementation Choices (BUG-364): the desktop fast path is asserted at the daemon /open call (mocked), not at Start-Process.
#>
BeforeAll {
  $fixture = Join-Path $TestDrive 'display-opener'
  $null = New-Item -ItemType Directory -Path (Join-Path $fixture 'modules'), (Join-Path $fixture 'tools')
  $source = Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmStandardDisplay.psm1'
  $module = Join-Path $fixture 'modules\LcmStandardDisplayFixture.psm1'
  Copy-Item -LiteralPath $source -Destination $module
  @'
function Start-LcmDaemon { param([int]$Port) [IO.File]::WriteAllText((Join-Path $PSScriptRoot 'daemon-started.txt'), "$Port") }
function Open-LcmDesktopTarget { param($Target, $Arguments, [switch]$Pane) [IO.File]::WriteAllText((Join-Path $PSScriptRoot 'opened.txt'), "$Target|$Arguments") }
function Get-LcmDaemonHeaders { param([int]$Port) @{} }  # CRP-452: the opener sends the daemon key
Export-ModuleMember -Function Start-LcmDaemon, Open-LcmDesktopTarget, Get-LcmDaemonHeaders
'@ | Set-Content -LiteralPath (Join-Path $fixture 'modules\LcmDoClient.psm1')
  Import-Module -Name $module -Force
}

AfterAll {
  Remove-Module -Name LcmStandardDisplayFixture -ErrorAction SilentlyContinue
}

Describe 'Standard Display HTTP opener' {
  BeforeEach {
    Mock Invoke-WebRequest -ModuleName LcmStandardDisplayFixture {
      [pscustomobject]@{ StatusCode = 200; Headers = @{ 'Content-Type' = 'text/html; charset=utf-8' }; Content = '' }
    }
    Mock Invoke-RestMethod -ModuleName LcmStandardDisplayFixture {
      param($Uri)
      if ($Uri -like '*/ping') { return [pscustomobject]@{ standardDisplays = 1 } }
      [pscustomobject]@{ state = 'Current'; error = '' }
    }
  }

  It 'opens only HTTP and encodes launch filters without changing the renderer command' {
    Open-LcmStandardDisplay -DisplayId tools -Parameters @{ Filter = 'a& b'; Audience = 'Dev' }
    $opened = Get-Content -LiteralPath (Join-Path $fixture 'modules\opened.txt') -Raw
    $opened | Should -Be 'http://127.0.0.1:9876/tools?Audience=Dev&Filter=a%26%20b|'
    Should -Invoke Invoke-RestMethod -ModuleName LcmStandardDisplayFixture -Times 1 -ParameterFilter { $Uri -like '*/displays/refresh/tools' -and $Method -eq 'Post' }
  }

  It 'waits for a recovering daemon to answer rather than assuming process dispatch succeeded' {
    InModuleScope LcmStandardDisplayFixture { $script:PingAttempts = 0 }
    Mock Invoke-RestMethod -ModuleName LcmStandardDisplayFixture {
      param($Uri)
      if ($Uri -like '*/ping') {
        $script:PingAttempts++
        if ($script:PingAttempts -lt 3) { throw 'Connection refused during startup' }
        return [pscustomobject]@{ standardDisplays = 1 }
      }
      [pscustomobject]@{ state = 'Current'; error = '' }
    }
    Open-LcmStandardDisplay -DisplayId rules -WarningAction SilentlyContinue
    Get-Content -LiteralPath (Join-Path $fixture 'modules\daemon-started.txt') | Should -Be '9876'
    Get-Content -LiteralPath (Join-Path $fixture 'modules\opened.txt') | Should -Be 'http://127.0.0.1:9876/rules|'
  }

  It 'rejects an old daemon explicitly without requesting or opening a local-file fallback' {
    Mock Invoke-RestMethod -ModuleName LcmStandardDisplayFixture { [pscustomobject]@{ status = 'ONLINE' } }
    { Open-LcmStandardDisplay -DisplayId hub } | Should -Throw '*must be restarted*No file fallback*'
    Should -Invoke Invoke-WebRequest -ModuleName LcmStandardDisplayFixture -Times 0
  }

  It 'runs a program with its arguments as a DO command, because /open takes none' {
    $client = Join-Path $TestDrive 'client-program'
    $null = New-Item -ItemType Directory -Path $client
    Copy-Item -LiteralPath (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmDoClient.psm1') -Destination (Join-Path $client 'LcmDoClientProgram.psm1')
    Import-Module -Name (Join-Path $client 'LcmDoClientProgram.psm1') -Force
    Mock Invoke-RestMethod { [pscustomobject]@{ status = 'DISPATCHED'; found = $true } } -ModuleName LcmDoClientProgram
    Open-LcmDesktopTarget -Target 'notepad.exe' -Arguments '"D:\logs\a b.log"'
    Should -Invoke Invoke-RestMethod -ModuleName LcmDoClientProgram -Times 1 -Exactly -ParameterFilter {
      $Uri -like '*/execute' -and ($Body | ConvertFrom-Json).command -eq '"notepad.exe" "D:\logs\a b.log"'
    }
    Should -Invoke Invoke-RestMethod -ModuleName LcmDoClientProgram -Times 1 -Exactly -ParameterFilter {
      $Uri -like '*/foreground' -and ($Body | ConvertFrom-Json).title -eq 'a b.log'
    }
  }

  It 'posts the HTTP URL itself to the DO daemon and starts no process' {
    # BUG-364 / CRP-458: mocked, so the test never opens a live browser tab
    $client = Join-Path $TestDrive 'client'
    $null = New-Item -ItemType Directory -Path $client
    Copy-Item -LiteralPath (Join-Path (Split-Path $PSScriptRoot -Parent) 'modules\LcmDoClient.psm1') -Destination (Join-Path $client 'LcmDoClientFixture.psm1')
    Import-Module -Name (Join-Path $client 'LcmDoClientFixture.psm1') -Force
    Mock Start-Process {} -ModuleName LcmDoClientFixture
    Mock Invoke-RestMethod { [pscustomobject]@{ status = 'OPENED' } } -ModuleName LcmDoClientFixture
    Open-LcmDesktopTarget -Target 'http://127.0.0.1:9876/tools?Audience=User&Filter=a%26b'
    Should -Invoke Invoke-RestMethod -ModuleName LcmDoClientFixture -Times 1 -Exactly -ParameterFilter {
      $Uri -like '*/open' -and ($Body | ConvertFrom-Json).url -eq 'http://127.0.0.1:9876/tools?Audience=User&Filter=a%26b' -and [string]::IsNullOrEmpty(($Body | ConvertFrom-Json).args)
    }
    Should -Invoke Start-Process -ModuleName LcmDoClientFixture -Times 0 -Exactly
  }
}
