<#
.SYNOPSIS
  Shared atoms for review completion (BUG-352; module named for CRP-357).
.DESCRIPTION
  Module: modules/LcmReviewCompletionAtoms.psm1
  Purpose: Single copy of the BCR exclusion rule: paths that are never committed by a review completion
           (generated data, logs, scratch, virtual environments, build output, temporary files).
  Path: LCM_Inventory/modules/LcmReviewCompletionAtoms.psm1
  Authors: Rolf, Claude
  Version: 11.0.0
  Date: 2026-12-29 18:45:17
  Implementation Choices (CRP-416): LCM_Supervision_Inventory (supervision inventory, LCM core) joins the core repository list.
  Implementation Choices (CRP-398 / BUG-407 completion): Get-LcmChangedGovernedRepositories ignores changes inside a
    submodule (--ignore-submodules=dirty): the parent repository cannot commit them, and a rerun after a partial
    completion failed on the root with "no live working-tree changes to commit".
  Implementation Choices (CRP-406, operator 2026-12-13): Get-LcmCommitPathSet takes the commit paths from the disk state;
           the Git index is never a state of its own (index leftovers of a failed attempt neither block nor leak).
  Implementation Choices (BUG-395, operator 2026-12-09): administrative data MUST be committed with every commit.
           Test-LcmAdministrativePath is the single list of administrative paths (also used by the commit gate
           Test-ReviewCommitGate.ps1); Invoke-LcmBookkeepingCommit commits the administrative data and the members'
           bundle documents that a completion run writes after its review commits, so nothing is left behind.
  Implementation Choices (CRP-358, operator 2026-12-01): docs/Proposals/_blobs/ (ledger item texts, internal
           representations of proposals.db columns) is excluded from review commits; the push commits it with the .sql
           projections.
  Implementation Choices (CRP-357): Get-LcmChangedGovernedRepositories (moved from Invoke-ProposalAction.ps1, workspace as
           parameter) lists the governed repositories with committable changes; used by Complete-Review.ps1.
  Implementation Choices (BUG-352): replaces three copies of the same regex (Submit-ReviewResult.ps1,
           Invoke-ProposalAction.ps1, Complete-ReviewCohort.ps1 - the last one was never called).
#>

Set-StrictMode -Version Latest

function Test-LcmBcrExcludedPath {
  <#
  .SYNOPSIS
    Returns true when a repository-relative path is excluded from review commits.
  .PARAMETER RelativePath
    Path relative to the repository root (forward or backward slashes).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$RelativePath
  )

  $normalizedPath = $RelativePath.Replace('/', '\').TrimStart('\')
  $lcmDirectory = [regex]::Escape('.' + 'lcm')
  return $normalizedPath -match "^(?i)(?:\.git|\.venv|venv|\.env|__pycache__|scratch|logs|work|data|node_modules|bin|obj)(?:\\|$)|(?:^|\\)docs\\Proposals\\_blobs(?:\\|$)|(?:^|\\)$lcmDirectory\\(?:logs|scratch|archive|tools\\links)(?:\\|$)|(?i)\.(?:pyc|pyo|inventory|log|tmp|bak|swp|lock)$"
}

function Get-LcmChangedGovernedRepositories {
  <#
  .SYNOPSIS
    Lists the governed repositories (RULE-LCM-034, root first) that have committable review changes.
  .PARAMETER WorkspaceRoot
    Workspace root (D:\Git_Repositories); the root repository is reported as 'Git_Repositories'.
  .PARAMETER Repositories
    Repository names to scan (default: the governed list).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$WorkspaceRoot,

    [string[]]$Repositories = @('Git_Repositories', 'LCM_AI', 'LCM_Inventory', 'LCM_Shared', 'LCM_Supervision', 'LCM_Supervision_Inventory', 'General_Tools')
  )

  $changed = [System.Collections.Generic.List[string]]::new()
  foreach ($name in $Repositories) {
    $repoPath = if ('Git_Repositories' -eq $name) { $WorkspaceRoot } else { Join-Path $WorkspaceRoot $name }
    if (-not (Test-Path -LiteralPath (Join-Path $repoPath '.git'))) { continue }
    $paths = @(
      git -C $repoPath diff --name-only --ignore-submodules=dirty
      git -C $repoPath diff --cached --name-only --ignore-submodules=dirty
      git -C $repoPath ls-files --others --exclude-standard
    ) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) }
    $committable = @($paths | Where-Object { -not (Test-LcmBcrExcludedPath -RelativePath $_) })
    if ($committable.Count -gt 0) { $changed.Add($name) }
  }
  return @($changed)
}

function Test-LcmAdministrativePath {
  <#
  .SYNOPSIS
    Returns true when a repository-relative path of an *_Inventory repository is LCM administrative data (BUG-395).
  .DESCRIPTION
    RULE-EFF-001 / RULE-EFF-002: ledger projections, logs, review receipts, inventory, baselines, artifacts, scratch and
    proposal blobs. Administrative data never needs a review authorization and is committed with every commit.
  .PARAMETER RelativePath
    Path relative to the repository root (forward or backward slashes).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$RelativePath
  )

  $normalizedPath = $RelativePath.Replace('\', '/').TrimStart('/').Trim('"')
  $patterns = @(
    '^data/proposals/[^/]+\.(sql|json)$',
    '^data/.+\.sql$',
    '^data/inventory\.json$',
    '^data/baselines/[^/]+\.json$',
    '^data/reviews/',
    '^data/artifacts/',
    '^data/logs/',
    '^logs/[^/]+\.log$',
    '^docs/INVENTORY_DASHBOARD\.md$',
    '^docs/Proposals/_blobs/',
    '^scratch/'
  )
  foreach ($pattern in $patterns) {
    if ($normalizedPath -match $pattern) { return $true }
  }
  return $false
}

function Format-LcmCommitList {
  <#
  .SYNOPSIS
    "Repository sha, ..." of a completion; a repository without a commit is named alone (CRP-517).
  .EXAMPLE
    Format-LcmCommitList -Commits ([ordered]@{ A = '1f' })
  #>
  [CmdletBinding()]
  param([Parameter(Mandatory = $true)][System.Collections.IDictionary]$Commits)
  @($Commits.Keys | ForEach-Object { if ($Commits[$_]) { '{0} {1}' -f $_, $Commits[$_] } else { [string]$_ } }) -join ', '
}

function Get-LcmForeignBundlePaths {
  <#
  .SYNOPSIS
    Bundle folders of items in other repositories than LCM_Inventory, with the casing on disk (CRP-522).
  .EXAMPLE
    Get-LcmForeignBundlePaths -Members $members -WorkspaceRoot $root
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)][object[]]$Members,
    [Parameter(Mandatory = $true)][string]$WorkspaceRoot
  )
  $found = @{}
  foreach ($member in $Members) {
    $origin = if ($member.PSObject.Properties['origin_repo']) { [string]$member.origin_repo } else { '' }
    $bundle = if ($member.PSObject.Properties['bundle_dir']) { [string]$member.bundle_dir } else { '' }
    if (-not $origin -or -not $bundle -or $origin -eq 'LCM_Inventory') { continue }
    $repository = Join-Path $WorkspaceRoot $origin
    if (-not (Test-Path -LiteralPath (Join-Path $repository '.git'))) { continue }
    $folder = $repository
    $names = foreach ($part in ($bundle -split '[\\/]' | Where-Object { $_ })) {
      $child = Get-ChildItem -LiteralPath $folder -Directory | Where-Object { $_.Name -eq $part } | Select-Object -First 1
      if ($null -eq $child) { $null; break }
      $folder = $child.FullName
      $child.Name
    }
    if (@($names) -contains $null) { continue }
    $found[$repository] = @($found[$repository]) + (@($names) -join '/') | Where-Object { $_ }
  }
  $found
}

function Invoke-LcmBookkeepingCommit {
  <#
  .SYNOPSIS
    Commits the administrative data and the given bundle documents of a repository in one commit (BUG-395).
  .DESCRIPTION
    Stages only pending paths that are administrative data (Test-LcmAdministrativePath) or lie below one of the
    BundlePaths; other pending work stays untouched. Refuses when unrelated paths are already staged. Writes the
    one-use commit authorization that Test-ReviewCommitGate.ps1 checks (same fields as Submit-ReviewResult.ps1),
    commits through the normal hooks and removes the authorization. Returns the short commit SHA, or '' when there
    was nothing to commit.
  .PARAMETER RepositoryPath
    Repository root.
  .PARAMETER Message
    Commit message.
  .PARAMETER BundlePaths
    Repository-relative bundle folders whose documents the completion run stamped (e.g. docs/Proposals/395_BUG-...).
  #>
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$RepositoryPath,

    [Parameter(Mandatory = $true)]
    [string]$Message,

    [string[]]$BundlePaths = @()
  )

  $repoPath = (Resolve-Path -LiteralPath $RepositoryPath).Path
  $repoName = Split-Path $repoPath -Leaf
  $alreadyStaged = @(git -C $repoPath diff --cached --name-only | Where-Object { $_ })
  $pending = @(
    git -C $repoPath diff --name-only
    git -C $repoPath ls-files --others --exclude-standard
  ) | Where-Object { $_ } | Select-Object -Unique
  $bundlePrefixes = @($BundlePaths | Where-Object { $_ } | ForEach-Object { $_.Replace('\', '/').TrimEnd('/') + '/' })
  $selected = @($pending | Where-Object {
      $candidate = $_
      (Test-LcmAdministrativePath -RelativePath $candidate) -or @($bundlePrefixes | Where-Object { $candidate.StartsWith($_) }).Count -gt 0
    })
  $foreignStaged = @($alreadyStaged | Where-Object {
      $candidate = $_
      -not ((Test-LcmAdministrativePath -RelativePath $candidate) -or @($bundlePrefixes | Where-Object { $candidate.StartsWith($_) }).Count -gt 0)
    })
  if ($foreignStaged.Count -gt 0) {
    Write-Warning ("Bookkeeping commit skipped in {0}: unrelated paths are staged ({1})." -f $repoName, ($foreignStaged -join ', '))
    return ''
  }
  if ($selected.Count -eq 0 -and $alreadyStaged.Count -eq 0) { return '' }
  if ($selected.Count -gt 0) {
    git -C $repoPath add -- @($selected)
    if (0 -ne $LASTEXITCODE) { throw "Staging the bookkeeping of '$repoName' failed." }
  }

  $diff = git -C $repoPath diff --cached --binary
  $hash = [Convert]::ToHexString([System.Security.Cryptography.SHA256]::HashData([System.Text.Encoding]::UTF8.GetBytes(($diff -join "`n")))).ToLowerInvariant()
  $reviewsDir = Join-Path (Split-Path $repoPath -Parent) 'LCM_Inventory\data\reviews'
  $authorizationFile = Join-Path $reviewsDir "pending_commit_${repoName}.json"
  [ordered]@{
    RepositoryName   = $repoName
    RepositoryPath   = $repoPath
    BaselineCommit   = (git -C $repoPath rev-parse HEAD).Trim()
    ReviewResult     = 'Bookkeeping'
    Reviewer         = $env:USERNAME
    CreatedAt        = [DateTimeOffset]::UtcNow.ToString('O')
    ExpiresAt        = [DateTimeOffset]::UtcNow.AddMinutes(10).ToString('O')
    StagedDiffSha256 = $hash
  } | ConvertTo-Json -Depth 3 | Set-Content -LiteralPath $authorizationFile -Encoding UTF8
  try {
    git -C $repoPath commit -q -m $Message
    if (0 -ne $LASTEXITCODE) { throw "Bookkeeping commit failed for '$repoName'." }
  } finally {
    Remove-Item -LiteralPath $authorizationFile -Force -ErrorAction SilentlyContinue
  }
  return (git -C $repoPath rev-parse --short HEAD).Trim()
}

function Get-LcmCommitPathSet {
  <#
  .SYNOPSIS
    Returns the paths a review completion commits, taken from the disk state (CRP-406).
  .DESCRIPTION
    Committable = every changed, new or deleted path on disk plus anything the index already holds, minus the BCR
    exclusion rule. Stale = index leftovers on excluded, non-administrative paths; the caller takes them back out.
    The prior index content is never required: a run after a failed attempt (everything already staged) yields the
    same committable set as a clean run.
  .PARAMETER RepositoryPath
    Repository root.
  #>
  [CmdletBinding()]
  param([Parameter(Mandatory = $true)][string]$RepositoryPath)
  $staged = @(git -C $RepositoryPath diff --cached --name-only)
  $all = @(
    $staged
    git -C $RepositoryPath diff --name-only
    git -C $RepositoryPath ls-files --others --exclude-standard
  ) | Where-Object { -not [string]::IsNullOrWhiteSpace($_) } | Sort-Object -Unique
  [pscustomobject]@{
    Committable = @($all | Where-Object { -not (Test-LcmBcrExcludedPath -RelativePath $_) })
    Stale       = @($staged | Where-Object { (Test-LcmBcrExcludedPath -RelativePath $_) -and -not (Test-LcmAdministrativePath -RelativePath $_) })
    StagedCount = $staged.Count
  }
}
Export-ModuleMember -Function 'Test-LcmBcrExcludedPath', 'Get-LcmChangedGovernedRepositories', 'Test-LcmAdministrativePath', 'Invoke-LcmBookkeepingCommit', 'Get-LcmCommitPathSet', 'Get-LcmForeignBundlePaths', 'Format-LcmCommitList'
