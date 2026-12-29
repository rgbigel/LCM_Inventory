# =====================================================================
# ProposalCatalogData.psm1 - LCM governance catalog accessor (model)
# =====================================================================
# Module: ProposalCatalogData
# Purpose: Reads the item kinds (CRP / BUG defaults) and the document templates of proposals.db through
#          tools/lcm_catalog_tables.py and fills template placeholders; ProposalManager and LcmAppCatalog take their
#          defaults and scaffold texts from here instead of holding them as code.
# Path: LCM_Inventory/modules/ProposalCatalogData.psm1
# Authors: Rolf, Claude
# Version: 10.8.1
# Date: 2026-12-14 00:00:00
# Implementation Choices (CRP-398 T2 / T3): item_kinds and document_templates live in the live proposals.db; a template is
#          a Markdown file under docs/DataDesign-Proposals/blobs/templates/ (frontmatter template_id + kind, linked both
#          ways with its row); its body is the text after the frontmatter without the final newline. Placeholders are
#          {{Name}}; they are filled in one pass (a value is never scanned again) and a placeholder without a value
#          stops the scaffold (no silent gap). The export is cached per write time of proposals.db.
# Caveats: kinds and templates always come from this repository's live proposals.db, also for sandbox workspaces and
#          redirected ledgers (they are governance data, not ledger data).
# =====================================================================

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
$script:LcmCatalogCache = $null

function Get-LcmCatalogToolPaths {
    [CmdletBinding()]
    param()
    $inventoryRoot = Split-Path -Path $PSScriptRoot -Parent
    if (-not (Get-Command -Name 'Get-LcmRuntimePath' -ErrorAction SilentlyContinue)) {
        Import-Module -Name (Join-Path $PSScriptRoot 'LcmRuntimeAtoms.psm1')
    }
    return [pscustomobject]@{
        Python = Get-LcmRuntimePath -Key 'python'
        Tool   = Join-Path $inventoryRoot 'tools\lcm_catalog_tables.py'
        Db     = Join-Path $inventoryRoot 'data\proposals\proposals.db'
    }
}

function Get-LcmGovernanceCatalog {
    # CRP-398: item kinds and template rows of the live proposals.db (cached per database write time).
    [CmdletBinding()]
    param()
    $paths = Get-LcmCatalogToolPaths
    $stamp = (Get-Item -LiteralPath $paths.Db).LastWriteTimeUtc.Ticks
    $cache = Get-Variable -Name 'LcmCatalogCache' -Scope Script -ValueOnly -ErrorAction SilentlyContinue
    if ($null -ne $cache -and $cache.Stamp -eq $stamp) { return $cache.Value }
    $text = @(& $paths.Python -I $paths.Tool --action export 2>&1)
    if (0 -ne $LASTEXITCODE) { throw ('Governance catalog export failed (exit {0}): {1}' -f $LASTEXITCODE, ($text -join ' | ')) }
    $value = ($text | Where-Object { $_ -is [string] }) -join "`n" | ConvertFrom-Json -AsHashtable
    $script:LcmCatalogCache = @{ Stamp = (Get-Item -LiteralPath $paths.Db).LastWriteTimeUtc.Ticks; Value = $value }
    return $value
}

function Get-LcmItemKind {
    # Defaults of an item kind (CRP, BUG): id_prefix, default_priority, flow_mode, always_proceed, bundle_kind.
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)] [string]$Kind)
    $kinds = (Get-LcmGovernanceCatalog).item_kinds
    if (-not $kinds.ContainsKey($Kind)) {
        throw ("Unknown item kind '{0}'; item_kinds holds: {1}." -f $Kind, (@($kinds.Keys) -join ', '))
    }
    return [pscustomobject]$kinds[$Kind]
}

function Get-LcmDocumentTemplate {
    # Body of a document template (text after the frontmatter, without the final newline).
    [CmdletBinding()]
    param([Parameter(Mandatory = $true)] [string]$TemplateId)
    $templates = (Get-LcmGovernanceCatalog).document_templates
    if (-not $templates.ContainsKey($TemplateId)) { throw "Unknown document template '$TemplateId' (document_templates)." }
    $path = [string]$templates[$TemplateId].full_path
    $content = [IO.File]::ReadAllText($path, [Text.UTF8Encoding]::new($false))
    if (-not $content.StartsWith("---`n")) { throw "Template file without frontmatter: $path" }
    $end = $content.IndexOf("`n---`n", 3)
    if ($end -lt 0 -or -not $content.EndsWith("`n")) { throw "Template file malformed: $path" }
    $meta = $content.Substring(4, $end - 4)
    if ($meta -notmatch ('(?m)^template_id:\s*' + [regex]::Escape($TemplateId) + '\s*$')) {
        throw "Template file $path does not name template_id '$TemplateId' (two-way link broken)."
    }
    $body = $content.Substring($end + 5)
    return $body.Substring(0, $body.Length - 1)
}

function Expand-LcmDocumentTemplate {
    # Fills the {{Name}} placeholders of a template in one pass; a placeholder without a value throws.
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true)] [string]$TemplateId,
        [Parameter(Mandatory = $true)] [hashtable]$Values
    )
    $body = Get-LcmDocumentTemplate -TemplateId $TemplateId
    $missing = @([regex]::Matches($body, '\{\{([A-Za-z]+)\}\}') | ForEach-Object { $_.Groups[1].Value } |
        Where-Object { -not $Values.ContainsKey($_) } | Select-Object -Unique)
    if ($missing.Count -gt 0) {
        throw ("Template '{0}' needs value(s) for: {1}." -f $TemplateId, ($missing -join ', '))
    }
    $evaluator = [System.Text.RegularExpressions.MatchEvaluator] {
        param($match)
        return [string]$Values[$match.Groups[1].Value]
    }
    return [regex]::Replace($body, '\{\{([A-Za-z]+)\}\}', $evaluator)
}

Export-ModuleMember -Function Get-LcmGovernanceCatalog, Get-LcmItemKind, Get-LcmDocumentTemplate, Expand-LcmDocumentTemplate
