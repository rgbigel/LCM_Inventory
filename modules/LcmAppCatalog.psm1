# =====================================================================
# LcmAppCatalog.psm1 - LCM App-centric catalog (RULE-DOC-007)
# =====================================================================
# Module: LcmAppCatalog
# Purpose: App catalog of the workspace: discovery of App slices in the tripartite docs (Get-LcmApps), the catalog tables
#          apps / app_constituents / app_contracts of proposals.db (Sync-LcmAppCatalog, Get-LcmAppCatalog), App
#          scaffolding (New-LcmApp), slicing of in-document Apps into directories (Split-LcmAppDocs), the active App
#          context (Set-ActiveAppContext) and the catalog display (Format-LcmAppsTable).
# Path: LCM_Inventory/modules/LcmAppCatalog.psm1
# Authors: Rolf, Claude, LCM_AI Engine
# Version: 11.0.0
# Date: 2026-12-29 18:45:17
# Implementation Choices (CRP-398 T4): moved out of ProposalManager.psm1 (a second domain in the ledger module). The
#          catalog store is the table set apps / app_constituents / app_contracts in proposals.db (tools/lcm_catalog_tables.py),
#          data/catalog/apps.json is retired; a scan replaces the rows of the scanned repositories only. Scaffold texts
#          are document templates (ProposalCatalogData.psm1). Depends on ProposalManager (ledger store, active context,
#          implementation eligibility) in one direction only.
# =====================================================================

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'
Import-Module -Name (Join-Path $PSScriptRoot 'ProposalManager.psm1')
Import-Module -Name (Join-Path $PSScriptRoot 'ProposalCatalogData.psm1')

function Get-LcmAppCatalogDbPath {
    # The catalog lives in the proposals.db of the workspace (sandbox workspaces keep their own database).
    [CmdletBinding()]
    param([string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))))
    return (Join-Path $WorkspaceRoot 'LCM_Inventory\data\proposals\proposals.db')
}

function Invoke-LcmAppCatalogTool {
    # Runs tools/lcm_catalog_tables.py on the workspace's proposals.db; returns the JSON result as an object.
    [CmdletBinding()]
    param(
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))),
        [Parameter(Mandatory = $true)] [ValidateSet('import-apps', 'export-apps')] [string]$Action,
        [object]$InputDocument,
        [string[]]$Repo = @()
    )
    if (-not (Get-Command -Name 'Get-LcmRuntimePath' -ErrorAction SilentlyContinue)) {
        Import-Module -Name (Join-Path $PSScriptRoot 'LcmRuntimeAtoms.psm1')
    }
    $tool = Join-Path (Split-Path -Path $PSScriptRoot -Parent) 'tools\lcm_catalog_tables.py'
    $arguments = @('-I', $tool, '--action', $Action, '--db-path', (Get-LcmAppCatalogDbPath -WorkspaceRoot $WorkspaceRoot))
    foreach ($name in $Repo) { $arguments += @('--repo', $name) }
    $inputPath = $null
    try {
        if ($null -ne $InputDocument) {
            $inputPath = Join-Path ([IO.Path]::GetTempPath()) ('lcm-app-scan-{0}.json' -f [guid]::NewGuid().ToString('N'))
            [IO.File]::WriteAllText($inputPath, ($InputDocument | ConvertTo-Json -Depth 8), [Text.UTF8Encoding]::new($false))
            $arguments += @('--input', $inputPath)
        }
        $output = @(& (Get-LcmRuntimePath -Key 'python') @arguments 2>&1)
        if (0 -ne $LASTEXITCODE) { throw ('App catalog {0} failed (exit {1}): {2}' -f $Action, $LASTEXITCODE, ($output -join ' | ')) }
        return (($output | Where-Object { $_ -is [string] -and $_ -notmatch '^\[BACKUP\]' }) -join "`n" | ConvertFrom-Json)
    } finally {
        if ($inputPath -and [IO.File]::Exists($inputPath)) { [IO.File]::Delete($inputPath) }
    }
}

function Get-LcmAppCatalog {
    # CRP-398 T4: the stored App catalog (former apps.json shape: title, updated_at, total_apps, apps).
    [CmdletBinding()]
    param(
        [string]$Repo = '',
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )
    $repos = @(if ($Repo) { $Repo })
    return (Invoke-LcmAppCatalogTool -WorkspaceRoot $WorkspaceRoot -Action 'export-apps' -Repo $repos)
}
function Set-ActiveAppContext {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false, Position = 0)]
        [string]$Context = '',

        [Parameter(Mandatory = $false)]
        [string]$Repo = '',

        [Parameter(Mandatory = $false)]
        [string]$Details = '',

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    $store = Get-ProposalStore
    $trimmed = if ($Context) { $Context.Trim() } else { '' }

    if ([string]::IsNullOrWhiteSpace($trimmed) -or $trimmed -in @('clear', 'reset', 'none', 'null')) {
        $store | Add-Member -NotePropertyName 'active_context' -NotePropertyValue $null -Force
        Set-ProposalStore -Store $store

        $wiDataDir = (Split-Path -Path (Split-Path -Path (Get-ProposalStorePath) -Parent) -Parent)
        $sessionDir = Join-Path $wiDataDir 'session_state'
        if (-not (Test-Path $sessionDir)) { New-Item -ItemType Directory -Path $sessionDir -Force | Out-Null }
        $sessionFile = Join-Path $sessionDir 'active_session.json'
        @{
            active_context = $null
            updated_at     = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
        } | ConvertTo-Json -Depth 3 | Set-Content -Path $sessionFile -Encoding UTF8

        Write-Host "Active App Context cleared. Current focus: 🏛️ Master Architecture (Governing All Apps)." -ForegroundColor Green
        return $null
    }

    if ($trimmed -in @('Master', 'Architecture', 'Base', 'Root', '0', 'App: 0', 'A0')) {
        $targetRepo = if ($Repo) { $Repo } else { 'LCM_AI' }
        $appId = if ($trimmed -eq 'Architecture') { 'Architecture' } else { 'Master' }
        $appTitle = if ($trimmed -eq 'Architecture') { 'Foundational Tripartite Architecture' } else { 'Master Tripartite Architecture (Governing All Apps)' }
        $ctxObj = [ordered]@{
            app_id     = $appId
            app_number = 0
            app_title  = $appTitle
            repo       = $targetRepo
            set_at     = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
            details    = $Details
        }
        $store | Add-Member -NotePropertyName 'active_context' -NotePropertyValue ([PSCustomObject]$ctxObj) -Force
        Set-ProposalStore -Store $store

        $wiDataDir = (Split-Path -Path (Split-Path -Path (Get-ProposalStorePath) -Parent) -Parent)
        $sessionDir = Join-Path $wiDataDir 'session_state'
        if (-not (Test-Path $sessionDir)) { New-Item -ItemType Directory -Path $sessionDir -Force | Out-Null }
        $sessionFile = Join-Path $sessionDir 'active_session.json'
        @{
            active_context = $ctxObj
            updated_at     = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
        } | ConvertTo-Json -Depth 3 | Set-Content -Path $sessionFile -Encoding UTF8

        Write-Host ("Active App Context set to: 🏛️ Master Architecture (Governing All Apps) [{0}]" -f $targetRepo) -ForegroundColor Green
        return [PSCustomObject]$ctxObj
    }

    # Normalize App identifier: 'A1', '1', 'App: 1', 'App 1', 'App: 1 - Title'
    $appNum = $null
    $appTitle = ''
    if ($trimmed -match '^(?i)(?:App:?\s*|A)?(\d+)(?:\s*-\s*(.+))?$') {
        $appNum = [int]$Matches[1]
        if ($Matches.Count -ge 3 -and $Matches[2]) {
            $appTitle = $Matches[2].Trim()
        }
    }

    $appId = if ($null -ne $appNum) { "App: $appNum" } else { $trimmed }

    # If title wasn't passed in context string, look up in catalog or tripartite docs
    $targetRepo = if ($Repo) { $Repo } else { 'LCM_AI' }
    if ([string]::IsNullOrWhiteSpace($appTitle) -and $null -ne $appNum) {
        $catalog = @(Get-LcmApps -Repo $targetRepo -WorkspaceRoot $WorkspaceRoot)
        $found = @($catalog | Where-Object { $_.number -eq $appNum })
        if ($found.Count -gt 0) {
            $appTitle = $found[0].title
        }
    }

    $ctxObj = [ordered]@{
        app_id     = $appId
        app_number = $appNum
        app_title  = $appTitle
        repo       = $targetRepo
        set_at     = (Get-Date).ToString('yyyy-MM-dd HH:mm:ss')
        details    = $Details
    }

    $store | Add-Member -NotePropertyName 'active_context' -NotePropertyValue ([PSCustomObject]$ctxObj) -Force
    Set-ProposalStore -Store $store

    $wiDataDir = (Split-Path -Path (Split-Path -Path (Get-ProposalStorePath) -Parent) -Parent)
    $sessionDir = Join-Path $wiDataDir 'session_state'
    if (-not (Test-Path $sessionDir)) { New-Item -ItemType Directory -Path $sessionDir -Force | Out-Null }
    $sessionFile = Join-Path $sessionDir 'active_session.json'
    @{
        active_context = $ctxObj
        updated_at     = (Get-Date).ToString('yyyy-MM-ddTHH:mm:sszzz')
    } | ConvertTo-Json -Depth 3 | Set-Content -Path $sessionFile -Encoding UTF8

    $displayTitle = if ($appTitle) { " - $appTitle" } else { '' }
    Write-Host ("Active App Context set to: {0}{1} [{2}]" -f $appId, $displayTitle, $targetRepo) -ForegroundColor Green
    return [PSCustomObject]$ctxObj
}

function Get-LcmApps {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [string]$Repo = '',

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    $targetRepos = @()
    if ($Repo) {
        $rPath = Join-Path $WorkspaceRoot $Repo
        if (Test-Path $rPath) {
            $targetRepos += [PSCustomObject]@{ Name = $Repo; Path = $rPath }
        }
    } else {
        $dirs = Get-ChildItem -Path $WorkspaceRoot -Directory | Where-Object { 
            (Test-Path (Join-Path $_.FullName 'docs')) -or (Test-Path (Join-Path $_.FullName '.git'))
        }
        foreach ($d in $dirs) {
            $targetRepos += [PSCustomObject]@{ Name = $d.Name; Path = $d.FullName }
        }
    }

    $allApps = @()

    foreach ($r in $targetRepos) {
        $docsDir = Join-Path $r.Path 'docs'
        if (!(Test-Path $docsDir)) {
            continue
        }
        $archPath = Join-Path $docsDir 'Architecture.md'
        $implPath = Join-Path $docsDir 'Implementation.md'
        $reqPath  = Join-Path $docsDir 'Requirements.md'

        $archOk = Test-Path $archPath
        $implOk = Test-Path $implPath
        $reqOk  = Test-Path $reqPath

        # 0. Include Master Tripartite Architecture Entry for the repository
        if ($archOk -or $implOk -or $reqOk) {
            $masterTitle = "Master Tripartite Architecture (Governing All Apps)"
            if ($archOk) {
                $topLines = @(Get-Content -Path $archPath -TotalCount 5 -Encoding UTF8 | Where-Object { $_ -match '^#\s+' })
                if ($topLines.Count -gt 0 -and $topLines[0] -match '^#\s+(.+)$') {
                    $rawH1 = $Matches[1].Trim()
                    if ($rawH1 -notmatch '(?i)App:') {
                        $masterTitle = "Master Architecture - $rawH1"
                    }
                }
            }

            $masterEntry = [ordered]@{
                id           = 'Master'
                number       = 0
                title        = $masterTitle
                repo         = $r.Name
                doc_layout   = 'MasterRoot'
                directory    = 'docs/'
                arch_defined = $archOk
                req_defined  = $reqOk
                impl_defined = $implOk
                is_master    = $true
                constituents = @()
            }
            $allApps += [PSCustomObject]$masterEntry
        }

        $appMap = @{}

        # 1. Scan directory-separated App documents under docs/App#*/ or legacy docs/App-*/
        $appsSubDirs = @()
        if (Test-Path $docsDir) {
            $directAppDirs = @(Get-ChildItem -Path $docsDir -Directory | Where-Object { $_.Name -match '^(?i)App[#-]?\d+' -and $_.Name -ne 'apps' })
            $appsSubDirs += $directAppDirs
            $appsBaseDir = Join-Path $docsDir 'apps'
            if (Test-Path $appsBaseDir) {
                $appsSubDirs += @(Get-ChildItem -Path $appsBaseDir -Directory)
            }
        }

        foreach ($sd in $appsSubDirs) {
            $num = $null
            $folderTitle = ''
            if ($sd.Name -match '^(?i)App[#-]?(\d+)(?:-(.*))?$') {
                $num = [int]$Matches[1]
                if ($Matches.Count -ge 3 -and $Matches[2]) { $folderTitle = $Matches[2].Trim() }
            } elseif ($sd.Name -match '^\d+$') {
                $num = [int]$sd.Name
            }

            if ($null -ne $num) {
                $subArch = Join-Path $sd.FullName 'Architecture.md'
                $subReq  = Join-Path $sd.FullName 'Requirements.md'
                $subImpl = Join-Path $sd.FullName 'Implementation.md'

                $archOk = Test-Path $subArch
                $reqOk  = Test-Path $subReq
                $implOk = Test-Path $subImpl

                $title = if ($folderTitle) { $folderTitle } else { "App $num" }

                # Extract title from Architecture.md or Implementation.md if available
                if ($archOk) {
                    $firstLine = (Get-Content -Path $subArch -TotalCount 5 -Encoding UTF8 | Where-Object { $_ -match '^#\s+' } | Select-Object -First 1)
                    if ($firstLine -match '(?i)^#\s+(?:App:\s*\d+\s*-\s*)?(.+?)(?:\s+Architecture)?$') {
                        $title = $Matches[1].Trim()
                    }
                }

                $constituents = @()
                if ($implOk) {
                    $implContent = Get-Content -Path $subImpl -Raw -Encoding UTF8
                    $implLines = $implContent -split '\r?\n'
                    $inManifest = $false
                    foreach ($line in $implLines) {
                        if ($line -match '(?i)Constituent Manifest') {
                            $inManifest = $true
                        } elseif ($inManifest -and $line -match '^\|\s*([^\|]+)\|\s*([^\|]+)\|\s*([^\|]+)\|\s*([^\|]+)\|') {
                            $cPath = $Matches[1].Trim()
                            $cRole = $Matches[2].Trim()
                            $cEntry = $Matches[3].Trim()
                            $cTest = $Matches[4].Trim()
                            if ($cPath -notmatch '^:?-+:?$' -and $cPath -notmatch '(?i)Relative Path' -and $cPath -notmatch '^[\|\s:-]+$') {
                                $constituents += [PSCustomObject]@{
                                    Path        = $cPath
                                    Role        = $cRole
                                    Entrypoints = $cEntry
                                    TestSuite   = $cTest
                                }
                            }
                        } elseif ($line -match '^#{2,3}\s+' -and $inManifest) {
                            $inManifest = $false
                        }
                    }
                }

                $relDir = $sd.FullName.Substring($r.Path.Length).TrimStart('\', '/')
                $appMap[$num] = [ordered]@{
                    id           = "App: $num"
                    number       = $num
                    title        = $title
                    repo         = $r.Name
                    doc_layout   = 'Directory'
                    directory    = $relDir
                    arch_defined = $archOk
                    req_defined  = $reqOk
                    impl_defined = $implOk
                    constituents = $constituents
                }
            }
        }

        # 2. Scan in-document sections from root Architecture.md
        if (Test-Path $archPath) {
            $archLines = Get-Content -Path $archPath -Encoding UTF8
            foreach ($line in $archLines) {
                if ($line -match '(?i)^#{2,3}\s+App:\s*(\d+)\s*-\s*(.+)$') {
                    $num = [int]$Matches[1]
                    $title = $Matches[2].Trim()
                    if (-not $appMap.ContainsKey($num)) {
                        $appMap[$num] = [ordered]@{
                            id           = "App: $num"
                            number       = $num
                            title        = $title
                            repo         = $r.Name
                            doc_layout   = 'InDocument'
                            directory    = 'docs/'
                            arch_defined = $true
                            req_defined  = $false
                            impl_defined = $false
                            constituents = @()
                        }
                    } else {
                        $appMap[$num].arch_defined = $true
                    }
                }
            }
        }

        # 3. Scan in-document sections from root Requirements.md
        if (Test-Path $reqPath) {
            $reqLines = Get-Content -Path $reqPath -Encoding UTF8
            foreach ($line in $reqLines) {
                if ($line -match '(?i)^#{2,3}\s+App:\s*(\d+)') {
                    $num = [int]$Matches[1]
                    if ($appMap.ContainsKey($num)) {
                        $appMap[$num].req_defined = $true
                    } else {
                        $title = if ($line -match '(?i)^#{2,3}\s+App:\s*\d+\s*-\s*(.+)$') { $Matches[1].Trim() } else { "App $num" }
                        $appMap[$num] = [ordered]@{
                            id           = "App: $num"
                            number       = $num
                            title        = $title
                            repo         = $r.Name
                            doc_layout   = 'InDocument'
                            directory    = 'docs/'
                            arch_defined = $false
                            req_defined  = $true
                            impl_defined = $false
                            constituents = @()
                        }
                    }
                }
            }
        }

        # 4. Scan in-document sections from root Implementation.md
        if (Test-Path $implPath) {
            $implContent = Get-Content -Path $implPath -Raw -Encoding UTF8
            $implLines = $implContent -split '\r?\n'
            $currentAppNum = $null
            $inManifest = $false

            foreach ($line in $implLines) {
                if ($line -match '(?i)^#{2,3}\s+App:\s*(\d+)') {
                    $currentAppNum = [int]$Matches[1]
                    $inManifest = $false
                    if ($appMap.ContainsKey($currentAppNum)) {
                        $appMap[$currentAppNum].impl_defined = $true
                    } else {
                        $title = if ($line -match '(?i)^#{2,3}\s+App:\s*\d+\s*-\s*(.+)$') { $Matches[1].Trim() } else { "App $currentAppNum" }
                        $appMap[$currentAppNum] = [ordered]@{
                            id           = "App: $currentAppNum"
                            number       = $currentAppNum
                            title        = $title
                            repo         = $r.Name
                            doc_layout   = 'InDocument'
                            directory    = 'docs/'
                            arch_defined = $false
                            req_defined  = $false
                            impl_defined = $true
                            constituents = @()
                        }
                    }
                } elseif ($null -ne $currentAppNum -and $line -match '(?i)Constituent Manifest') {
                    $inManifest = $true
                } elseif ($inManifest -and $line -match '^\|\s*([^\|]+)\|\s*([^\|]+)\|\s*([^\|]+)\|\s*([^\|]+)\|') {
                    $cPath = $Matches[1].Trim()
                    $cRole = $Matches[2].Trim()
                    $cEntry = $Matches[3].Trim()
                    $cTest = $Matches[4].Trim()
                    if ($cPath -notmatch '^:?-+:?$' -and $cPath -notmatch '(?i)Relative Path' -and $cPath -notmatch '^[\|\s:-]+$') {
                        $appMap[$currentAppNum].constituents += [PSCustomObject]@{
                            Path        = $cPath
                            Role        = $cRole
                            Entrypoints = $cEntry
                            TestSuite   = $cTest
                        }
                    }
                } elseif ($line -match '^#{2,3}\s+') {
                    $inManifest = $false
                }
            }
        }

        # 5. Scan code files in repo for DOX header `App: App: # - <Title>`
        $codeFiles = @(Get-ChildItem -Path $r.Path -Recurse -Include *.ps1, *.psm1, *.js, *.py -ErrorAction SilentlyContinue | Where-Object {
            $_.FullName -notmatch '[\\/](\.git|\.agents|data|logs|scratch|node_modules)[\\/]'
        })
        foreach ($cf in $codeFiles) {
            $first20 = @(Get-Content -Path $cf.FullName -TotalCount 25 -ErrorAction SilentlyContinue)
            foreach ($line in $first20) {
                if ($line -match '(?i)\bApp:\s*(?:App:\s*)?(\d+)(?:\s*-\s*(.+))?') {
                    $num = [int]$Matches[1]
                    $rel = $cf.FullName.Substring($r.Path.Length).TrimStart('\', '/')
                    if ($appMap.ContainsKey($num)) {
                        $existingPaths = @($appMap[$num].constituents | ForEach-Object { $_.Path })
                        if ($existingPaths -notcontains $rel) {
                            $appMap[$num].constituents += [PSCustomObject]@{
                                Path        = $rel
                                Role        = 'Source / Asset'
                                Entrypoints = '-'
                                TestSuite   = '-'
                            }
                        }
                    }
                }
            }
        }

        foreach ($k in ($appMap.Keys | Sort-Object)) {
            $allApps += [PSCustomObject]$appMap[$k]
        }
    }

    return $allApps
}

function Sync-LcmAppCatalog {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [string]$Repo = '',

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    # CRP-398 T4: the catalog is the table set apps / app_constituents / app_contracts of the workspace's proposals.db
    # (apps.json retired); a scan replaces the rows of the scanned repositories (all repositories without -Repo)
    $apps = @(Get-LcmApps -Repo $Repo -WorkspaceRoot $WorkspaceRoot)
    $scan = [ordered]@{
        all   = [string]::IsNullOrWhiteSpace($Repo)
        repos = @(if ($Repo) { $Repo })
        apps  = $apps
    }
    $catalogObj = Invoke-LcmAppCatalogTool -WorkspaceRoot $WorkspaceRoot -Action 'import-apps' -InputDocument $scan
    Write-Host ("Synchronized App Catalog ({0} App(s) indexed) -> {1}" -f $apps.Count, (Get-LcmAppCatalogDbPath -WorkspaceRoot $WorkspaceRoot)) -ForegroundColor Green
    return $catalogObj
}

function New-LcmApp {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true, Position = 0)]
        [string]$Title,

        [Parameter(Mandatory = $false)]
        [string]$Repo = 'LCM_AI',

        [Parameter(Mandatory = $false)]
        [string]$Description = '',

        [int]$ProposalId = 0,

        [Parameter(Mandatory = $false)]
        [switch]$SplitDocs = $false,

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    $targetRepoDir = Join-Path $WorkspaceRoot $Repo
    if (-not (Test-Path $targetRepoDir)) {
        throw "Target repository '$Repo' does not exist at: $targetRepoDir"
    }

    if ($ProposalId -gt 0) {
        Assert-LcmProposalImplementationEligibility -ProposalId $ProposalId -Repository $Repo -WorkspaceRoot $WorkspaceRoot | Out-Null
    }

    # Find existing App IDs across the repo
    $existingApps = @(Get-LcmApps -Repo $Repo -WorkspaceRoot $WorkspaceRoot)
    $maxNum = 0
    foreach ($a in $existingApps) {
        if ($a.number -gt $maxNum) {
            $maxNum = $a.number
        }
    }

    $newNum = $maxNum + 1
    $appId = "App: $newNum"
    $fullTitle = "$appId - $Title"
    $cleanModName = ($Title -replace '[^a-zA-Z0-9]', '')
    $docsDir = Join-Path $targetRepoDir 'docs'
    if (-not (Test-Path $docsDir)) {
        New-Item -ItemType Directory -Path $docsDir -Force | Out-Null
    }

    if ($SplitDocs) {
        $folderName = "App#$newNum-$cleanModName"
        $appTargetDir = Join-Path $docsDir $folderName

        if (-not (Test-Path $appTargetDir)) {
            New-Item -ItemType Directory -Path $appTargetDir -Force | Out-Null
        }

        # CRP-398 T3: the three documents are the templates app-split-architecture / -requirements / -implementation
        $appValues = @{ FullTitle = $fullTitle; Description = $Description; ModuleName = $cleanModName }
        $archSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-split-architecture' -Values $appValues
        Set-Content -Path (Join-Path $appTargetDir 'Architecture.md') -Value $archSnippet.Trim() -Encoding UTF8
        $reqSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-split-requirements' -Values $appValues
        Set-Content -Path (Join-Path $appTargetDir 'Requirements.md') -Value $reqSnippet.Trim() -Encoding UTF8
        $implSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-split-implementation' -Values $appValues
        Set-Content -Path (Join-Path $appTargetDir 'Implementation.md') -Value $implSnippet.Trim() -Encoding UTF8

        Write-Host ("Successfully scaffolded {0} in docs/{1}/ and set as active context." -f $fullTitle, $folderName) -ForegroundColor Green
    } else {
        # Flat in-document scaffolding (default)
        $archFile = Join-Path $docsDir 'Architecture.md'
        $reqFile  = Join-Path $docsDir 'Requirements.md'
        $implFile = Join-Path $docsDir 'Implementation.md'

        # CRP-398 T3: the sections are the templates app-section-architecture / -requirements / -implementation
        $appValues = @{ FullTitle = $fullTitle; Description = $Description; ModuleName = $cleanModName }
        # Scaffold in Architecture.md
        if (Test-Path $archFile) {
            $archSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-section-architecture' -Values $appValues
            Add-Content -Path $archFile -Value $archSnippet -Encoding UTF8
        }

        # Scaffold in Requirements.md
        if (Test-Path $reqFile) {
            $reqSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-section-requirements' -Values $appValues
            Add-Content -Path $reqFile -Value $reqSnippet -Encoding UTF8
        }

        # Scaffold in Implementation.md
        if (Test-Path $implFile) {
            $implSnippet = Expand-LcmDocumentTemplate -TemplateId 'app-section-implementation' -Values $appValues
            Add-Content -Path $implFile -Value $implSnippet -Encoding UTF8
        }

        Write-Host ("Successfully scaffolded {0} across {1}/docs/ and set as active context." -f $fullTitle, $Repo) -ForegroundColor Green
    }

    # Set active context to newly minted App
    Set-ActiveAppContext -Context "A$newNum" -Repo $Repo -Details $Title -WorkspaceRoot $WorkspaceRoot | Out-Null

    # Sync catalog
    Sync-LcmAppCatalog -Repo $Repo -WorkspaceRoot $WorkspaceRoot | Out-Null

    return [PSCustomObject]@{
        Id          = $appId
        Number      = $newNum
        Title       = $Title
        FullTitle   = $fullTitle
        Repo        = $Repo
        Description = $Description
        DocLayout   = if ($SplitDocs) { 'Directory' } else { 'InDocument' }
        Directory   = if ($SplitDocs) { "docs/$folderName" } else { 'docs/' }
    }
}

function Split-LcmAppDocs {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $true, Position = 0)]
        [string]$Repo,

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    $targetRepoDir = Join-Path $WorkspaceRoot $Repo
    if (-not (Test-Path $targetRepoDir)) {
        throw "Target repository '$Repo' does not exist at: $targetRepoDir"
    }

    $docsDir = Join-Path $targetRepoDir 'docs'
    if (-not (Test-Path $docsDir)) {
        throw "Documentation directory 'docs' does not exist at: $docsDir"
    }

    $archPath = Join-Path $docsDir 'Architecture.md'
    $reqPath  = Join-Path $docsDir 'Requirements.md'
    $implPath = Join-Path $docsDir 'Implementation.md'

    # 1. Parse existing in-document Apps from Architecture.md, Requirements.md, Implementation.md
    $archContent = if (Test-Path $archPath) { Get-Content -Path $archPath -Raw -Encoding UTF8 } else { '' }
    $reqContent  = if (Test-Path $reqPath)  { Get-Content -Path $reqPath -Raw -Encoding UTF8 } else { '' }
    $implContent = if (Test-Path $implPath) { Get-Content -Path $implPath -Raw -Encoding UTF8 } else { '' }

    # Helper function to split markdown content into preamble and per-App sections
    $splitSections = {
        param([string]$Content)
        $lines = $Content -split '\r?\n'
        $preamble = @()
        $sections = @{}
        $currNum = $null
        $currTitle = ''
        $currLines = @()

        foreach ($line in $lines) {
            if ($line -match '(?i)^#{2,3}\s+App:\s*(\d+)(?:\s*-\s*(.+))?$') {
                if ($null -ne $currNum) {
                    $sections[$currNum] = @{
                        Number = $currNum
                        Title  = $currTitle
                        Body   = ($currLines -join "`r`n").Trim()
                    }
                }
                $currNum = [int]$Matches[1]
                $currTitle = if ($Matches.Count -ge 3 -and $Matches[2]) { $Matches[2].Trim() } else { "App $currNum" }
                $currLines = @()
            } elseif ($null -eq $currNum) {
                $preamble += $line
            } else {
                $currLines += $line
            }
        }

        if ($null -ne $currNum) {
            $sections[$currNum] = @{
                Number = $currNum
                Title  = $currTitle
                Body   = ($currLines -join "`r`n").Trim()
            }
        }

        return @{
            Preamble = ($preamble -join "`r`n").TrimEnd()
            Sections = $sections
        }
    }

    $archSplit = & $splitSections $archContent
    $reqSplit  = & $splitSections $reqContent
    $implSplit = & $splitSections $implContent

    $allAppNums = @($archSplit.Sections.Keys + $reqSplit.Sections.Keys + $implSplit.Sections.Keys | Sort-Object -Unique)

    if ($allAppNums.Count -eq 0) {
        Write-Host "No in-document '## App: #' sections found in $Repo/docs/ to split." -ForegroundColor Yellow
        return @()
    }

    Write-Host "==========================================================================" -ForegroundColor Cyan
    Write-Host (" SPLITTING APP DOCUMENTATION FOR REPOSITORY: {0}" -f $Repo) -ForegroundColor Green
    Write-Host (" Discovered {0} in-document App slice(s): {1}" -f $allAppNums.Count, ($allAppNums -join ', ')) -ForegroundColor Cyan
    Write-Host "==========================================================================" -ForegroundColor Cyan

    $migrated = @()

    foreach ($num in $allAppNums) {
        $title = if ($archSplit.Sections.ContainsKey($num) -and $archSplit.Sections[$num].Title) {
            $archSplit.Sections[$num].Title
        } elseif ($reqSplit.Sections.ContainsKey($num) -and $reqSplit.Sections[$num].Title) {
            $reqSplit.Sections[$num].Title
        } elseif ($implSplit.Sections.ContainsKey($num) -and $implSplit.Sections[$num].Title) {
            $implSplit.Sections[$num].Title
        } else {
            "App $num"
        }

        $cleanSlug = ($title -replace '[^a-zA-Z0-9]', '')
        $folderName = "App#$num-$cleanSlug"
        $appTargetDir = Join-Path $docsDir $folderName

        $fullAppTitle = "App: $num - $title"

        if (-not (Test-Path $appTargetDir)) {
            New-Item -ItemType Directory -Path $appTargetDir -Force | Out-Null
        }

        # CRP-398 T3: documents from the templates app-doc-*; an App without a section takes app-default-*-body
        $archBody = if ($archSplit.Sections.ContainsKey($num)) { $archSplit.Sections[$num].Body } else { Expand-LcmDocumentTemplate -TemplateId 'app-default-architecture-body' -Values @{ Title = $title } }
        $archDocContent = Expand-LcmDocumentTemplate -TemplateId 'app-doc-architecture' -Values @{ FullTitle = $fullAppTitle; Body = $archBody }
        Set-Content -Path (Join-Path $appTargetDir 'Architecture.md') -Value $archDocContent.Trim() -Encoding UTF8

        $reqBody = if ($reqSplit.Sections.ContainsKey($num)) { $reqSplit.Sections[$num].Body } else { Expand-LcmDocumentTemplate -TemplateId 'app-default-requirements-body' -Values @{} }
        $reqDocContent = Expand-LcmDocumentTemplate -TemplateId 'app-doc-requirements' -Values @{ FullTitle = $fullAppTitle; Body = $reqBody }
        Set-Content -Path (Join-Path $appTargetDir 'Requirements.md') -Value $reqDocContent.Trim() -Encoding UTF8

        $implBody = if ($implSplit.Sections.ContainsKey($num)) { $implSplit.Sections[$num].Body } else { Expand-LcmDocumentTemplate -TemplateId 'app-default-implementation-body' -Values @{ Slug = $cleanSlug } }
        $implDocContent = Expand-LcmDocumentTemplate -TemplateId 'app-doc-implementation' -Values @{ FullTitle = $fullAppTitle; Body = $implBody }
        Set-Content -Path (Join-Path $appTargetDir 'Implementation.md') -Value $implDocContent.Trim() -Encoding UTF8

        $migrated += [PSCustomObject]@{
            Number    = $num
            Title     = $title
            Directory = "docs/$folderName"
        }
        Write-Host ("  [+] Migrated {0} -> docs/{1}/" -f $fullAppTitle, $folderName) -ForegroundColor Green
    }

    # 4. Clean up root Architecture.md, Requirements.md, Implementation.md
    # Build App Index table for root Architecture.md
    $indexRows = @()
    foreach ($m in $migrated) {
        $indexRows += "| App: $($m.Number) | $($m.Title) | [``$($m.Directory)/``](file:///$($m.Directory)) | [Arch](file:///$($m.Directory)/Architecture.md) · [Req](file:///$($m.Directory)/Requirements.md) · [Impl](file:///$($m.Directory)/Implementation.md) |"
    }

    $appIndexSection = Expand-LcmDocumentTemplate -TemplateId 'app-index-section' -Values @{ IndexRows = ($indexRows -join "`r`n") }  # CRP-398 T3

    # Write clean root files
    $cleanArch = ($archSplit.Preamble.TrimEnd() -replace '(?s)\n---\s*$', '') + $appIndexSection
    Set-Content -Path $archPath -Value $cleanArch.Trim() -Encoding UTF8

    $cleanReq = $reqSplit.Preamble.TrimEnd() -replace '(?s)\n---\s*$', ''
    Set-Content -Path $reqPath -Value $cleanReq.Trim() -Encoding UTF8

    $cleanImpl = $implSplit.Preamble.TrimEnd() -replace '(?s)\n---\s*$', ''
    Set-Content -Path $implPath -Value $cleanImpl.Trim() -Encoding UTF8

    # 5. Re-synchronize App catalog
    Sync-LcmAppCatalog -Repo $Repo -WorkspaceRoot $WorkspaceRoot | Out-Null
    Write-Host "`n[SUCCESS] SplitDocs completed for repository '$Repo'." -ForegroundColor Green
    Format-LcmAppsTable -WorkspaceRoot $WorkspaceRoot

    return $migrated
}

function Format-LcmAppsTable {
    [CmdletBinding()]
    param(
        [Parameter(Mandatory = $false)]
        [object[]]$Apps,

        [Parameter(Mandatory = $false)]
        [string]$WorkspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
    )

    if ($null -eq $Apps) {
        $Apps = Get-LcmApps -WorkspaceRoot $WorkspaceRoot
    }

    $activeCtx = Get-ActiveAppContext
    $activeId = if ($activeCtx) { 
        if ($activeCtx.app_id -in @('Master', 'Architecture', 'Base')) {
            "🏛️ Master Architecture (Governing All Apps) [$($activeCtx.repo)]"
        } else {
            "$($activeCtx.app_id) [$($activeCtx.repo)]"
        }
    } else { 
        '🏛️ Master Architecture (Governing All Apps)' 
    }

    Write-Host "==========================================================================================" -ForegroundColor Cyan
    Write-Host (" LCM Workspace App Catalog (Active Focus: {0})" -f $activeId) -ForegroundColor Cyan
    Write-Host "==========================================================================================" -ForegroundColor Cyan

    if (@($Apps).Count -eq 0) {
        Write-Host " No modular Apps currently registered across workspace repositories." -ForegroundColor Gray
        Write-Host "==========================================================================================" -ForegroundColor Cyan
        return
    }

    Write-Host (" {0,-10} | {1,-22} | {2,-7} | {3,-13} | {4}" -f 'App ID', 'Repository', 'Docs', 'Constituents', 'Title') -ForegroundColor Yellow
    Write-Host "-----------+------------------------+---------+---------------+----------------------------------" -ForegroundColor DarkGray

    foreach ($a in $Apps) {
        $isMasterEntry = ($a.id -eq 'Master' -or $a.number -eq 0)
        $isActive = if ($isMasterEntry) {
            ($null -eq $activeCtx -or $activeCtx.app_id -in @('Master', 'Architecture', 'Base'))
        } else {
            ($activeCtx -and $activeCtx.app_id -eq $a.id -and $activeCtx.repo -eq $a.repo)
        }

        $color = if ($isActive) { 
            [ConsoleColor]::Green 
        } elseif ($isMasterEntry) {
            [ConsoleColor]::Cyan
        } else { 
            [ConsoleColor]::White 
        }

        $docsFlag = ""
        $docsFlag += if ($a.arch_defined) { "A" } else { "-" }
        $docsFlag += if ($a.req_defined)  { "R" } else { "-" }
        $docsFlag += if ($a.impl_defined) { "I" } else { "-" }

        $constCount = if ($isMasterEntry) { "Master Specs" } else { "$(@($a.constituents).Count) file(s)" }
        $idDisplay = if ($isActive) { "*$($a.id)" } else { " $($a.id)" }

        Write-Host (" {0,-10} | {1,-22} | {2,-7} | {3,-13} | {4}" -f $idDisplay, $a.repo, $docsFlag, $constCount, $a.title) -ForegroundColor $color
    }

    Write-Host "==========================================================================================" -ForegroundColor Cyan
}

Set-Alias -Name Workon -Value Set-ActiveAppContext
Set-Alias -Name Apps -Value Format-LcmAppsTable
Set-Alias -Name App -Value New-LcmApp
Set-Alias -Name SplitDocs -Value Split-LcmAppDocs

Export-ModuleMember -Function Set-ActiveAppContext, Get-LcmApps, Get-LcmAppCatalog, Sync-LcmAppCatalog, New-LcmApp, Split-LcmAppDocs, Format-LcmAppsTable -Alias Workon, Apps, App, SplitDocs