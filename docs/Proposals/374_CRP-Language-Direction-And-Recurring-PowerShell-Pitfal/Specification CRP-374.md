# Specification: CRP-374

Module: docs/Proposals/374_CRP-Language-Direction-And-Recurring-PowerShell-Pitfal/Specification CRP-374.md  
Purpose: Language Direction And Recurring PowerShell Pitfalls  
Path: LCM_Inventory/docs/Proposals/374_CRP-Language-Direction-And-Recurring-PowerShell-Pitfal/Specification CRP-374.md  
Authors: Rolf, Claude  
Version: 10.7.4  
Status: In Progress  
Date: 2026-12-26 13:43:09

```yaml
CRP-ID: CRP-374
Title: Language Direction And Recurring PowerShell Pitfalls
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-12-09 21:06:12
Status: In Progress
Plan-State: in_progress
Progress-State: in_progress
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-11-19 00:00:00 (recommendations accepted): Python is the default for new tools; existing PowerShell tools are
rewritten in Python instead of adjusted, gradually and never as a one-time effort; Go for daemon-class code; PowerShell
only where unavoidable, and the PowerShell errors we keep making are eliminated through PowerShellRules; AI ad-hoc work
in .py files.

## 2. Gate 0 Contract

### Target State

T1 A canonical language-selection rule (LanguagePolicy or a new rule ID) stating the direction above.

T2 PowerShellRules / PowerShellStandardsPolicy gain rules against the recurring errors seen on 2026-11-19: backtick
sequences inside double-quoted native arguments, inline `-c` code through PowerShell, line-ending dependent text
anchors, StrictMode and module scope leaking into child work (Pester in-process), `Set-Content` / `Out-File` writing
CRLF.

T3 Synced per RULE-AUTH-002 (AGENTS.md, Cross-Reference, Claude adapter, hashes).

### Invariants and Exit Criteria

- Exit: rules in place and synced; RULE-PY-010 (interpreter registry, CRP-366) referenced, not duplicated.

### Explicit Non-Goals

- Rewriting existing tools in this CRP (they move when touched).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## Operator Decisions (2026-11-19 17:32:57)

- New obligations get new rule IDs (e.g. `RULE-LANG-006`, `RULE-PS-026` onward); existing rules stay unchanged.

## Operator Decision (2026-12-01 17:38:32): `verified` ground rule (Q3 of 2026-11-20 00:00:00, option B)

Absorbed into this CRP's rule change set (D-44 step 8) as an open item: a new rule ID in ProposalReviewFlowPolicy
(lifecycle), synced per T3. Applied as working practice from CRP-358 on, before it is codified.

At `verified`:
- (a) all code and documentation changes of the accepted Gate 0 clauses are done;
- (b) the mechanical pre-tests (syntax gate, unit tests, dry run) pass and their results are in the Walkthrough;
- (c) the live test script is registered in `lcm_live_review.py`, one step per Gate 0 clause;
- (d) ledger state and Specification header agree.
- (e) every open item is passed on: named in a live item (`-> carried into <ID>`) or marked `DONE` / `DROPPED`
  (operator decision); enforced since BUG-393 by `tools/lcm_open_items.py check` in the move to `verified` and in`
  `COMPLETE`.

After `verified` only the handover remains (review list and live test run). A content change after that point
reopens the item to `in_progress`.

## Absorbed From CRP-358 (2026-12-01 18:18:00)

- Open item for this rule change set: RULE-EFF-001 (auto-accepted artifacts) and RULE-LCM-004 (review-exempt
  `LCM_Inventory` paths) name `docs/Proposals/_blobs/` (ledger item texts, internal representations of
  proposals.db columns; operator 2026-12-01 00:00:00). The tools apply it already (CRP-358).

## Observed PowerShell Pitfalls 2026-12-01 00:00:00 (input for T2, from CRP-358)

- The comma binds tighter than `+`: `@(@($old, $text + "`n"))` builds three elements; the replacement text was silently
  cut (three times in one session).
- `@(@($a, $b))` with a single inner pair flattens to `@($a, $b)`; iterating pairs then iterates strings.
- Variable names are case-insensitive: a loop counter `$i` overwrote a path variable `$I`; a deployment copy then
  targeted a relative path and did nothing.
- Under Pester, a module-scope variable initialized at import was not visible in one call path (StrictMode error);
  read module state null-safe (`Get-Variable -Scope Script -ErrorAction SilentlyContinue`).
- Remedy used: multi-pair text edits through a Python patch script (exact-count replacements), never PowerShell arrays.

## Operator Remark (2026-12-09 17:47:27): rule naming (for the rule work)

- The rules the hooks and gates apply are named by the wrong family: `RULE-EFF-001` / `RULE-EFF-002` point to
  efficiency, but what they govern (administrative data is never review-gated and is committed with every commit,
  BUG-395 Spec section 4) is fundamental methodology. Correct the naming (and the citations in hooks, gates and
  tool headers) when the rule set is worked on; the BUG-395 RULE-EFF-002 amendment itself is already applied.

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- inline Python -c code in four PowerShell tools moves into .py files (from CRP-366) [source: CRP-366 Implementation Plan CRP-366.md]

## Future Work: pytest As Workspace Python Test Runner (operator 2026-12-09 00:00:00, from CRP-396)

- Install pytest in the workspace `.venv` and register it (tools.db `runtimes`, RULE-PY-010); switch the Python
  test runners to it. Existing `unittest` tests run under pytest unchanged. Gains: `parametrize` for table-driven
  cases, `tmp_path` fixtures, plain `assert` with value diffs. Decision on scope (all repos at once) at its CDR.
  Until then new Python tests use `unittest` (CRP-396).
