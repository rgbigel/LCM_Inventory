[CmdletBinding()]
param(
  [Parameter(Mandatory = $true)]
  [ValidateNotNullOrEmpty()]
  [string]$RepositoryPath
)

<#
.SYNOPSIS
  Validates the one-use authorization required for a governed Git commit.
.DESCRIPTION
  The pre-commit hook invokes this script. It permits a material commit only
  when Submit-ReviewResult created an authorization for the exact reviewed
  baseline and staged diff.

  Implementation Choices (BUG-395): a commit whose staged paths are all LCM administrative data
  (RULE-EFF-001 / RULE-EFF-002: ledger projections, logs, review receipts, inventory, baselines,
  artifacts, scratch, proposal blobs) needs no review authorization; bookkeeping never aborts a commit.
  Operator 2026-12-09: administrative data must always be committable.

  Implementation Choices (CRP-405): the version gate runs for every LCM core repository, not only LCM_AI.

  Implementation Choices (CRP-406 revision 1, RULE-REV-001 item 7): a checkpoint commit (declared by the
  environment variable LCM_COMMIT_KIND=checkpoint; GoodNight and the push bookkeeping commit) records the disk state
  only; it runs neither the version gate nor the review gate and needs no authorization. Before, those tools used
  git commit --no-verify, which also skipped every other hook check.
#>

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

function Get-CommitDiffFingerprint {
  [CmdletBinding()]
  param(
    [Parameter(Mandatory = $true)]
    [string]$Path
  )

  $diff = git -C $Path diff --cached --binary
  if ($LASTEXITCODE -ne 0) {
    throw "Unable to read the staged Git diff for '$Path'."
  }

  $bytes = [System.Text.Encoding]::UTF8.GetBytes(($diff -join "`n"))
  $hash = [System.Security.Cryptography.SHA256]::HashData($bytes)
  return [Convert]::ToHexString($hash).ToLowerInvariant()
}

$workspaceRoot = ([System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..')))
if (-not (Test-Path -LiteralPath $workspaceRoot)) {
  $workspaceRoot = Split-Path (Split-Path $PSScriptRoot -Parent) -Parent
}

$resolvedRepositoryPath = (Resolve-Path -LiteralPath $RepositoryPath).Path
$repositoryName = Split-Path $resolvedRepositoryPath -Leaf
# CRP-406 revision 1 (RULE-REV-001 item 7): a checkpoint commit makes no review statement and changes no version.
if ('checkpoint' -eq $env:LCM_COMMIT_KIND) {
  Write-Host ('[REVIEW GATE] {0}: checkpoint commit (disk state only); no review authorization, no version gate (RULE-REV-001 item 7).' -f $repositoryName)
  exit 0
}
Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmPackageVersion.psm1') -Force
if (Test-LcmCoreRepository -RepositoryName $repositoryName) {
  Assert-LcmPackageVersion -RepositoryPath $resolvedRepositoryPath | Out-Null
}
# BUG-395 (RULE-EFF-001 / RULE-EFF-002): administrative data alone never needs a review authorization;
# the list of administrative paths lives once in Test-LcmAdministrativePath.
if ($repositoryName -like '*_Inventory') {
  Import-Module -Name (Join-Path $PSScriptRoot '..\modules\LcmReviewCompletionAtoms.psm1') -Force
  $stagedPaths = @(git -C $resolvedRepositoryPath diff --cached --name-only)
  if ($LASTEXITCODE -ne 0) {
    throw "Unable to list the staged paths for '$repositoryName'."
  }
  $nonAdministrative = @($stagedPaths | Where-Object { -not (Test-LcmAdministrativePath -RelativePath $_) })
  if ($stagedPaths.Count -gt 0 -and $nonAdministrative.Count -eq 0) {
    Write-Host ('[REVIEW GATE] {0}: administrative data only ({1} path(s)); no review authorization needed (BUG-395).' -f $repositoryName, $stagedPaths.Count)
    exit 0
  }
}

$reviewsDirectory = Join-Path $workspaceRoot 'LCM_Inventory\data\reviews'
$authorizationPath = Join-Path $reviewsDirectory "pending_commit_${repositoryName}.json"

if (-not (Test-Path -LiteralPath $authorizationPath)) {
  throw "REVIEW GATE BLOCKED: No current review authorization exists for '$repositoryName'. Run Invoke-MacriumBcrReview.ps1, obtain an accepted disposition, then use Submit-ReviewResult.ps1."
}

try {
  $authorization = Get-Content -LiteralPath $authorizationPath -Raw -Encoding UTF8 | ConvertFrom-Json
} catch {
  throw "REVIEW GATE BLOCKED: Review authorization '$authorizationPath' is invalid: $($_.Exception.Message)"
}

if ($authorization.RepositoryName -ne $repositoryName -or $authorization.RepositoryPath -ne $resolvedRepositoryPath) {
  throw "REVIEW GATE BLOCKED: Review authorization does not belong to '$repositoryName'."
}

$currentHead = (git -C $resolvedRepositoryPath rev-parse HEAD).Trim()
if ($LASTEXITCODE -ne 0 -or $authorization.BaselineCommit -ne $currentHead) {
  throw "REVIEW GATE BLOCKED: The reviewed baseline no longer matches the current HEAD for '$repositoryName'."
}

$expiresAt = [DateTimeOffset]::Parse([string]$authorization.ExpiresAt)
if ($expiresAt -le [DateTimeOffset]::UtcNow) {
  throw "REVIEW GATE BLOCKED: Review authorization for '$repositoryName' expired at $($expiresAt.ToString('u'))."
}

$actualFingerprint = Get-CommitDiffFingerprint -Path $resolvedRepositoryPath
if ($authorization.StagedDiffSha256 -ne $actualFingerprint) {
  throw "REVIEW GATE BLOCKED: The staged diff differs from the approved review selection for '$repositoryName'."
}

exit 0
