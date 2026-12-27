<#
Module: LcmElevatedDaemon.Tests
Purpose: Display delivery headers of LcmDisplayHttp.psm1 (CRP-309); the PowerShell daemon classes are removed (CRP-431).
Path: LCM_Inventory/tests/LcmElevatedDaemon.Tests.ps1
Authors: Rolf, LCM_AI Engine
Version: 10.8.4
Date: 2026-11-20 17:29:46
#>

BeforeAll {
  $script:repoRoot = Split-Path $PSScriptRoot -Parent
  $script:wsRoot = Split-Path $script:repoRoot -Parent

  Import-Module -Name (Join-Path $script:repoRoot 'modules\LcmDisplayHttp.psm1') -Force

  function New-TestDisplayResponse {
    $response = [pscustomobject]@{
      StatusCode      = 0
      ContentType     = ''
      Headers         = [System.Collections.Specialized.NameValueCollection]::new()
      ContentLength64 = 0
      OutputStream    = [System.IO.MemoryStream]::new()
    }
    $response | Add-Member -MemberType ScriptMethod -Name Close -Value {}
    return $response
  }
}

Describe 'CRP-309 Presentation & Delivery (CORS and Webview Hosting)' {
  It 'emits binding CORS headers and permissive webview CSP' {
    $mockResp = New-TestDisplayResponse
    $content = [System.Text.Encoding]::UTF8.GetBytes('<html><body>Hub Content</body></html>')

    Send-LcmDisplayResponse -Response $mockResp -Bytes $content -ContentType 'text/html; charset=utf-8'

    $mockResp.Headers['Access-Control-Allow-Origin'] | Should -Be '*'
    $mockResp.Headers['Access-Control-Allow-Private-Network'] | Should -Be 'true'
    $mockResp.Headers['Access-Control-Allow-Methods'] | Should -Be 'GET, POST, OPTIONS'
    $mockResp.Headers['Content-Security-Policy'] | Should -Match 'vscode-webview:'
  }

  It 'handles OPTIONS preflight with HTTP 204 No Content via Invoke-LcmDisplayHttpRequest' {
    $request = [pscustomobject]@{
      Url           = [uri]'http://127.0.0.1:9876/tools'
      HttpMethod    = 'OPTIONS'
      LocalEndPoint = [pscustomobject]@{ Port = 9876 }
    }
    $response = New-TestDisplayResponse

    $handled = Invoke-LcmDisplayHttpRequest -Request $request -Response $response -WorkspaceRoot $script:wsRoot
    $handled | Should -BeTrue
    $response.StatusCode | Should -Be 204
    $response.Headers['Access-Control-Allow-Origin'] | Should -Be '*'
    $response.Headers['Access-Control-Allow-Private-Network'] | Should -Be 'true'
  }
}
