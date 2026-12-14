# Implementation Plan: CRP-398 - Governance Vocabulary And Templates Out Of ProposalManager Into Tables

Date: 2026-12-14 13:30:00

Changes per Gate 0 clause (the Specification is the design; this lists where it landed).

| Clause | Change |
|:---|:---|
| T1 | New `tools/lcm_lifecycle_tables.py` (parse rule table, rebuild on hash change, export, `check`), new `modules/LcmLifecycleData.psm1` (cached accessor, argument completer). `ProposalManager.psm1`: `Get-LcmProposalLifecycleActions`, `Test-LcmProposalLifecycleTransition`, `Move-LcmProposalLifecycleState` (ValidateScript, legacy columns), `Get-LcmProposalLifecycleAudit`, `Set-LCM_ProposalState`, `Set-LCM_ProposalProgress` read the tables. Outside copies: `FailureModeAnalysis.psm1`, `Complete-Review.ps1` (completable states plus the commit check), `Invoke-MacriumDailyBcrBaseline.ps1`, `Invoke-ProposalAction.ps1` (legacy maps), `Show-LcmFailureDiagnostic.ps1` (alias-aware validity), `tests/ProposalLifecycle.Tests.ps1`, `tests/ControlHubLaunchFilters.test.cjs` (reads `lifecycle_states`). `Invoke-LCM_Maintenance.ps1` step 4 read-only report. |
| T2 | Table `item_kinds` (`tools/lcm_catalog_tables.py`), accessor `Get-LcmItemKind` (`modules/ProposalCatalogData.psm1`); `New-LCM_Proposal` takes prefix, default priority, flow mode, always_proceed, bundle kind from it. |
| T3 | 16 template files in `docs/DataDesign-Proposals/blobs/templates/` (13 extracted from the module's here-strings by AST, 3 default App bodies), table `document_templates`, `Expand-LcmDocumentTemplate`; `New-LCM_Proposal`, `New-LcmApp`, `Split-LcmAppDocs` fill them. |
| T4 | Tables `apps`, `app_constituents`, `app_contracts`; App functions moved verbatim to `modules/LcmAppCatalog.psm1` (plus `Get-LcmAppCatalog`); `Sync-LcmAppCatalog` writes the tables; readers `Show-LcmControl.ps1`, `LcmDisplayDependencies.psm1`, `tools/Sync-LcmAppCatalog.ps1`, `Invoke-ProposalAction.ps1` switched; `data/catalog/apps.json` migrated and deleted. Rule RULE-DOC-007 items 6 / 7 (canonical, Claude projection, hash table) and `LCM_AI/docs/Architecture.md` section 10 follow. |
| T5 | `ProposalManager.psm1` 4228 -> 3254 lines; no scaffold here-string, state list, transition table or alias map left. |
| Docs | `docs/DataDesign-Proposals.md` section 2.5 (full DDL), `docs/Implementation.md` (section 3.6 components, 3.8 gate 4, lifecycle contract and diagram), `README.md`. |
