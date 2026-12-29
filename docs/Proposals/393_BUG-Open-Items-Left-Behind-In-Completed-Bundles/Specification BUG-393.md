# Specification: BUG-393

Module: docs/Proposals/393_BUG-Open-Items-Left-Behind-In-Completed-Bundles/Specification BUG-393.md  
Purpose: Open Items Left Behind In Completed Bundles  
Path: LCM_Inventory/docs/Proposals/393_BUG-Open-Items-Left-Behind-In-Completed-Bundles/Specification BUG-393.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-01 19:35:31

```yaml
CRP-ID: BUG-393
Title: Open Items Left Behind In Completed Bundles
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf
Date: 2026-12-01 19:34:39
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-01: CRP-386 was pushed while its Walkthrough still said "Not done: a display page (option B) can follow after the CRP-382 data service"; nothing carried it on. Open items must be passed on: a completion must never leave an open item only in a closed bundle. Fix: sweep existing bundles and carry every open item into a live CRP; completion gate (verified / COMPLETE) refuses while a bundle names an open item without a carry-over pointer.
- Review: this Specification only (Plan and Walkthrough not written yet). DOIT (BUG), started 2026-12-01 00:00:00; the full sweep output is reproducible with the read-only sweep described in T2.

## 2. Gate 0 Contract
### Target State
T1 No closed item (completed, pushed, superseded, withdrawn, rejected) is the only place of an open item: every open
item, "not done", follow-up or "can follow later" in its bundle carries a pointer to the live CRP/BUG that owns it now,
or a note that it is done or dropped (with the decision).

T2 The work list below is resolved item by item (done meanwhile / carried into a named live CRP or BUG as a
Specification open item / dropped by operator decision); the closed bundle gets the pointer.

T3 A completion gate prevents it from happening again: moving an item to verified and COMPLETE refuses while its
bundle names an open item without a pointer to another live item (bookkeeping wording such as problem descriptions
excluded); the `verified` ground rule (CRP-374) gets item (e): every open item is passed on.

### Invariants and Exit Criteria
- No open item is dropped silently; a drop needs an operator decision, recorded in the closed bundle.
- Exit: the sweep (`open-item wording without pointer` in closed bundles) reports only lines judged non-items; the gate
  refuses a test item with an unpointed open item and passes it once the pointer exists.

### Explicit Non-Goals
- Rewriting closed bundles beyond the pointer lines.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Work List From The Sweep (2026-12-01 00:00:00)

Read-only sweep of the bundles of 349 closed items: 67 lines with open-item wording, 61 without a pointer to another
item. Most are problem descriptions (false positives). Candidates for real open items left behind, to be judged one by
one:

| Item | Where | Wording |
|:---|:---|:---|
| CRP-386 | Walkthrough | display page (option B) - carried into CRP-382 on 2026-12-01 00:00:00 (the case that found this BUG) |
| CRP-332 | Implementation Plan section 3 | "Not Done (deliberately)" |
| CRP-345 | Walkthrough | 8 external executables only "registered for documentation" (classification, path, version still open) |
| CRP-346 | Specification | post-mount image identity verification (follow-up) |
| BUG-347 | Specification | `Access-Control-Allow-Origin: *` on read-only display routes (follow-up) |
| BUG-348 | Plan "Open Items", Walkthrough | items 1, 2, 5, 6 decisions; push dry run and Maintenance button live tests |
| BUG-352 | Specification | browser tests still to be done by the operator |
| CRP-354 | Walkthrough | button not yet clicked in the browser |
| CRP-361 | Plan "Open Items" | Notepad++ placement wiring (operator choice) |
| BUG-364 | Specification section 3 | lifecycle transition matrix (operator decision) |
| BUG-365 | Plan "Open Items" | (to read) |
| CRP-366 | Plan "Open Items", Specification | subsystem launches (LCM_Tools, HaSSD06, HaSSD06_Inventory, LCM_Supervision) |
| BUG-370 | Plan "Open Items" | (to read) |
| BUG-375 | Plan / Specification "Open Item" | reset of the polluted intent statistics (operator decision) |
| CRP-204, CRP-212, CRP-247 | Walkthrough / Specification | follow-up / deferred to follow-on proposals (older, to check) |
