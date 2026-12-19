<#
.SYNOPSIS
  Generates and opens the interactive HTML viewer for LCM Tool Intents (tools.db table tool_intents).
.DESCRIPTION
  Module: Show-ToolIntents
  Purpose: Displays the comprehensive operational intent-to-command mappings defined in
  LCM_Inventory/data/tools/tools.db (table tool_intents, CRP-358). Conforms to the standard display aesthetic (IBM Plex,
  light/dark mode, responsive filtering by intent keyword, goal, group, category, audience, tool level, elevation).
  Features frozen table headers, multi-column sorting, column dropdown filters, and one-click
  command line copying to Windows clipboard with toast notifications.
  Path: LCM_Inventory/tools/Show-ToolIntents.ps1
  Authors: Rolf, LCM_AI Engine
  Version: 10.8.3
  Date: 2026-12-19 18:48:06
Implementation Choices (CRP-382 S4): live data. The page is written without intents; the revision adapter loads them
from the daemon (/displays/data/tool_intents, data service view intents = export_intents) at load and when tools.db
changes, so the call counters update in the open page; the display opens through the daemon (Open-LcmStandardDisplay)
instead of the file. The CLI mode still reads the store.
  Implementation Choices (CRP-363 T4): the Privilege column (ADMIN / USER, a mapping of the old true/false) is
  replaced by the level of the owning tool as text (0 TBD, 1 granted, 2 controlled, 3 admin) and a separate Elevated
  column taken from the atom (atoms.elevated, the authority); the Elevated cell links to the atom row of ShowAtoms
  (/atoms?atom=<id>).
.PARAMETER Filter
  Initial search keyword to filter intents upon launch.
.PARAMETER NoLaunch
  Generates the HTML dashboard and writes to data/artifacts/SHOW_TOOL_INTENTS.html without opening browser.
.PARAMETER Cli
  Outputs the intent table directly to terminal without launching browser (Aliases: -Text, -Console).
.PARAMETER Help
  Displays this comprehensive parameter reference (Aliases: -h, -?).
#>
[CmdletBinding()]
param(
  [string]$Filter = '',

  [switch]$NoLaunch,

  [Alias('Text', 'Console')]
  [switch]$Cli,

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "10.8.3"
$scriptName = "Show-ToolIntents"

if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " LCM TOOL INTENTS VIEWER (v$scriptVersion)" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Interactive HTML dashboard for direct goal-to-command operational intents."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Show-ToolIntents.ps1 [-Filter <text>] [-NoLaunch] [-Cli] [-h]"
  Write-Host "  ShowToolIntents [-Filter <text>]"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

$inventoryRoot = Split-Path $PSScriptRoot -Parent
$workspaceRoot = Split-Path $inventoryRoot -Parent
# CRP-358 / CRP-382 T3: the intents come from tools.db, never from a JSON store
Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmToolCatalog.psm1')
$intentsRaw = Get-LcmToolStoreDocument -Store intents -AsJson
$intentsData = $intentsRaw | ConvertFrom-Json

# CLI / Terminal Mode
if ($Cli) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " LCM TOOL INTENTS LEDGER ($($intentsData.total_intents) total intents)" -ForegroundColor Green
  Write-Host "==========================================================================" -ForegroundColor Cyan
  $rows = foreach ($prop in $intentsData.intents.PSObject.Properties) {
    $item = $prop.Value
    if (-not [string]::IsNullOrWhiteSpace($Filter)) {
      $match = $prop.Name -like "*$Filter*" -or $item.goal -like "*$Filter*" -or $item.script -like "*$Filter*" -or ($item.group -and $item.group -like "*$Filter*") -or ($item.category -and $item.category -like "*$Filter*")
      if (-not $match) { continue }
    }
    [pscustomobject]@{
      Intent     = $prop.Name
      Goal       = $item.goal
      Calls      = if ($null -ne $item.call_count) { $item.call_count } else { 0 }
      LastCalled = if ($item.last_called_at) { $item.last_called_at } else { '-' }
      DurationMs = if ($null -ne $item.last_duration_ms) { $item.last_duration_ms } else { 0 }
      Group      = if ($item.group) { $item.group } else { '-' }
      Category   = if ($item.category) { $item.category } else { '-' }
      Audience   = if ($item.audience) { $item.audience } else { '-' }
      Level      = if ($item.PSObject.Properties['tool_level_text'] -and $item.tool_level_text) { '{0} {1}' -f $item.tool_level, $item.tool_level_text } else { '-' }
      Elevated   = if ($item.PSObject.Properties['atom_elevated'] -and $null -ne $item.atom_elevated) { if ($item.atom_elevated) { 'YES' } else { 'no' } } elseif ($item.elevated) { 'YES' } else { 'no' }
      Atom       = if ($item.PSObject.Properties['atom_id'] -and $null -ne $item.atom_id) { $item.atom_id } else { '-' }
      Executable = $item.executable
      Script     = $item.script
      Trampoline = if ($item.trampoline) { $item.trampoline } else { '-' }
    }
  }
  $rows | Format-Table -AutoSize
  return
}

# Generate Interactive HTML Dashboard
$artifactsDir = Join-Path $inventoryRoot 'data\artifacts'
if (-not (Test-Path -LiteralPath $artifactsDir)) {
  New-Item -Path $artifactsDir -ItemType Directory -Force | Out-Null
}
$outputHtmlPath = Join-Path $artifactsDir 'SHOW_TOOL_INTENTS.html'

$intentsJsonEscaped = '{"total_intents":0,"intents":{}}'  # CRP-382 S4: data-free template; data from the data service

$htmlContent = @"
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LCM Tool Intents Explorer</title>
    <meta name="lcm-display-id" content="tool_intents">
    <script src="/assets/lcm-display-freshness.js" defer></script>
    <link rel="stylesheet" href="/assets/lcmtoolcatalog.css">
    <style>
        :root {
            --bg-primary: #0d1117;
            --bg-secondary: #161b22;
            --bg-tertiary: #21262d;
            --border: #30363d;
            --text-primary: #c9d1d9;
            --text-secondary: #8b949e;
            --text-muted: #6e7681;
            --accent: #58a6ff;
            --accent-green: #238636;
            --badge-elevated: #f85149;
            --badge-user: #2ea043;
            --badge-primary: #388bfd;
        }
        [data-theme="light"] {
            --bg-primary: #f6f8fa;
            --bg-secondary: #ffffff;
            --bg-tertiary: #eaeef2;
            --border: #d0d7de;
            --text-primary: #1f2328;
            --text-secondary: #656d76;
            --text-muted: #8c959f;
            --accent: #0969da;
            --accent-green: #1a7f37;
            --badge-elevated: #cf222e;
            --badge-user: #1a7f37;
            --badge-primary: #0969da;
        }
        * { box-sizing: border-box; }
        html, body {
            height: 100vh;
            margin: 0;
            padding: 0;
            overflow: hidden;
            display: flex;
            flex-direction: column;
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "Noto Sans", Helvetica, Arial, sans-serif;
            background-color: var(--bg-primary);
            color: var(--text-primary);
        }
        .container {
            height: 100vh;
            max-height: 100vh;
            display: flex;
            flex-direction: column;
            padding: 12px 18px;
            box-sizing: border-box;
            overflow: hidden;
        }
        .header-container {
            flex: 0 0 auto;
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 10px;
            padding-bottom: 8px;
            border-bottom: 1px solid var(--border);
        }
        .header-title {
            font-size: 20px;
            font-weight: 700;
            display: flex;
            align-items: center;
            gap: 10px;
        }
        .header-actions {
            display: flex;
            gap: 8px;
            align-items: center;
        }
        .filter-toolbar {
            flex: 0 0 auto;
            display: flex;
            gap: 10px;
            align-items: center;
            margin-bottom: 10px;
        }
        .search-box {
            flex: 1;
            padding: 7px 14px;
            border: 1px solid var(--border);
            background: var(--bg-secondary);
            color: var(--text-primary);
            border-radius: 6px;
            font-size: 13px;
            outline: none;
            transition: border-color 0.2s;
        }
        .search-box:focus {
            border-color: var(--accent);
        }
        .table-container {
            flex: 1 1 auto;
            min-height: 0;
            overflow-y: auto;
            overflow-x: auto;
            border: 1px solid var(--border);
            border-radius: 8px;
            background: var(--bg-secondary);
        }
        table {
            width: 100%;
            border-collapse: separate;
            border-spacing: 0;
            font-size: 12px;
        }
        thead {
            position: sticky;
            top: 0;
            z-index: 20;
            background: var(--bg-secondary);
        }
        th {
            position: sticky;
            top: 0;
            background: var(--bg-secondary);
            padding: 7px 8px;
            text-align: left;
            font-weight: 600;
            color: var(--text-secondary);
            border-bottom: 1px solid var(--border);
            user-select: none;
            white-space: nowrap;
        }
        th.sortable {
            cursor: pointer;
        }
        th.sortable:hover {
            color: var(--accent);
        }
        .sort-icon {
            font-size: 11px;
            margin-left: 3px;
            opacity: 0.6;
        }
        tr.col-filter-row th {
            top: 33px;
            background: var(--bg-secondary);
            padding: 4px 6px;
            border-bottom: 2px solid var(--border);
        }
        .col-filter-select, .col-filter-input {
            width: 100%;
            height: 25px;
            padding: 2px 6px;
            font-size: 11px;
            background: var(--bg-primary);
            color: var(--text-primary);
            border: 1px solid var(--border);
            border-radius: 4px;
            box-sizing: border-box;
            outline: none;
        }
        .col-filter-select:focus, .col-filter-input:focus {
            border-color: var(--accent);
        }
        td {
            padding: 6px 8px;
            border-bottom: 1px solid var(--border);
            vertical-align: middle;
        }
        tr:hover td {
            background-color: rgba(88,166,255,0.06);
        }
        .intent-key {
            font-family: "IBM Plex Mono", Consolas, monospace;
            font-weight: 700;
            color: var(--accent);
            font-size: 12.5px;
        }
        .badge {
            display: inline-block;
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 10.5px;
            font-weight: 600;
            text-transform: uppercase;
        }
        .badge-elevated {
            background: rgba(248,81,73,0.15);
            color: var(--badge-elevated);
            border: 1px solid rgba(248,81,73,0.4);
        }
        .badge-user {
            background: rgba(46,160,67,0.15);
            color: var(--badge-user);
            border: 1px solid rgba(46,160,67,0.4);
        }
        .badge-primary {
            background: rgba(88,166,255,0.15);
            color: var(--accent);
            border: 1px solid rgba(88,166,255,0.4);
        }
        .badge-dev {
            background: rgba(188,140,255,0.15);
            color: #bc8cff;
            border: 1px solid rgba(188,140,255,0.4);
        }
        .code-snippet {
            font-family: "IBM Plex Mono", Consolas, monospace;
            background: rgba(127,127,127,0.12);
            padding: 2px 6px;
            border-radius: 4px;
            font-size: 11px;
            word-break: break-all;
        }
        .btn {
            background: var(--bg-secondary);
            color: var(--text-primary);
            border: 1px solid var(--border);
            padding: 4px 10px;
            border-radius: 5px;
            cursor: pointer;
            transition: all 0.2s;
            display: inline-flex;
            align-items: center;
            gap: 5px;
            font-size: 11.5px;
            font-weight: 600;
        }
        .btn:hover {
            border-color: var(--accent);
            color: var(--accent);
        }
        .count-badge {
            font-size: 11px;
            background: rgba(88,166,255,0.15);
            color: var(--accent);
            padding: 2px 8px;
            border-radius: 10px;
        }
        .btn-copy {
            background: rgba(56,139,253,0.1);
            color: var(--accent);
            border: 1px solid rgba(56,139,253,0.3);
            font-weight: 700;
            padding: 2px 8px;
            font-size: 11px;
        }
        .btn-copy:hover {
            background: var(--accent);
            color: #ffffff;
        }
        /* Modal Overlay & Help Card */
        .modal-overlay {
            display: none;
            position: fixed;
            top: 0; left: 0; right: 0; bottom: 0;
            background: rgba(0,0,0,0.65);
            backdrop-filter: blur(2px);
            z-index: 1000;
            align-items: center;
            justify-content: center;
        }
        .modal-card {
            background: var(--bg-secondary);
            border: 1px solid var(--border);
            border-radius: 10px;
            box-shadow: 0 10px 30px rgba(0,0,0,0.5);
            width: 640px;
            max-width: 90vw;
            max-height: 85vh;
            display: flex;
            flex-direction: column;
            overflow: hidden;
        }
        .modal-header {
            padding: 12px 16px;
            background: var(--bg-tertiary);
            border-bottom: 1px solid var(--border);
            display: flex;
            justify-content: space-between;
            align-items: center;
            font-weight: 700;
            font-size: 14px;
        }
        .modal-body {
            padding: 16px 20px;
            overflow-y: auto;
            font-size: 12.5px;
            line-height: 1.6;
        }
        .modal-body h4 {
            margin: 12px 0 4px 0;
            color: var(--accent);
            font-size: 13px;
        }
        .modal-close {
            background: none;
            border: none;
            color: var(--text-secondary);
            cursor: pointer;
            font-size: 16px;
            font-weight: bold;
        }
        .modal-close:hover {
            color: var(--text-primary);
        }
        .toast {
            position: fixed;
            bottom: 24px;
            right: 24px;
            background: #238636;
            color: #ffffff;
            padding: 8px 16px;
            border-radius: 6px;
            font-size: 12px;
            font-weight: 600;
            box-shadow: 0 4px 12px rgba(0,0,0,0.4);
            display: none;
            z-index: 9999;
            transition: opacity 0.3s;
        }
    </style>
</head>
<body>
    <div class="container">
        <!-- Top Bar -->
        <div class="header-container">
            <div class="header-title">
                <span>🎯</span>
                <span>LCM Tool Intents Explorer</span>
                <span class="count-badge" id="intent-count">0 Intents</span>
            </div>
            <div class="header-actions">
                <button class="btn" onclick="toggleTheme()" title="Toggle Light/Dark Theme">🌓 Theme</button>
                <button class="btn" onclick="openHelpModal()" title="Help, Documentation & Icon Legend">❓ Help & Legend</button>
                <button class="btn" onclick="goToTools()" title="Switch to Tool Explorer">🛠️ Show Tools</button>
                <button class="btn" onclick="goToHub()" title="Back to Control Hub">🏠 Hub</button>
            </div>
        </div>

        <!-- Toolbar Search & Quick Actions -->
        <div class="filter-toolbar">
            <input type="text" class="search-box" id="global-search" placeholder="🔍 Global Search across all intent keys, descriptions, groups, categories, commands, and trampolines..." oninput="applyFilters()">
            <button class="btn" onclick="resetAllFilters()" title="Reset all search queries and column dropdowns" style="flex-shrink: 0;">↺ Reset Filters</button>
        </div>

        <!-- Frozen Scrollable Table Container -->
        <div class="table-container">
            <table>
                <thead>
                    <!-- Titles Row (Sortable) -->
                    <tr>
                        <th class="sortable" onclick="sortTable('intent')" style="width: 140px;">Intent / Key <span class="sort-icon" id="sort-intent">⇅</span></th>
                        <th class="sortable" onclick="sortTable('goal')">Goal / Objective <span class="sort-icon" id="sort-goal">⇅</span></th>
                        <th class="sortable" onclick="sortTable('group')" style="width: 90px;">Group <span class="sort-icon" id="sort-group">⇅</span></th>
                        <th class="sortable" onclick="sortTable('category')" style="width: 130px;">Category <span class="sort-icon" id="sort-category">⇅</span></th>
                        <th class="sortable" onclick="sortTable('audience')" style="width: 80px;">Audience <span class="sort-icon" id="sort-audience">⇅</span></th>
                        <th class="sortable" onclick="sortTable('level')" style="width: 95px;">Level <span class="sort-icon" id="sort-level">⇅</span></th>
                        <th class="sortable" onclick="sortTable('elevated')" style="width: 85px;">Elevated <span class="sort-icon" id="sort-elevated">⇅</span></th>
                        <th class="sortable" onclick="sortTable('script')">Target Script & Parameters <span class="sort-icon" id="sort-script">⇅</span></th>
                        <th class="sortable" onclick="sortTable('trampoline')" style="width: 120px;">Trampoline <span class="sort-icon" id="sort-trampoline">⇅</span></th>
                        <th class="sortable" onclick="sortTable('call_count')" style="width: 65px; text-align: center;">Calls <span class="sort-icon" id="sort-call_count">⇅</span></th>
                        <th class="sortable" onclick="sortTable('last_called_at')" style="width: 140px;">Last Called (ms) <span class="sort-icon" id="sort-last_called_at">⇅</span></th>
                        <th style="width: 70px; text-align: center;">Action</th>
                    </tr>
                    <!-- Aligned Column Selectors Row -->
                    <tr class="col-filter-row">
                        <th><input type="text" class="col-filter-input" id="col-filter-intent" placeholder="Filter..." oninput="applyFilters()"></th>
                        <th><input type="text" class="col-filter-goal" id="col-filter-goal" placeholder="Filter goals..." oninput="applyFilters()"></th>
                        <th>
                            <select class="col-filter-select" id="col-filter-group" onchange="applyFilters()">
                                <option value="">All Groups</option>
                            </select>
                        </th>
                        <th>
                            <select class="col-filter-select" id="col-filter-category" onchange="applyFilters()">
                                <option value="">All Categories</option>
                            </select>
                        </th>
                        <th>
                            <select class="col-filter-select" id="col-filter-audience" onchange="applyFilters()">
                                <option value="">All</option>
                                <option value="User">User</option>
                                <option value="Developer">Developer</option>
                            </select>
                        </th>
                        <th>
                            <select class="col-filter-select" id="col-filter-level" onchange="applyFilters()">
                                <option value="">All</option>
                                <option value="tbd">0 TBD</option>
                                <option value="granted">1 granted</option>
                                <option value="controlled">2 controlled</option>
                                <option value="admin">3 admin</option>
                            </select>
                        </th>
                        <th>
                            <select class="col-filter-select" id="col-filter-elevated" onchange="applyFilters()">
                                <option value="">All</option>
                                <option value="yes">🛡️ yes</option>
                                <option value="no">no</option>
                            </select>
                        </th>
                        <th><input type="text" class="col-filter-input" id="col-filter-script" placeholder="Filter target..." oninput="applyFilters()"></th>
                        <th><input type="text" class="col-filter-input" id="col-filter-trampoline" placeholder="Filter launcher..." oninput="applyFilters()"></th>
                        <th><input type="text" class="col-filter-input" id="col-filter-calls" placeholder="Calls..." oninput="applyFilters()" style="text-align: center;"></th>
                        <th><input type="text" class="col-filter-input" id="col-filter-lastcalled" placeholder="Filter date/time..." oninput="applyFilters()"></th>
                        <th style="text-align: center;">
                            <button class="btn" onclick="resetAllFilters()" style="padding: 1px 6px; font-size: 10px;" title="Reset Filters">↺</button>
                        </th>
                    </tr>
                </thead>
                <tbody id="intents-tbody">
                </tbody>
            </table>
        </div>
    </div>

    <!-- Help & Documentation Modal -->
    <div class="modal-overlay" id="help-modal" onclick="closeHelpModal(event)">
        <div class="modal-card" onclick="event.stopPropagation()">
            <div class="modal-header">
                <span>🎯 LCM Tool Intents Explorer — Guide & Help</span>
                <button class="modal-close" onclick="closeHelpModal()">✕</button>
            </div>
            <div class="modal-body">
                <h4>What is the Tool Intents Explorer?</h4>
                <p>The <strong>Tool Intents Explorer</strong> provides a canonical, machine-readable operational ledger that maps operational objectives directly to their exact executable script, parameter contract, and trampoline batch file. It eliminates speculative code searches, linear file scanning, and accidental implementation reading (governed by <code>RULE-EFF-009: Anti-Code-Reading & Direct Goal Execution Invariant</code>).</p>

                <h4>What is the "📋 Copy" Action Button for?</h4>
                <p>Clicking <strong>📋 Copy</strong> places the <strong>exact, ready-to-run command line</strong> directly into your Windows Clipboard. If a short-name trampoline is available (e.g., <code>BCR.cmd</code> or <code>ShowTools.cmd</code>), it copies the quick batch launcher. If not, it copies the full <code>pwsh.exe -File &lt;path&gt;</code> invocation. You can immediately paste it into PowerShell, Windows Command Prompt, or terminal sessions.</p>

                <h4>Maintenance & Coupling: Who maintains this list?</h4>
                <p>This ledger is <strong>100% synchronized and automated</strong>. It is maintained directly by <code>LCM_Inventory/tools/Update-ToolCatalog.ps1</code>. Whenever tools are added, modified, or re-scanned in the workspace, <code>Update-ToolCatalog.ps1</code> automatically keeps the tables <code>tools</code>, <code>tool_intents</code> and <code>atoms</code> of <code>data/tools/tools.db</code> fully synchronized in lockstep.</p>

                <h4>Column Indicators & Badges</h4>
                <ul>
                    <li><span class="badge badge-primary">Primary Intent</span> Standardized semantic shortcut (e.g. <code>bcr</code>, <code>mount</code>, <code>push</code>, <code>showtools</code>, <code>rules</code>).</li>
                    <li><strong>Level</strong> of the owning tool (CRP-343): <code>0 TBD</code>, <code>1 granted</code>, <code>2 controlled</code> (may call the elevated atoms of its list), <code>3 admin</code>.</li>
                    <li><span class="badge badge-elevated">🛡️ yes</span> <strong>Elevated</strong>: the atom runs elevated (<code>atoms.elevated</code>); the link opens the atom in ShowAtoms with its callers and conflicts.</li>
                    <li><strong>Audience (User vs. Developer):</strong> <code>User</code> identifies daily operator tools; <code>Developer</code> indicates internal plumbing and diagnostics.</li>
                </ul>

                <h4>Sorting & Frozen Headers</h4>
                <p>Click on any column header to sort ascending or descending. The table headers and filter dropdowns stay permanently frozen in place while scrolling through large intent datasets.</p>
            </div>
        </div>
    </div>

    <!-- Toast Notification Container -->
    <div class="toast" id="toast">✓ Copied command to clipboard!</div>

    <script id="lcm-display-data" type="application/json">$intentsJsonEscaped</script>
    <script id="lcm-intents-data" type="application/json">$intentsJsonEscaped</script>
    <script>
        let store = JSON.parse(document.getElementById('lcm-intents-data').textContent);
        let rawIntents = store.intents || {};
        // CRP-382 S4: rows from an intents document (template or live data)
        function toItems(raw) {
          return Object.keys(raw).map(k => {
            const item = raw[k];
            return {
                intent: k,
                goal: item.goal || '',
                group: item.group || '',
                category: item.category || '',
                audience: item.audience || 'User',
                level: typeof item.tool_level === 'number' ? item.tool_level : 0,
                level_text: item.tool_level_text || 'TBD',
                elevated: (item.atom_elevated === true || item.atom_elevated === false) ? item.atom_elevated : item.elevated === true,
                atom_id: typeof item.atom_id === 'number' ? item.atom_id : null,
                executable: item.executable || 'pwsh.exe',
                script: item.script || '',
                parameters: item.parameters || {},
                trampoline: item.trampoline || '',
                is_primary_intent: item.is_primary_intent === true,
                call_count: typeof item.call_count === 'number' ? item.call_count : 0,
                last_called_at: item.last_called_at || '',
                last_duration_ms: typeof item.last_duration_ms === 'number' ? item.last_duration_ms : 0,
                total_duration_ms: typeof item.total_duration_ms === 'number' ? item.total_duration_ms : 0
            };
          });
        }
        let allItems = toItems(rawIntents);

        let currentSortField = 'intent';
        let currentSortAsc = true;

        // Populate dynamic dropdowns (Group and Category)
        function initDropdowns() {
            const groupSelect = document.getElementById('col-filter-group');
            const catSelect = document.getElementById('col-filter-category');
            const keepGroup = groupSelect.value;
            const keepCat = catSelect.value;
            while (groupSelect.options.length > 1) groupSelect.remove(1);
            while (catSelect.options.length > 1) catSelect.remove(1);

            const groups = Array.from(new Set(allItems.map(i => i.group).filter(Boolean))).sort();
            groups.forEach(g => {
                const opt = document.createElement('option');
                opt.value = g;
                opt.textContent = g;
                groupSelect.appendChild(opt);
            });

            const categories = Array.from(new Set(allItems.map(i => i.category).filter(Boolean))).sort();
            categories.forEach(c => {
                const opt = document.createElement('option');
                opt.value = c;
                opt.textContent = c;
                catSelect.appendChild(opt);
            });
            if (Array.from(groupSelect.options).some(o => o.value === keepGroup)) groupSelect.value = keepGroup;
            if (Array.from(catSelect.options).some(o => o.value === keepCat)) catSelect.value = keepCat;
        }

        function sortTable(field) {
            if (currentSortField === field) {
                currentSortAsc = !currentSortAsc;
            } else {
                currentSortField = field;
                currentSortAsc = true;
            }
            updateSortIcons();
            renderTable();
        }

        function updateSortIcons() {
            const fields = ['intent', 'goal', 'group', 'category', 'audience', 'level', 'elevated', 'script', 'trampoline', 'call_count', 'last_called_at'];
            fields.forEach(f => {
                const el = document.getElementById('sort-' + f);
                if (el) {
                    if (currentSortField === f) {
                        el.textContent = currentSortAsc ? '▲' : '▼';
                        el.style.opacity = '1';
                        el.style.color = 'var(--accent)';
                    } else {
                        el.textContent = '⇅';
                        el.style.opacity = '0.6';
                        el.style.color = 'inherit';
                    }
                }
            });
        }

        function renderTable() {
            const globalQuery = (document.getElementById('global-search').value || '').toLowerCase().trim();
            const fIntent = (document.getElementById('col-filter-intent').value || '').toLowerCase().trim();
            const fGoal = (document.getElementById('col-filter-goal').value || '').toLowerCase().trim();
            const fGroup = (document.getElementById('col-filter-group').value || '').toLowerCase().trim();
            const fCategory = (document.getElementById('col-filter-category').value || '').toLowerCase().trim();
            const fAudience = (document.getElementById('col-filter-audience').value || '').toLowerCase().trim();
            const fLevel = (document.getElementById('col-filter-level').value || '').toLowerCase().trim();
            const fElevated = (document.getElementById('col-filter-elevated').value || '').toLowerCase().trim();
            const fScript = (document.getElementById('col-filter-script').value || '').toLowerCase().trim();
            const fTrampoline = (document.getElementById('col-filter-trampoline').value || '').toLowerCase().trim();
            const fCalls = (document.getElementById('col-filter-calls').value || '').toLowerCase().trim();
            const fLastCalled = (document.getElementById('col-filter-lastcalled').value || '').toLowerCase().trim();

            const tbody = document.getElementById('intents-tbody');
            tbody.innerHTML = '';

            function matchOrToken(targetText, queryText) {
                if (!queryText) return true;
                const lowerTarget = (targetText || '').toLowerCase();
                const tokens = queryText.toLowerCase().trim().split(/\s+/);
                for (const t of tokens) {
                    const isNeg = t.startsWith('!');
                    const cleanT = isNeg ? t.slice(1) : t;
                    if (!cleanT) continue;
                    const alts = cleanT.split('|').filter(Boolean);
                    if (alts.length === 0) continue;
                    const matchesAny = alts.some(alt => lowerTarget.includes(alt));
                    if (isNeg && matchesAny) return false;
                    if (!isNeg && !matchesAny) return false;
                }
                return true;
            }

            const filtered = allItems.filter(item => {
                if (globalQuery) {
                    const haystack = (item.intent + ' ' + item.goal + ' ' + item.group + ' ' + item.category + ' ' + item.audience + ' ' + item.script + ' ' + item.trampoline + ' ' + item.last_called_at).toLowerCase();
                    if (!matchOrToken(haystack, globalQuery)) return false;
                }
                if (fIntent && !matchOrToken(item.intent, fIntent)) return false;
                if (fGoal && !matchOrToken(item.goal, fGoal)) return false;
                if (fGroup && item.group.toLowerCase() !== fGroup) return false;
                if (fCategory && item.category.toLowerCase() !== fCategory) return false;
                if (fAudience && item.audience.toLowerCase() !== fAudience) return false;
                if (fLevel && item.level_text.toLowerCase() !== fLevel) return false;
                if (fElevated && (item.elevated ? 'yes' : 'no') !== fElevated) return false;
                if (fScript && !matchOrToken(item.script, fScript)) return false;
                if (fTrampoline && !matchOrToken(item.trampoline, fTrampoline)) return false;
                if (fCalls && !matchOrToken(item.call_count.toString(), fCalls)) return false;
                if (fLastCalled && !matchOrToken(item.last_called_at, fLastCalled)) return false;
                return true;
            });

            // Sort
            filtered.sort((a, b) => {
                let valA = a[currentSortField] !== undefined ? a[currentSortField] : '';
                let valB = b[currentSortField] !== undefined ? b[currentSortField] : '';
                if (typeof valA === 'number' && typeof valB === 'number') {
                    return currentSortAsc ? valA - valB : valB - valA;
                }
                if (typeof valA === 'string') valA = valA.toLowerCase();
                if (typeof valB === 'string') valB = valB.toLowerCase();
                if (valA < valB) return currentSortAsc ? -1 : 1;
                if (valA > valB) return currentSortAsc ? 1 : -1;
                return 0;
            });

            filtered.forEach(item => {
                const tr = document.createElement('tr');

                // Param preview
                let paramsHtml = '';
                if (item.parameters) {
                    const pKeys = Object.keys(item.parameters);
                    if (pKeys.length > 0) {
                        paramsHtml = '<div style="margin-top: 3px; font-size: 10.5px; color: var(--text-secondary);">' +
                            pKeys.map(pk => '<span class="code-snippet">' + pk + '</span>').join(' ') +
                            '</div>';
                    }
                }

                tr.innerHTML =
                    '<td>' +
                        '<div class="intent-key">' + item.intent + '</div>' +
                        (item.is_primary_intent ? '<span class="badge badge-primary" style="margin-top: 3px;">Primary</span>' : '') +
                    '</td>' +
                    '<td>' + (item.goal || '<span style="color:var(--text-muted)">-</span>') + '</td>' +
                    '<td><span class="code-snippet">' + (item.group || '-') + '</span></td>' +
                    '<td>' + (item.category || '-') + '</td>' +
                    '<td><span class="badge ' + (item.audience === 'User' ? 'badge-user' : 'badge-dev') + '">' + item.audience + '</span></td>' +
                    '<td><span class="badge ' + (item.level === 3 ? 'badge-elevated' : (item.level === 2 ? 'badge-primary' : 'badge-user')) + '">' + item.level + ' ' + item.level_text + '</span></td>' +
                    '<td>' + (item.elevated ? '<span class="badge badge-elevated">🛡️ yes</span>' : '<span style="color:var(--text-muted)">no</span>') +
                        (item.atom_id !== null ? '<div style="margin-top: 3px; font-size: 10.5px;"><a href="/atoms?atom=' + item.atom_id + '" target="_blank" title="Open the atom in ShowAtoms" style="color: var(--accent);">atom ' + item.atom_id + '</a></div>' : '') + '</td>' +
                    '<td>' +
                        '<div><span class="code-snippet">' + item.executable + ' ' + item.script + '</span></div>' +
                        paramsHtml +
                    '</td>' +
                    '<td>' + (item.trampoline ? '<span class="code-snippet">' + item.trampoline + '</span>' : '<span style="color:var(--text-muted)">-</span>') + '</td>' +
                    '<td style="text-align: center;"><span class="badge badge-primary" style="font-size: 11px;">' + item.call_count + '</span></td>' +
                    '<td>' + (item.last_called_at ? '<div style="font-size: 11px; font-family: var(--font-mono);">' + item.last_called_at + '</div>' + (item.last_duration_ms ? '<div style="font-size: 10px; color: var(--text-secondary);">' + item.last_duration_ms + ' ms</div>' : '') : '<span style="color:var(--text-muted)">-</span>') + '</td>' +
                    '<td style="text-align: center;"><button class="btn btn-copy" onclick="copyCmd(\'' + item.intent + '\')">📋 Copy</button></td>';

                tbody.appendChild(tr);
            });

            document.getElementById('intent-count').textContent = filtered.length + ' / ' + allItems.length + ' Intents';
        }

        function applyFilters() {
            renderTable();
        }

        function resetAllFilters() {
            document.getElementById('global-search').value = '';
            document.getElementById('col-filter-intent').value = '';
            document.getElementById('col-filter-goal').value = '';
            document.getElementById('col-filter-group').value = '';
            document.getElementById('col-filter-category').value = '';
            document.getElementById('col-filter-audience').value = '';
            document.getElementById('col-filter-level').value = '';
            document.getElementById('col-filter-elevated').value = '';
            document.getElementById('col-filter-script').value = '';
            document.getElementById('col-filter-trampoline').value = '';
            document.getElementById('col-filter-calls').value = '';
            document.getElementById('col-filter-lastcalled').value = '';
            renderTable();
        }

        function copyCmd(key) {
            const item = rawIntents[key];
            if (!item) return;
            const cmd = item.trampoline ? item.trampoline : (item.executable + ' ' + item.script);
            navigator.clipboard.writeText(cmd).then(() => {
                showToast('✓ Copied: ' + cmd);
            }).catch(() => {
                // fallback
                prompt('Copy command:', cmd);
            });
        }

        function showToast(msg) {
            const toast = document.getElementById('toast');
            toast.textContent = msg;
            toast.style.display = 'block';
            toast.style.opacity = '1';
            setTimeout(() => {
                toast.style.opacity = '0';
                setTimeout(() => { toast.style.display = 'none'; }, 300);
            }, 2500);
        }

        function openHelpModal() {
            document.getElementById('help-modal').style.display = 'flex';
        }

        function closeHelpModal(e) {
            if (!e || e.target.id === 'help-modal' || e.target.classList.contains('modal-close')) {
                document.getElementById('help-modal').style.display = 'none';
            }
        }

        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                closeHelpModal();
            }
        });

        function goToTools() {
            if (window.location.protocol === 'file:') {
                window.location.href = 'SHOW_TOOLS.html';
            } else {
                window.location.href = '/tools';
            }
        }

        function goToHub() {
            if (window.location.protocol === 'file:') {
                window.location.href = 'CM_CONTROL_HUB.html';
            } else {
                window.location.href = '/hub';
            }
        }

        function toggleTheme() {
            const current = document.documentElement.getAttribute('data-theme');
            const next = current === 'light' ? 'dark' : 'light';
            document.documentElement.setAttribute('data-theme', next);
            localStorage.setItem('lcm_theme', next);
        }

        const savedTheme = localStorage.getItem('lcm_theme') || 'dark';
        document.documentElement.setAttribute('data-theme', savedTheme);

        initDropdowns();
        updateSortIcons();
        renderTable();

        // CRP-382 S4: live data; the revision adapter (lcm-display-freshness.js) hands over the data service payload
        window.LcmDisplayApply = async function (html) {
            const node = new DOMParser().parseFromString(html, 'text/html').querySelector('script#lcm-display-data');
            const payload = node ? JSON.parse(node.textContent) : {};
            if (!payload.intents || typeof payload.intents.intents !== 'object') throw new Error('Intents payload is malformed.');
            store = payload.intents;
            rawIntents = store.intents || {};
            allItems = toItems(rawIntents);
            initDropdowns();
            renderTable();
        };
    </script>
</body>
</html>
"@

[System.IO.File]::WriteAllText($outputHtmlPath, $htmlContent, [System.Text.UTF8Encoding]::new($false))
Write-Host "Generated HTML Tool Intents Dashboard: $outputHtmlPath" -ForegroundColor Green

if (-not $NoLaunch) {
  # CRP-382 S4: through the daemon (live data needs the served page), not the file
  Import-Module -Name (Join-Path $inventoryRoot 'modules\LcmStandardDisplay.psm1') -Force
  Open-LcmStandardDisplay -DisplayId tool_intents
}
