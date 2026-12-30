<#
.SYNOPSIS
  Consolidates and exports all active LCM rules and governance files into a unified markdown artifact.
.DESCRIPTION
  Module: Export-LCMRules
  Purpose: Aggregates, cleans, and structures all authoritative LCM governance policies from
           .agents/rules/, AGENTS.md, and GEMINI.md into a single consolidated markdown artifact
           optimized for Gemini Gems, Google Drive synchronization, and model context initialization.
           Supports 1-click clipboard export (-ToClipboard) and multi-destination saving.
           Conforms to RULE-PS-008 (Metadata Headers), RULE-PS-009 (Audit Logging), and RULE-PS-010 (CLI Help).
  Path: tools/Export-LCMRules.ps1
  Implementation Choices (BUG-401): every canonical rule file is exported. The ordered section list names all
  21 files; any further *.md in .agents/rules is appended in section 5 with a WARN, so a new rule file can
  never be dropped silently (RULE-LCM-013). The export header states the LCM baseline from
  LCM_AI/.agents/version.json next to the exporter version.
  Authors: Rolf, LCM_AI Governance, Claude
  Version: 11.0.0
  Date: 2026-12-30 19:58:10
.PARAMETER OutputPath
  Target file path for the consolidated markdown artifact. Defaults to LCM_AI/docs/LCM_Rules_Gemini_Export.md.
.PARAMETER ToClipboard
  Copies the consolidated governance rules directly to the Windows clipboard for instant pasting (Aliases: -c, -CopyToClipboard).
.PARAMETER GoogleDrivePath
  Optional mirror directory path (e.g. Google Drive sync folder).
.PARAMETER LogFile
  Custom log file destination. Defaults to tools/logs/Export-LCMRules-yyyyMMdd_HHmmss.log.
.PARAMETER Help
  Displays this comprehensive parameter reference and usage instructions (Aliases: -h, -?).
.EXAMPLE
  pwsh tools/Export-LCMRules.ps1 -h
.EXAMPLE
  pwsh tools/Export-LCMRules.ps1 -ToClipboard
.EXAMPLE
  pwsh tools/Export-LCMRules.ps1 -OutputPath "D:\GoogleDrive\LCM_Rules.md"
#>

[CmdletBinding()]
param(
  [string]$OutputPath = "",
  
  [Alias('c', 'CopyToClipboard')]
  [switch]$ToClipboard,

  [string]$GoogleDrivePath = "",

  [string]$LogFile = "",

  [Alias('h', '?')]
  [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$scriptVersion = "10.2.2"
$scriptName = "Export-LCMRules"

# ------------------------------------------------------------------------------
# 0. Help Handler (-h / -Help / -?) per RULE-PS-010
# ------------------------------------------------------------------------------
if ($Help) {
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host " LCM RULES CONSOLIDATION & GEMINI EXPORTER (v$($scriptVersion))" -ForegroundColor Cyan
  Write-Host "==========================================================================" -ForegroundColor Cyan
  Write-Host "SYNOPSIS:" -ForegroundColor Yellow
  Write-Host "  Consolidates every canonical LCM rule file (.agents/rules/*.md), AGENTS.md, and GEMINI.md"
  Write-Host "  into a clean, unified markdown artifact for Gemini Gems and cloud sync."
  Write-Host ""
  Write-Host "USAGE:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Export-LCMRules.ps1 [-ToClipboard] [-OutputPath <Path>] [-GoogleDrivePath <Path>] [-h]"
  Write-Host ""
  Write-Host "PARAMETERS:" -ForegroundColor Yellow
  Write-Host "  -ToClipboard, -c  : Copies the consolidated ruleset directly into the Windows clipboard."
  Write-Host "  -OutputPath <str> : Destination file path (Default: LCM_AI/docs/LCM_Rules_Gemini_Export.md)."
  Write-Host "  -GoogleDrivePath  : Optional mirror file path in local Google Drive sync directory."
  Write-Host "  -LogFile <str>    : Custom log file destination."
  Write-Host "  -h, -Help, -?     : Displays this parameter reference."
  Write-Host ""
  Write-Host "EXAMPLES:" -ForegroundColor Yellow
  Write-Host "  pwsh tools/Export-LCMRules.ps1 -ToClipboard"
  Write-Host "  pwsh tools/Export-LCMRules.ps1 -OutputPath 'D:\Backup\LCM_Rules.md'"
  Write-Host "==========================================================================" -ForegroundColor Cyan
  return
}

# ------------------------------------------------------------------------------
# 1. Initialize Logging Context per RULE-PS-009
# ------------------------------------------------------------------------------
$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
$lcdRoot = Join-Path $workspaceRoot 'LCM_Inventory'
$toolsDir = Join-Path $lcdRoot 'tools'
$logDir = Join-Path $lcdRoot 'data\logs\lcm'
if (-not (Test-Path -Path $logDir)) {
  New-Item -Path $logDir -ItemType Directory -Force | Out-Null
}

if ([string]::IsNullOrWhiteSpace($LogFile)) {
  $timestampStr = (Get-Date).ToString("yyyyMMdd_HHmmss")
  $LogFile = Join-Path $logDir "$($scriptName)-$($timestampStr).log"
}
$script:ActiveLogFile = $LogFile

Import-Module -Name (Join-Path $PSScriptRoot '..\..\LCM_Shared\Modules\Logging.psm1')  # CRP-487

Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "==========================================================================" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " LCM RULES CONSOLIDATION & GEMINI EXPORTER (v$($scriptVersion))" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Log File : $($LogFile)" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Date     : $((Get-Date).ToString('yyyy-MM-dd HH:mm:ss')) | Host: $($env:COMPUTERNAME)" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "==========================================================================" -Level INFO

# Default output paths
if ([string]::IsNullOrWhiteSpace($OutputPath)) {
  $docsDir = Join-Path $workspaceRoot "LCM_AI\docs"
  if (-not (Test-Path -Path $docsDir)) {
    New-Item -Path $docsDir -ItemType Directory -Force | Out-Null
  }
  $OutputPath = Join-Path $docsDir "LCM_Rules_Gemini_Export.md"
}

$rulesDir = Join-Path $workspaceRoot "LCM_AI\.agents\rules"
if (-not (Test-Path -Path $rulesDir)) {
  $rulesDir = Join-Path $workspaceRoot ".agents\rules"
}
if (-not (Test-Path -Path $rulesDir)) {
  $errMsg = "Canonical rules directory not found in LCM_AI\.agents\rules or .agents\rules"
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message $errMsg -Level ERROR
  throw $errMsg
}

# ------------------------------------------------------------------------------
# 2. Define Logical Rule Order & Tier Hierarchy
# ------------------------------------------------------------------------------
$orderedRuleFiles = @(
  # Tier 1: Core Authority, Invariants & Security
  @{ Section = "1. Core Governance, Invariants & Security"; File = "RuleAuthority.md" },
  @{ Section = "1. Core Governance, Invariants & Security"; File = "GoalFirstDesignPolicy.md" },
  @{ Section = "1. Core Governance, Invariants & Security"; File = "InvariantRules.md" },
  @{ Section = "1. Core Governance, Invariants & Security"; File = "ElevationPolicy.md" },
  @{ Section = "1. Core Governance, Invariants & Security"; File = "LanguagePolicy.md" },
  @{ Section = "1. Core Governance, Invariants & Security"; File = "RepositoryContextPolicy.md" },

  # Tier 2: Proposal & Review Flow
  @{ Section = "2. Proposal, Review & Commit Lifecycle"; File = "ProposalReviewFlowPolicy.md" },
  @{ Section = "2. Proposal, Review & Commit Lifecycle"; File = "ReviewCommitGovernancePolicy.md" },
  @{ Section = "2. Proposal, Review & Commit Lifecycle"; File = "MethodEfficiencyPolicy.md" },
  @{ Section = "2. Proposal, Review & Commit Lifecycle"; File = "AnalysisGovernancePolicy.md" },
  @{ Section = "2. Proposal, Review & Commit Lifecycle"; File = "DecisionCascadeGovernancePolicy.md" },

  # Tier 3: Code & Scripting Standards
  @{ Section = "3. Language & Coding Standards"; File = "PowerShellStandardsPolicy.md" },
  @{ Section = "3. Language & Coding Standards"; File = "PowerShellRules.md" },
  @{ Section = "3. Language & Coding Standards"; File = "PythonRules.md" },
  @{ Section = "3. Language & Coding Standards"; File = "CMDRules.md" },
  @{ Section = "3. Language & Coding Standards"; File = "JsonRules.md" },
  @{ Section = "3. Language & Coding Standards"; File = "GoRules.md" },
  @{ Section = "3. Language & Coding Standards"; File = "DisplayStandardsPolicy.md" },

  # Tier 4: Documentation & Subsystem Architecture
  @{ Section = "4. Documentation & Subsystem Architecture"; File = "DocumentationStandardsPolicy.md" },
  @{ Section = "4. Documentation & Subsystem Architecture"; File = "SubsystemGovernancePolicy.md" },
  @{ Section = "4. Documentation & Subsystem Architecture"; File = "macro-definitions.md" }
)

# BUG-401: completeness guard - a canonical rule file missing from the list above is still exported
$listedRuleFiles = @($orderedRuleFiles | ForEach-Object { $_.File })
$unlistedRuleFiles = @(Get-ChildItem -LiteralPath $rulesDir -Filter '*.md' -File | Where-Object { $listedRuleFiles -notcontains $_.Name } | Sort-Object Name)
foreach ($ur in $unlistedRuleFiles) {
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Rule file not in the ordered section list, appended to section 5: $($ur.Name)" -Level WARN
  $orderedRuleFiles += @{ Section = "5. Additional Canonical Rules"; File = $ur.Name }
}

# BUG-401: LCM baseline for the export header (authority: LCM_AI/.agents/version.json)
$lcmBaseline = 'unknown'
$versionJsonPath = Join-Path $workspaceRoot 'LCM_AI\.agents\version.json'
if (Test-Path -LiteralPath $versionJsonPath) {
  try { $lcmBaseline = [string](Get-Content -LiteralPath $versionJsonPath -Raw | ConvertFrom-Json).version } catch { $lcmBaseline = 'unknown' }
}

function Clean-MarkdownContent {
  param([string]$RawText)
  
  # Strip YAML frontmatter (--- ... ---)
  $cleaned = $RawText
  if ($cleaned -match '(?s)^---\r?\n.*?\r?\n---\r?\n(.*)$') {
    $cleaned = $matches[1]
  }

  # Strip redundant HTML mirror comments
  $cleaned = $cleaned -replace '(?s)<!-- ===================================================================== -->.*?<!-- ===================================================================== -->\r?\n', ''
  
  return $cleaned.Trim()
}

# ------------------------------------------------------------------------------
# 3. Build Consolidated Markdown Document
# ------------------------------------------------------------------------------
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Aggregating canonical rules from $rulesDir..." -Level INFO

$exportTimestamp = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss")
$sb = [System.Text.StringBuilder]::new()

$sb.AppendLine("# Lifecycle Model (LCM) Authoritative Governance Framework") | Out-Null
$sb.AppendLine("> **Consolidated Master Specification for Gemini AI, Google Drive & Subagents**") | Out-Null
$sb.AppendLine("> *Exported on: $exportTimestamp | Host: $env:COMPUTERNAME | LCM Baseline: $lcmBaseline | Exporter: $scriptVersion*") | Out-Null
$sb.AppendLine("") | Out-Null
$sb.AppendLine("---") | Out-Null
$sb.AppendLine("") | Out-Null

# Table of Contents
$sb.AppendLine("## 📑 Governance Matrix Table of Contents") | Out-Null
$currentSec = ""
$ruleIdx = 1

foreach ($rf in $orderedRuleFiles) {
  if ($rf.Section -ne $currentSec) {
    $currentSec = $rf.Section
    $sb.AppendLine("`n### $currentSec") | Out-Null
  }
  $cleanAnchor = $rf.File.ToLower().Replace('.', '').Replace(' ', '-')
  $sb.AppendLine("- [$ruleIdx. $($rf.File)](#$cleanAnchor)") | Out-Null
  $ruleIdx++
}

$sb.AppendLine("- [$ruleIdx. Workspace AGENTS.md Directive](#workspace-agentsmd-directive)") | Out-Null
$sb.AppendLine("- [$($ruleIdx + 1). Workspace GEMINI.md Directive](#workspace-geminimd-directive)") | Out-Null
$sb.AppendLine("") | Out-Null
$sb.AppendLine("---") | Out-Null
$sb.AppendLine("") | Out-Null

# Append each rule file
$ruleNum = 1
$processedCount = 0
foreach ($rf in $orderedRuleFiles) {
  $filePath = Join-Path $rulesDir $rf.File
  if (Test-Path -Path $filePath) {
    $raw = Get-Content -Path $filePath -Raw -Encoding UTF8
    $cleaned = Clean-MarkdownContent -RawText $raw
    $cleanAnchor = $rf.File.ToLower().Replace('.', '').Replace(' ', '-')
    
    $sb.AppendLine("<a id=`"$cleanAnchor`"></a>") | Out-Null
    $sb.AppendLine("## Rule #$ruleNum`: $($rf.File)") | Out-Null
    $sb.AppendLine("> **Category**: $($rf.Section) | **Canonical Source**: ``.agents/rules/$($rf.File)``") | Out-Null
    $sb.AppendLine("") | Out-Null
    $sb.AppendLine($cleaned) | Out-Null
    $sb.AppendLine("") | Out-Null
    $sb.AppendLine("---") | Out-Null
    $sb.AppendLine("") | Out-Null
    
    $ruleNum++
    $processedCount++
  } else {
    Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Warning: Rule file not found: $($rf.File)" -Level WARN
  }
}

# Append Root AGENTS.md
$agentsMd = Join-Path $workspaceRoot "AGENTS.md"
if (Test-Path -Path $agentsMd) {
  $raw = Get-Content -Path $agentsMd -Raw -Encoding UTF8
  $cleaned = Clean-MarkdownContent -RawText $raw
  $sb.AppendLine('<a id="workspace-agentsmd-directive"></a>') | Out-Null
  $sb.AppendLine("## Rule #$ruleNum`: Root AGENTS.md Directive") | Out-Null
  $sb.AppendLine('> **Canonical Source**: `AGENTS.md` (Root Workspace Controller)') | Out-Null
  $sb.AppendLine("") | Out-Null
  $sb.AppendLine($cleaned) | Out-Null
  $sb.AppendLine("") | Out-Null
  $sb.AppendLine("---") | Out-Null
  $sb.AppendLine("") | Out-Null
  $ruleNum++
  $processedCount++
}

# Append Root GEMINI.md
$geminiMd = Join-Path $workspaceRoot "GEMINI.md"
if (Test-Path -Path $geminiMd) {
  $raw = Get-Content -Path $geminiMd -Raw -Encoding UTF8
  $cleaned = Clean-MarkdownContent -RawText $raw
  $sb.AppendLine('<a id="workspace-geminimd-directive"></a>') | Out-Null
  $sb.AppendLine("## Rule #$ruleNum`: Root GEMINI.md Directive") | Out-Null
  $sb.AppendLine('> **Canonical Source**: `GEMINI.md` (Gemini Directive)') | Out-Null
  $sb.AppendLine("") | Out-Null
  $sb.AppendLine($cleaned) | Out-Null
  $sb.AppendLine("") | Out-Null
}

$finalMarkdown = $sb.ToString()

# ------------------------------------------------------------------------------
# ------------------------------------------------------------------------------
# 4. Save to Output Files & Google Drive Mirrors (.md & .txt formats)
# ------------------------------------------------------------------------------
$outDir = Split-Path -Path $OutputPath -Parent
if (-not (Test-Path -Path $outDir)) {
  New-Item -Path $outDir -ItemType Directory -Force | Out-Null
}

# 4.1 Save Markdown and Plain Text master copies
[System.IO.File]::WriteAllText($OutputPath, $finalMarkdown, [System.Text.Encoding]::UTF8)

$textOutputPath = [System.IO.Path]::ChangeExtension($OutputPath, ".txt")
[System.IO.File]::WriteAllText($textOutputPath, $finalMarkdown, [System.Text.Encoding]::UTF8)

$shortTextPath = Join-Path $outDir "LCM_Rules.txt"
[System.IO.File]::WriteAllText($shortTextPath, $finalMarkdown, [System.Text.Encoding]::UTF8)

Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Saved consolidated rules ($($finalMarkdown.Length) chars, $($processedCount) rules) to: $OutputPath" -Level ACTION
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Saved plain-text Gemini mirror to: $textOutputPath" -Level ACTION

# 4.2 Auto-detect active Google Drive mirror destinations (Authoritative path: D:\GDrive)
$candidateGDrives = [System.Collections.Generic.List[string]]::new()
if (-not [string]::IsNullOrWhiteSpace($GoogleDrivePath)) {
  $candidateGDrives.Add($GoogleDrivePath)
}
if (Test-Path -LiteralPath "D:\GDrive") {
  $candidateGDrives.Add("D:\GDrive\LCM")
  $candidateGDrives.Add("D:\GDrive")
}

$mirroredPaths = [System.Collections.Generic.List[string]]::new()
foreach ($cand in $candidateGDrives) {
  try {
    if (-not (Test-Path -LiteralPath $cand)) { New-Item -Path $cand -ItemType Directory -Force | Out-Null }
      
      # Mirror .md and .txt rules
      $targetRulesMd = Join-Path $cand "LCM_Rules_Gemini_Export.md"
      $targetRulesTxt = Join-Path $cand "LCM_Rules_Gemini_Export.txt"
      $targetShortTxt = Join-Path $cand "LCM_Rules.txt"
      
      [System.IO.File]::WriteAllText($targetRulesMd, $finalMarkdown, [System.Text.Encoding]::UTF8)
      [System.IO.File]::WriteAllText($targetRulesTxt, $finalMarkdown, [System.Text.Encoding]::UTF8)
      [System.IO.File]::WriteAllText($targetShortTxt, $finalMarkdown, [System.Text.Encoding]::UTF8)
      
      $mirroredPaths.Add($targetRulesTxt) | Out-Null
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Mirrored .md and .txt rules to: $cand" -Level ACTION

      # Also mirror the tool catalog as .json and .txt export (exported from tools.db, CRP-358; not a store)
      Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmToolCatalog.psm1')
      $catalogExport = Get-LcmToolStoreDocument -Store catalog -AsJson
      if (-not [string]::IsNullOrWhiteSpace($catalogExport)) {
        $targetCatalogJson = Join-Path $cand "tool_catalog.json"
        $targetCatalogTxt = Join-Path $cand "tool_catalog.txt"
        [System.IO.File]::WriteAllText($targetCatalogJson, $catalogExport, [System.Text.UTF8Encoding]::new($false))
        [System.IO.File]::WriteAllText($targetCatalogTxt, $catalogExport, [System.Text.UTF8Encoding]::new($false))
        Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Mirrored tool_catalog (.json & .txt) to: $cand" -Level ACTION
      }
    } catch {
      Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Notice: Mirror attempt to $cand skipped ($($_.Exception.Message))" -Level DEBUG
    }
}

# ------------------------------------------------------------------------------
# 5. Clipboard Integration (-ToClipboard)
# ------------------------------------------------------------------------------
if ($ToClipboard) {
  Set-Clipboard -Value $finalMarkdown
  Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "Consolidated governance text copied to Windows clipboard (Ready for Gemini Gem paste)!" -Level ACTION
}

# ------------------------------------------------------------------------------
# 6. Authoritative Summary Footer (RULE-PS-009)
# ------------------------------------------------------------------------------
$now = (Get-Date).ToString("yyyy-MM-dd HH:mm:ss.fff")
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "" -Level INFO
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "==========================================================================" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " [SUMMARY] $scriptName (v$($scriptVersion))" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Status        : COMPLETED" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Rules Bundled : $processedCount" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Target Output : $OutputPath" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Clipboard     : $(if ($ToClipboard) { 'COPIED' } else { 'NO' })" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Timestamp     : $now" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message " Log File      : $LogFile" -Level SUMMARY
Write-LogMessage -LogFile $script:ActiveLogFile -HostStyle Report -ShowDetails -Message "==========================================================================" -Level SUMMARY

