# Walkthrough: CRP-398 - Governance Vocabulary And Templates Out Of ProposalManager Into Tables

Date: 2026-12-14 13:30:00

## 1. Path taken (operator `do 398`, 2026-12-14 00:00:00)

1. T1 lifecycle tables: parser of the rule table written first and run against a copy of `proposals.db`; the generated
   transitions equal the former module literal for all ten states (including the symbolic cells: revision route ->
   suggested / in_progress, recorded resume_state -> every state that offers hold). Then the live database (backup
   `scratch/db-backups/proposals-crp398-lifecycle-20261214_122559_078807.sql`), the own data (aliases, legacy columns)
   seeded from the former literals, accessor module, module and outside copies switched, tests.
2. T2 / T3: scaffold baseline recorded first with the unchanged module in a sandbox (New-LCM_Proposal CRP and BUG,
   New-LcmApp split and in-document, Split-LcmAppDocs with a section-less App, Get-LcmApps); templates extracted from the
   raw here-string source by AST (exact text, trailing Markdown line breaks kept); backup
   `scratch/db-backups/proposals-crp398-catalog-20261214_123518_672887.sql`.
3. T4: the six App functions moved verbatim (AST extents, comments kept), then switched to templates and tables;
   `apps.json` migrated (one entry, LCM_AI master) and deleted; rule RULE-DOC-007 items 6 / 7 changed in the same change
   set (RULE-AUTH-002: canonical rule, Claude projection, `CANONICAL_HASHES.md` via `lcm_rule_drift.py --update-hashes`;
   AGENTS.md and the cross reference name no store, unchanged).
4. Main documentation, bundle documents.

## 2. Decisions made without the operator

- **Rule table vs. former module actions (T1)**: the rule decides (BUG-364 section 4, operator 2026-11-19 00:00:00). Held offers
  `continue` (the module listed `reopen`); `reopen` and `resume` are action aliases (`lifecycle_aliases`, kind `action`),
  so a typed `reopen` on a held item stays valid. `create-linked-bug` on rejected is kept as a model action (kind
  `model_action`): the rule cell delegates "view-only actions defined by the lifecycle model", and BUG-364 kept it.
  `lifecycle_aliases` therefore has four kinds instead of the two the Specification names.
- **Safety in Show-LcmFailureDiagnostic**: it must never execute a valid action; with `continue` replacing `reopen` on
  held it now resolves aliases (`Resolve-LcmLifecycleAction`), otherwise `reopen` on a held item would have been run.
- **lifecycle_actions.next_state stays NULL**: the rule table does not pair actions with next states; filling it would
  be inference. Column kept per the Specification.
- **Command vocabularies are not lifecycle vocabulary**: the ValidateSets of `Invoke-ProposalBatchAction` (operator
  command words incl. aliases such as suggest / approve / bug), `Invoke-LcmCohortLifecycleAction`, `Sync-LcmCohortGateState`
  and `Set-ReviewGranularity` (coarse / tight) stay; they are the macro vocabulary of `macro-definitions.md`. Business
  subsets (eligible states such as in_progress / verified / in_review) stay code; only the two that the Specification
  named as copies were derived from the lifecycle order (`Complete-Review.ps1`, `Invoke-MacriumDailyBcrBaseline.ps1`).
- **Active App context**: `Get-ActiveAppContext` (a ledger read used by `New-LCM_Proposal`) stays in ProposalManager;
  `Set-ActiveAppContext` moves (it calls `Get-LcmApps`), so the dependency runs one way, LcmAppCatalog -> ProposalManager.
- **App catalog scope**: a scan replaces the scanned repositories only; `apps.json` kept only the last scan. The returned
  object keeps the former shape (`$schema` dropped, it was a file property).
- **Template defect fixed (deviation from "no behavior change")**: the App Implementation scaffolds were written from
  expandable here-strings, where PowerShell turned `` `t `` into a TAB (`<TAB>ests/X.Tests.ps1`) and dropped the
  Markdown backticks (`` `modules/...` ``). Template files are plain Markdown, so the intended code spans now appear.
  Further deliberate text change: "contracts defined in `data/catalog/contracts.json`" (a file that never existed) ->
  "registered in the App catalog (table `app_contracts`, LCM_Inventory `proposals.db`)".
- **Implementation.md lifecycle diagram** corrected in place to the generated tables: held -> `continue`; the edges
  withdrawn / rejected -> superseded removed (terminal since BUG-364); reinstate and supersede edges added.

## 3. Test evidence (2026-12-14 00:00:00)

- Mechanical: every changed `*.ps1` / `*.psm1` parses (0 errors); `py_compile` and flake8 (`E9,F63,F7,F82,F401,F541,F841`)
  clean for both new tools; `lcm_lifecycle_tables.py --action check`: `OK: rule table = rules in place = lifecycle tables
  = code` (the Claude projection's lifecycle table parsed and compared too); `lcm_catalog_tables.py --action check`: `OK`;
  `lcm_rule_drift.py`: no drift; `lcm_doc_check.py audit --repo LCM_Inventory`: 0 discrepancies; `gate --items CRP-398`
  for LCM_Inventory and LCM_AI: pass.
- Scaffold before / after (sandbox, timestamps normalized): 21 files plus the App catalog view; identical except the
  two Implementation lines per App scaffold named above (3 files: code spans instead of TAB / missing backticks).
- Pester: `ProposalLifecycle`, `ProposalManager`, `LcmDisplayFreshness`, `ProposalSpecificationState`,
  `ProposalSpecificationFence`: 105 passed, 0 failed. Full suite `tests/`: 376 passed, 11 failed before the fence test
  rewrite; the 3 BUG-302 fence failures were this CRP (the test inspected the moved here-string) and pass now; the other
  8 exist without this CRP: ControlHubSafety 2 (`if (prio === 0)` expectation, CRP-382; `{{REPO_NAME}}` in the rendered hub
  comes from `LCM_Shared/docs/Implementation.md`, committed 2026-12-13 00:00:00), FailureModeAnalysis 2 and ShowFailureAnalysis 1
  (stale 10.0.1 expectations), Complete-Review CRP-346 R1 (known since 2026-12-12), TrampolineBanner 2
  (`Cmd/ShowTools.cmd` no longer exists).
- node: `ControlHubLaunchFilters.test.cjs` 7 pass / 1 fail, the committed version fails the same test (restore state,
  `document is not defined`); the lifecycle state test reads `lifecycle_states` and passes.
  `LcmDisplayFreshness.test.cjs` 1 / 10 unchanged by this CRP (neither the test nor `assets/` changed).
- Smoke: `Invoke-ProposalAction.ps1 -Action apps` lists from the tables; `tools/Sync-LcmAppCatalog.ps1 -Repo LCM_AI`
  writes them; `Show-LcmFailureDiagnostic.ps1 -Action reopen -TargetExpression 398` renders the failure report
  (in_progress offers no reopen) without executing anything; the Control Hub renders with the catalog payload.
- Exit criteria: the lifecycle check finds no state list, per-state table row or alias map literal in the module and
  its copies; no expandable here-string is left in `ProposalManager.psm1` or `LcmAppCatalog.psm1` (fence test);
  `data/catalog/apps.json` does not exist.

## 4. Issues on the way

- The Write tool of the session strips trailing spaces from scratch scripts; header edits spanning Markdown line breaks
  were redone line by line (no file affected).
- `AnalysisGovernance.Tests.ps1` writes the live `data/session_state/active_session.json` (`Set-LcmOperatingMode`); it
  existed before this CRP (recorded as an attention item, not fixed here).
