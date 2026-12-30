<#
.SYNOPSIS
  Generates and launches the authoritative LCM Tool Explorer interactive HTML application.
.DESCRIPTION
  Module: Show-ToolsExplorer
  Purpose: Generates and opens the modern, interactive HTML Tool Explorer dashboard
           conforming to the INVENTORY_VIEWER design standard.
           Features:
           1. Top-line left-adjusted global search filter with !term negation engine.
           2. Table-aligned column filter selectors matching each respective column (Tool Name, Env., Group, Role, Audience, Admin, Category).
           3. Dedicated 'Env.' (Environment: PS1, CMD, PY) column and filter dropdown.
           4. Dedicated 'Admin' column showing the tools.admin level word (TBD / granted / controlled / admin).
           5. Click-to-run: the tool command is posted to the DO daemon (/api/action, synchronous); the page never asks
              for elevation, the DO decides per atom (Implementation 3.19.6).
           6. In-place editable cells for Role, Audience, Category and Admin, staged until Set, which stores them
              through the DO daemon (/sync_json: config/tool_catalog_overrides.json and catalog build, BUG-429).
           7. Dedicated narrow 'NoExit' column with interactive clickable toggle (🔴 NoExit / 🟢 May Exit), staged like the cells.
           8. Creation timestamp and [🔄 Refresh Data & View] button in top bar.
           9. Modular architecture built on modules/LcmToolCatalog.psm1 and assets/lcm-tool-explorer.js.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: LCM_Inventory/tools/Show-ToolsExplorer.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
  Implementation Choices (BUG-429): header corrected to the current dispatch (DO daemon, no Invoke-InteractiveDesktop,
  no elevation from the Admin column) and the staged edits.
  Implementation Choices (CRP-382 S4): the page is written without tool rows (cards, dropdown options and
  config/tool_explorer_options.json still come from the catalog at render time); the rows, metrics and options come
  live from the data service view tool_catalog (same order and index as here); render only on a format change.
.PARAMETER Audience
  Pre-filter by audience category: 'User' (daily operations), 'Dev' (maintenance and development), 'Internal' (LCM machinery), or 'All'. Defaults to 'User'.
.PARAMETER Group
  Pre-filter by group or subsystem name (e.g. 'HaSSD06', 'SystemConfiguration', 'LCM_Inventory', 'LCM'). Defaults to 'All'.
.PARAMETER Subsystem
  Direct pre-filter for specific subsystem (e.g. 'HaSSD06', 'LCM_AI', 'LCM_Inventory'). Defaults to 'All'.
.PARAMETER HaSSD06
  Quick switch to filter directly to Home Assistant HaSSD06 Subsystem tools (Aliases: -Ha, -HomeAssistant).
.PARAMETER Role
  Pre-filter by functional role (e.g. 'QualityGate', 'ReviewGate', 'Elevation', 'DesktopGUI'). Defaults to 'All'.
.PARAMETER Tool
  Pre-select a specific tool name to highlight on startup. Defaults to 'All'.
.PARAMETER Env
  Pre-filter by tool environment ('PS1', 'CMD', 'PY', 'REG', 'LNK', 'All'). Defaults to 'All'.
.PARAMETER Filter
  Initial search keyword to apply on dashboard startup. Defaults to ''.
.PARAMETER Lifecycle
  Pre-filters the catalog for proposal lifecycle, review, and push tooling.
.PARAMETER NoBrowser
  Suppresses launching the web browser and outputs the tool catalog directly as formatted text in the terminal (Aliases: -Cli, -Text, -Console).
.PARAMETER NoLaunch
  Generates the HTML dashboard and caches but does NOT automatically trigger browser launch.
.PARAMETER Pane
  Opens the dashboard inside an Antigravity IDE editor/side pane instead of an external browser window (Alias: -Panel).
.PARAMETER LogFile
  Custom log file destination. Defaults to LCM_Inventory/data/logs/lcm/Show-ToolsExplorer-yyyyMMdd_HHmmss.log.
.PARAMETER Help
  Displays this comprehensive parameter reference and usage instructions (Aliases: -h, -?).
.EXAMPLE
  pwsh Show-ToolsExplorer.ps1 -h
.EXAMPLE
  ToolExplorer
.EXAMPLE
  ToolExplorer -HaSSD06
.EXAMPLE
  ToolExplorer -Subsystem HaSSD06
.EXAMPLE
  ToolExplorer -Audience Dev
.EXAMPLE
  ToolExplorer -NoBrowser
#>

[CmdletBinding()]
[Alias('ShowTools', 'ToolsExplorer', 'ToolExplorer')]
param(
  [ValidateSet('User', 'Dev', 'Internal', 'All')]
  [string]$Audience = 'User',

  [string]$Group = 'All',

  [string]$Subsystem = 'All',

  [Alias('Ha', 'HomeAssistant')]
  [switch]$HaSSD06,

  [string]$Role = 'All',

  [string]$Tool = 'All',

  [ValidateSet('PS1', 'CMD', 'PY', 'REG', 'LNK', 'All')]
  [string]$Env = 'All',

  [string]$Filter = '',

  [switch]$Lifecycle,

  [Alias('Cli', 'Text', 'Console')]
  [switch]$NoBrowser,

  [switch]$NoLaunch,

  [Parameter(HelpMessage = 'Opens the dashboard inside an Antigravity IDE editor/side pane')]
  [Alias('Panel')]
  [switch]$Pane,

  [string]$LogFile = "",

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

if ($HaSSD06) { $Group = 'HaSSD06' }
elseif ($Subsystem -ne 'All') { $Group = $Subsystem }
if ($Lifecycle) {
  if ([string]::IsNullOrWhiteSpace($Filter)) { $Filter = 'proposal' }
  if ($Audience -eq 'User') { $Audience = 'All' }
}

Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmDisplayVersion.psm1') -Force
$scriptVersion = Get-LcmDisplaySourceVersion -Path $PSCommandPath
$scriptName = "Show-ToolsExplorer"

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " LCM TOOL EXPLORER DASHBOARD GENERATOR (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Generates and launches the authoritative LCM Tool Explorer interactive HTML"
  Write-Host "  viewer on your desktop. Use -NoBrowser for terminal text output."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  ToolExplorer [-Lifecycle] [-Subsystem <Subsystem>] [-Audience <User|Dev|All>] [-Group <Group>] [-Role <Role>] [-Tool <Name>] [-Env <PS1|CMD|PY>] [-Filter <Text>] [-NoBrowser] [-NoLaunch] [-h]"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -Subsystem <str> : Pre-filter specific subsystem (e.g. 'HaSSD06', 'SystemConfiguration', 'LCM_Inventory')."
  Write-Host "  -HaSSD06         : Quick switch to filter directly to Home Assistant HaSSD06 Subsystem (Aliases: -Ha)."
  Write-Host "  -Audience <str>  : Pre-filter audience ('User', 'Dev', 'All' - Default: 'User')."
  Write-Host "  -Group <str>     : Pre-filter subsystem group (Default: 'All')."
  Write-Host "  -Role <str>      : Pre-filter functional role (e.g. 'SystemInvariants', 'SystemCustomization')."
  Write-Host "  -Tool <str>      : Pre-filter specific tool by name (Default: 'All')."
  Write-Host "  -Env <str>       : Pre-filter execution environment (PS1, CMD, PY)."
  Write-Host "  -Filter <str>    : Initial search filter text."
  Write-Host "  -Lifecycle       : Pre-filter proposal lifecycle, exact-CRP review, and push tooling."
  Write-Host "  -NoBrowser       : Suppresses web browser and outputs catalog as terminal text (Aliases: -Cli, -Text)."
  Write-Host "  -NoLaunch        : Generates HTML viewer without opening browser."
  Write-Host "  -LogFile <str>   : Custom log file destination."
  Write-Host "  -h, -Help, -?    : Displays this comprehensive parameter reference."
  Write-Host ""
  Write-Host "EXAMPLES:" -ForegroundColor Yellow
  Write-Host "  ToolExplorer"
  Write-Host "  ToolExplorer -Subsystem HaSSD06"
  Write-Host "  ToolExplorer -HaSSD06"
  Write-Host "  ToolExplorer -Audience Dev"
  Write-Host "  ToolExplorer -NoBrowser"
  Write-Host "  ToolExplorer -Cli -Audience User"
  Write-Host "  ToolExplorer -Role SystemInvariants"
  Write-Host "  ToolExplorer -Lifecycle"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

# ------------------------------------------------------------------------------
# 1. Initialize Logging Context per RULE-PS-009
# ------------------------------------------------------------------------------
$inventoryRoot = Split-Path $PSScriptRoot -Parent
$modulesDir = Join-Path $inventoryRoot 'modules'
$toolsDir = $PSScriptRoot

$contextModule = Join-Path $modulesDir 'LCM_Context.psm1'
if (Test-Path -LiteralPath $contextModule) {
  try {
    Import-Module -Name $contextModule -Force
    $workspaceRoot = Get-LcmMachineGitRoot
  } catch {
    $workspaceRoot = Split-Path $inventoryRoot -Parent
  }
} else {
  $workspaceRoot = Split-Path $inventoryRoot -Parent
}

$logDir = Join-Path $inventoryRoot 'data\logs\lcm'
if (-not (Test-Path -Path $logDir)) {
  New-Item -Path $logDir -ItemType Directory -Force | Out-Null
}

if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
  $LogFile = Join-Path $logDir "$($scriptName)-$timestampStr.log"
}

function Write-ToolLog {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$Message,
    [ValidateSet('INFO', 'ACTION', 'DEBUG', 'WARN', 'ERROR')]
    [string]$Level = 'INFO'
  )
  $stamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss.fff")
  $line = "[$stamp] [$Level] $Message"
  Add-Content -LiteralPath $LogFile -Value $line -Encoding UTF8
}

Write-ToolLog -Message "Initializing $scriptName v$scriptVersion..." -Level INFO

# ------------------------------------------------------------------------------
# 2. Register lcm:// Custom Protocol Handler (HKCU)
# ------------------------------------------------------------------------------
try {
  $regPath = "HKCU:\Software\Classes\lcm"
  if (-not (Test-Path $regPath)) {
    New-Item -Path $regPath -Force | Out-Null
    Set-ItemProperty -Path $regPath -Name "(Default)" -Value "URL:LCM Protocol"
    Set-ItemProperty -Path $regPath -Name "URL Protocol" -Value ""
  }
  $cmdPath = "$regPath\shell\open\command"
  if (-not (Test-Path $cmdPath)) {
    New-Item -Path $cmdPath -Force | Out-Null
  }
  $protocolScript = Join-Path $toolsDir 'Invoke-LcmProtocol.ps1'
  $handlerCmd = "pwsh.exe -WindowStyle Hidden -NoProfile -ExecutionPolicy Bypass -File `"$protocolScript`" `"%1`""
  Set-ItemProperty -Path $cmdPath -Name "(Default)" -Value $handlerCmd -ErrorAction SilentlyContinue
  Write-ToolLog -Message "Verified lcm:// URI protocol registration in HKCU." -Level DEBUG
} catch {
  Write-ToolLog -Message "Notice: Protocol handler check: $_" -Level DEBUG
}

# ------------------------------------------------------------------------------
# 3. Load Tool Catalog Module & Data
# ------------------------------------------------------------------------------
$modulePath = Join-Path $modulesDir 'LcmToolCatalog.psm1'
Import-Module -Name $modulePath -Force

$catalogData = Get-LcmToolCatalogData -ToolsDir $toolsDir
$catalog = $catalogData.Catalog

# Compile-Time Sequence Ordering & Static Index Assignment per CRP-182:
# Exclude the Tool Explorer dashboard runner itself from the catalog display
$catalog = @($catalog | Where-Object {
    $stem = [System.IO.Path]::GetFileNameWithoutExtension($_.Name)
    $stem -notin @('Show-ToolsExplorer', 'ToolsExplorer', 'ToolExplorer') -and
    $_.ShortName -notin @('ToolsExplorer', 'ToolExplorer')
})

# 1. Partition into @00- catch-all items, @nn- sequential items, and standard tools
$at00Tools = @($catalog | Where-Object { $_.Name -like '@00-*' } | Sort-Object Name)
$atSeqTools = @($catalog | Where-Object { $_.Name -match '^@(\d+)-' -and $_.Name -notlike '@00-*' } | Sort-Object {
    if ($_.Name -match '^@(\d+)-') { [int]$Matches[1] } else { 9999 }
})
$otherTools = @($catalog | Where-Object { $_.Name -notmatch '^@\d+-' } | Sort-Object {
    if (-not [string]::IsNullOrWhiteSpace($_.ShortName)) { $_.ShortName } else { $_.Name }
})

# 2. Assign negative numeric indexes to @00- catch-all items: -count .. -1
$totalAt00 = $at00Tools.Count
for ($i = 0; $i -lt $totalAt00; $i++) {
    $negSeq = -($totalAt00 - $i)
    $at00Tools[$i] | Add-Member -MemberType NoteProperty -Name 'Index' -Value $negSeq -Force
}

# 3. Assign positive numeric indexes to @nn- sequential items matching their step number
$maxSeq = 0
for ($i = 0; $i -lt $atSeqTools.Count; $i++) {
    $stepNum = if ($atSeqTools[$i].Name -match '^@(\d+)-') { [int]$Matches[1] } else { $i + 1 }
    $atSeqTools[$i] | Add-Member -MemberType NoteProperty -Name 'Index' -Value $stepNum -Force
    if ($stepNum -gt $maxSeq) { $maxSeq = $stepNum }
}

# 4. Partition remaining tools into User (1000s) and Developer/Plumbing (2000s)
$userTools = @($otherTools | Where-Object { $_.Audience -eq 'User' })
$devTools  = @($otherTools | Where-Object { $_.Audience -ne 'User' })

$userSeq = 1001
for ($i = 0; $i -lt $userTools.Count; $i++) {
    $userTools[$i] | Add-Member -MemberType NoteProperty -Name 'Index' -Value $userSeq -Force
    $userSeq++
}

$devSeq = 2001
for ($i = 0; $i -lt $devTools.Count; $i++) {
    $devTools[$i] | Add-Member -MemberType NoteProperty -Name 'Index' -Value $devSeq -Force
    $devSeq++
}

# 5. Composite ordered catalog: negative catch-all (-4..-1), sequential run (1..22), user tools (1001..), dev tools (2001..)
$sortedCatalog = @($at00Tools + $atSeqTools + $userTools + $devTools)
$catalog = $sortedCatalog
$rawJson = $sortedCatalog | ConvertTo-Json -Depth 10

# ------------------------------------------------------------------------------
# 4. Handle Terminal Text Output Mode (-NoBrowser / -Cli / -Text)
# ------------------------------------------------------------------------------
if ($NoBrowser) {
  if ($Lifecycle) {
    Write-Host "LIFECYCLE QUICK REFERENCE: Suggested -> In Progress -> Verified -> In Review -> Completed -> Pushed" -ForegroundColor Cyan
    Write-Host "Use BCR <CRP-ID> and COMPLETE <CRP-ID>; repository-only review and completion are blocked." -ForegroundColor Yellow
    Write-Host "-Immediately (alias -Force) is implicit acceptance: no review, all mandatory checks still apply." -ForegroundColor Yellow
    Write-Host "Inspect proposal state with: ShowCM -Lifecycle -Id <CRP-ID>" -ForegroundColor Green
    Write-Host ""
  }
  Format-LcmToolCatalogCli -Catalog $catalog -Audience $Audience -Group $Group -Role $Role -Tool $Tool -Env $Env -Filter $Filter
  return
}

# ------------------------------------------------------------------------------
# 5. Generate Interactive HTML Dashboard
# ------------------------------------------------------------------------------
$generatedHtmlPath = Build-LcmToolIndexHtml `
  -RawJson '[]' `
  -Catalog $catalog `
  -WorkspaceRoot $workspaceRoot `
  -ToolsDir $toolsDir `
  -Audience $Audience `
  -Group $Group `
  -Role $Role `
  -Tool $Tool `
  -Env $Env `
  -Filter $Filter `
  -Version $scriptVersion

Write-ToolLog -Message "Interactive HTML dashboard generated: $generatedHtmlPath" -Level ACTION

# ------------------------------------------------------------------------------
# 6. Launch Browser on Interactive Desktop unless -NoLaunch
# ------------------------------------------------------------------------------
if (-not $NoLaunch) {
  $standardDisplayModule = Join-Path $inventoryRoot 'modules\LcmStandardDisplay.psm1'
  if (-not (Test-Path -LiteralPath $standardDisplayModule -PathType Leaf)) {
    throw "Standard Display launcher module is missing: $standardDisplayModule"
  }
  Import-Module -Name $standardDisplayModule -Force
  Open-LcmStandardDisplay -DisplayId tools -Pane:$Pane -Parameters @{
    Audience = $Audience
    Group = $Group
    Role = $Role
    Tool = $Tool
    Env = $Env
    Filter = $Filter
  }
  Write-ToolLog -Message 'Launched Tool Explorer through the port 9876 HTTP Standard Display.' -Level ACTION
}

Write-ToolLog -Message "$scriptName completed successfully." -Level INFO
