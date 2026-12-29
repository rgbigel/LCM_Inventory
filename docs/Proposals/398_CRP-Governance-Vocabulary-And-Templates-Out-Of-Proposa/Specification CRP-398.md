# Specification: CRP-398

Module: docs/Proposals/398_CRP-Governance-Vocabulary-And-Templates-Out-Of-Proposa/Specification CRP-398.md  
Purpose: Governance Vocabulary And Templates Out Of ProposalManager Into Tables  
Path: LCM_Inventory/docs/Proposals/398_CRP-Governance-Vocabulary-And-Templates-Out-Of-Proposa/Specification CRP-398.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-10 13:04:21

```yaml
CRP-ID: CRP-398
Title: Governance Vocabulary And Templates Out Of ProposalManager Into Tables
Scope: LCM_Inventory
Affected-Repos: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 21:51:41
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-09: `modules/ProposalManager.psm1` is huge because it holds data as code; analyze how to store that
data in a new set of tables and blobs and propose a design.

- Review: this Specification only (the analysis below is the design basis; no implementation yet).

## 2. Analysis (2026-12-09 00:00:00, read-only)

`ProposalManager.psm1`: 4228 lines, 185 KB, 70 functions. The proposal records themselves are already in
`proposals.db` (CRP-358). What the module holds as code is governance knowledge and text:

| # | Data held as code | Where (line, 2026-12-09 00:00:00) | Size | Problem |
|---:|:---|:---|:---|:---|
| D1 | Lifecycle vocabulary: 10 states, actions per state, allowed transitions | `Get-LcmProposalLifecycleActions` 639, `Test-LcmProposalLifecycleTransition` 664 | 2 tables | duplicates the rule table of ProposalReviewFlowPolicy (the 10 differences of BUG-364 section 3 were resolved 2026-11-19: the rule table decides, BUG-364 section 4) |
| D2 | Legacy vocabulary maps: legacy state -> state (11), progress -> state (10), state -> legacy progress / disposition | `Set-LCM_ProposalState` 1418, `Set-LCM_ProposalProgress` 1448, `Move-LcmProposalLifecycleState` 1089 | 4 maps | compatibility knowledge scattered over functions |
| D3 | The same state lists as `ValidateSet` parameter attributes | lines 635, 1025, 1412, 1442, 2408, 2594 | 6 copies | every vocabulary change needs edits in many places |
| D4 | Copies of the vocabulary outside the module | `FailureModeAnalysis.psm1`, `Complete-Review.ps1`, `Invoke-MacriumDailyBcrBaseline.ps1`, `tests/ProposalLifecycle.Tests.ps1`, `tests/ControlHubLaunchFilters.test.cjs` | 5 files | drift (BUG-364) |
| D5 | Item kind defaults: CRP / BUG prefix, default priority (5 / 6), flow mode, always_proceed | `New-LCM_Proposal` 421-424, 589-619 | 1 record per kind | rules as code |
| D6 | Document templates: Specification / Implementation Plan / Walkthrough scaffolds; App documents | 13 here-strings (`New-LCM_Proposal` 506 with 44 lines; `New-LcmApp` 3460-3521; `Split-LcmAppDocs` 3717) | 166 lines | text in code, not reviewable or editable as a document |
| D7 | App catalog: `Get-LcmApps`, `New-LcmApp`, `Split-LcmAppDocs`, `Set-ActiveAppContext` | lines 2896-3750 | about 660 lines | a second domain in the ledger module; its store `data/catalog/apps.json` is a live JSON table (JSON tables are retired), `data/catalog/contracts.json` is referenced but missing |

Not data: the about 60 other multi-line hashtables build result objects (receipts, resolutions, plans) at run time;
they stay code.

## 3. Gate 0 Contract

### Target State

- T1 Lifecycle vocabulary (D1-D4). Dependency (operator 2026-12-10 00:00:00): the docs are the source of truth (DOX principle);
  the rules (generic: all rules in place, i.e. every rule file in `.agents/rules` and every host projection of
  it) are docs; the lifecycle table in `ProposalReviewFlowPolicy.md` IS the rule, and every other rule in place that
  names lifecycle states, actions or transitions MUST match it. The tables below are a generated working copy of that table, never a
  second authority and never edited by hand: they are rebuilt from the rule table whenever the rule file changes
  (source hash stored with the tables; a mismatch on read triggers the rebuild, local disk first). Only
  `lifecycle_aliases` (legacy vocabulary, not part of the rule) is table data of its own. A transition change is
  therefore always a rule change (ADMINMODE, RULE-AUTH-002), never a database edit. The tables in `proposals.db`:
  - `lifecycle_states` (state, sort_order, terminal, legacy_progress_state, legacy_disposition, description);
  - `lifecycle_actions` (state, action, next_state);
  - `lifecycle_transitions` (from_state, to_state, rule_ref);
  - `lifecycle_aliases` (alias, alias_kind = legacy_state | progress_state, state).
  The module reads them through one cached accessor; the `ValidateSet` copies become a runtime check against the
  table (plus an argument completer for the shell); the five outside copies call the module accessor or read the
  table (the JavaScript test reads the export).
- T2 Item kind defaults (D5) live in `item_kinds` (kind, id_prefix, default_priority, flow_mode, always_proceed,
  bundle_kind).
- T3 Document templates (D6) are Markdown files with named placeholders, stored per storage rule 3 for texts not tied
  to an item: `docs/DataDesign-Proposals/blobs/templates/<template_id>.md`, linked both ways with a row of
  `document_templates` (template_id, kind, file_path); the scaffold fills the placeholders, the text is reviewed as a
  document.
- T4 App catalog (D7): `apps.json` becomes tables (`apps`, `app_constituents`, `app_contracts`) in `proposals.db`, the
  JSON file is deleted in the same change set as its last reader and writer (rule of CRP-358); the App functions move
  out of `ProposalManager.psm1` into their own module `modules/LcmAppCatalog.psm1`.
- T5 `ProposalManager.psm1` keeps ledger logic only (RULE-PS-025 model / atom / controller; files over 500 lines
  externalize blocks): target well below the current 4228 lines, no data literal beyond result objects.

### Invariants and Exit Criteria

- Storage rules of CRP-358 apply: no blobs in tables, texts as files linked both ways, `.sql` publish projection,
  restructuring backup before any table change, no column dropped.
- The rule table in `ProposalReviewFlowPolicy.md` stays the authority (T1 dependency).
- Transition window: between the change of the rule file and the last level that follows it (all other rules
  in place, tables, module), the CRP carrying the change can always proceed: the tables follow the rule file on disk, a
  mismatch on the way only warns and never blocks a lifecycle step of that CRP (learned advice 2026-11-16: a CRP in
  progress is at least as true as the docs it changes; no deadlock).
- Commit check: COMPLETE (`Complete-Review.ps1` / `Submit-ReviewResult.ps1`) checks rule table = all other rules in place =
  `lifecycle_transitions` / `lifecycle_actions` = module behaviour and refuses the commit on a mismatch, the same way
  `lcm_rule_drift.py` runs for LCM_AI rule commits. Maintenance (`Invoke-LCM_Maintenance.ps1`) does not check this
  today (log hygiene only); the same check is offered there as a read-only report.
- No behavior change: every lifecycle command, scaffold and App command gives the same result as before (existing
  Pester suites green; scaffold output compared before / after).
- Exit: a search finds no state list, transition table, alias map or template text as a literal in the module or its
  five outside copies; `apps.json` does not exist.

### Explicit Non-Goals

- Changing the transition matrix itself: it is a rule change in its own CRP; this CRP loads whatever the rule table
  holds.
- Result objects built at run time; display pages (CRP-382).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Dependents and Relations

- CRP-339 (rule set): no ordering dependency; the BUG-364 matrix was decided 2026-11-19 00:00:00 (rule table decides).
- CRP-387 (large tools reimplementation): T5 is the same direction for this module; no duplicate work.
- CRP-363 (atom data design): same pattern for the atom data.

## 4. Questions For The Gate 1 Review

1. T4: App catalog in this CRP, or a separate CRP (it is a second domain with its own JSON store)? ANSWERED
   (operator 2026-12-10 00:00:00, A): in this CRP.
2. T3: templates under `docs/DataDesign-Proposals/blobs/templates/` (storage rule 3, LCM_Inventory), or in `LCM_AI`
   (which owns repository templates per the triad)? ANSWERED (operator 2026-12-10 00:00:00, A): `docs/DataDesign-Proposals/blobs/templates/`
   in LCM_Inventory, next to their only user.
3. Order: wait for the CRP-339 matrix decision, or load today's module matrix first? CLOSED (2026-12-10 00:00:00): void, the
   matrix was decided 2026-11-19 00:00:00 (BUG-364 section 4); T1 generates the tables from the rule table.
