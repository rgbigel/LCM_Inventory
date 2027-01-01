# Walkthrough: CRP-516 - Clean up tools that no repository holds and nothing calls

Date: 2026-12-31 17:33:24

## Path and evidence
- 57 tools decided in the review table; archived ones are in `data/retired_tools`, their launchers and documentation
  rows removed. Unarchive (review page) brings one back; used for `Get-OpenProposals`.
- `Initialize-AdminMode` was archived although a VS Code task runs it (named without `.ps1`); restored, and the archive
  check now reads hooks and `-Tool <name>` calls.
- `ContextAbsorption.Tests.ps1` lost the checks of the archived absorb tool (RULE-LCM-031 now has no tool).
- Row 47 stays: two tests name `Test-MacriumCurrentBaseline`.
- Tests: 27 Python test files pass; Pester files of the touched tools: 38 tests, one failed once on a locked temporary
  file and passed on the rerun (ProposalManager 21 of 21).

## Closing
### Result
Every row of the table is decided and carried out; the OneDrive scripts are out of this item by operator decision.
Open points: decide the scripts of D:\OneDrive\cmd, each checked first for a functional duplicate in the git repositories; correct LCM_AI/docs/Architecture.md, which says Sync-LcmAppCatalog.ps1 builds the App catalog; LoadRules.ps1 has no user left after ValidateRules was archived.

### Completion record
Completed: 2027-01-01 21:33:19  
Accepted by: rgbig  
Commits: none
