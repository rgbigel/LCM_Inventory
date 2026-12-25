# Specification: CRP-373

Module: docs/Proposals/373_CRP-Readiness-Gate-Completeness-Against-The-Rules/Specification CRP-373.md  
Purpose: Readiness Gate Completeness Against The Rules  
Path: LCM_Inventory/docs/Proposals/373_CRP-Readiness-Gate-Completeness-Against-The-Rules/Specification CRP-373.md  
Authors: Rolf, Claude  
Version: 10.7.4  
Status: Suggested  
Date: 2026-12-21 13:34:13

```yaml
CRP-ID: CRP-373
Title: Readiness Gate Completeness Against The Rules
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-11-19 17:18:14
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-11-19: the LCM_Inventory readiness gate (Test-RepoReadiness.ps1, built 2026-11-19) stays; it is checked
directly against the rules for completeness only (not against the old gates); test code is aligned to the rules without
operator questions.

## 2. Gate 0 Contract

### Target State

T1 A rule-to-check table: every canonical rule ID with its mechanical check in the gate, or "not mechanizable".

T2 Missing mechanical checks are added; the Python unit tests (tests/test_*.py, unittest) run in gate 4 next to Pester.

### Invariants and Exit Criteria

- The gate keeps running the unit tests in a clean child process (BUG-364 T4).
- Exit: the table covers every rule ID; the gate runs Pester and the Python tests and passes.

### Explicit Non-Goals

- Re-implementing the old per-repository gates of other repositories.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## Operator Decisions (2026-11-19 17:32:57)

- Test isolation (tests writing into live stores) belongs to BUG-375; CRP-373 only references it and stays the rule-to-check completeness work.

## Carried-In Open Items

- From BUG-421 (2026-12-21): elevation catalog consistency is not checked by any readiness gate.
  1. `TestExternalTools.cmd`: admin level 3 in the catalog, but `Test-ExternalTools.ps1` has no elevated intent, so
     its elevated dispatch is refused. Catalog decision needed: lower the level or mark the intent elevated.
  2. `Export-LcmElevationPolicy.py` reports catalog violations (`non-admin-tool-invokes-elevated-atom`:
     `Show-Actions.ps1`, `Show-LastLog.ps1` -> `Invoke-InteractiveDesktop.ps1`; `Show-LcmDaemon.ps1` ->
     `LcmDesktopDaemon.ps1`). Candidate: `Export-LcmElevationPolicy.py --check` (exit 3 on violations) as a readiness
     check (RULE-ELEV-003).

## Carried From CRP-427 (2026-12-25)

- 11 findings of `Export-LcmElevationPolicy.py --check`: 7 callers of the retired `Invoke-InteractiveDesktop.ps1`, 3 of
  the old daemon scripts (`LcmDesktopDaemon.ps1`, `Register-LcmDesktopDaemon.ps1`), 1 of the mount worker's AHK helper.
- Retirement of `LcmDesktopDaemon.ps1` and `Invoke-InteractiveDesktop.ps1`.
