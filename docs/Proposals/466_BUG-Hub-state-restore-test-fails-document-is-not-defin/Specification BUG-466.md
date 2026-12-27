# Specification: BUG-466

Module: docs/Proposals/466_BUG-Hub-state-restore-test-fails-document-is-not-defin/Specification BUG-466.md  
Purpose: Hub state restore test fails: document is not defined  
Path: LCM_Inventory/docs/Proposals/466_BUG-Hub-state-restore-test-fails-document-is-not-defin/Specification BUG-466.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 16:15:19

```yaml
CRP-ID: BUG-466
Title: Hub state restore test fails: document is not defined
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 16:15:19
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
tests/ControlHubLaunchFilters.test.cjs, test 'Hub publication and presentation restore retain repo, review mode, state/event and selection': LcmDisplayRestoreState uses document, the test context has none (ReferenceError at line 102), so the restore comparison never runs. Fails the same way with the committed Hub template. No readiness gate runs this test file. Registered and fix ordered by operator 2026-12-27.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The restore test runs to its comparison and all tests of the file pass.

### Invariants and Exit Criteria
`node --test tests/ControlHubLaunchFilters.test.cjs` reports no failure; the Hub template is not changed for this item.

### Explicit Non-Goals
Running the Node tests in a readiness gate.
