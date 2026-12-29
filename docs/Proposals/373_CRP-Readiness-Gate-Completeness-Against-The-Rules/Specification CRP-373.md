# Specification: CRP-373

Module: docs/Proposals/373_CRP-Readiness-Gate-Completeness-Against-The-Rules/Specification CRP-373.md  
Purpose: Readiness Gate Completeness Against The Rules  
Path: LCM_Inventory/docs/Proposals/373_CRP-Readiness-Gate-Completeness-Against-The-Rules/Specification CRP-373.md  
Authors: Rolf, Claude  
Version: 10.7.4  
Status: Pushed  
Date: 2026-12-21 13:34:13

```yaml
CRP-ID: CRP-373
Title: Readiness Gate Completeness Against The Rules
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-11-19 17:18:14
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-11-19: the LCM_Inventory readiness gate (Test-RepoReadiness.ps1, built 2026-11-19 00:00:00) stays; it is checked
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

## Carried-In Items, Settled 2026-12-27 00:00:00

- `TestExternalTools` catalog level (BUG-421): settled. Tool `admin` 0 and intents not elevated agree.
- Elevation catalog check as a readiness gate (BUG-421): settled, no. The check is `CheckElevation`, run on request or
  after a change of the elevation rules, never by a runtime procedure (operator, BUG-457, RULE-ELEV-001).
- Mount worker AHK helper finding (CRP-427): fixed in BUG-457.
- Retirement of `Invoke-InteractiveDesktop.ps1` and `LcmDesktopDaemon.ps1` (replaced by `do.exe`, CRP-320): moved to
  CRP-458.

## Operator Decisions (2026-12-27 00:00:00)

- Gate 6 of `Test-GeneralReadiness.ps1` (the `$ElevatedOperations` list check) is removed.
- Added rule checks run at a publish gate, each protected by a relevance check. Relevance (operator 2026-12-27 00:00:00):
  - Default: a check runs at publish when its rule file, or a file the rule applies to, changed on disk since its last
    passing run (no Git state, RULE-REV-015); a failed run stores nothing.
  - Exception: where a rule is already enforced at run time (elevation, by the DO daemon), only the rule file and its
    settings make the check relevant.
  - Every check can also be run on request.
