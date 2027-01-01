# Specification: CRP-529

Module: docs/Proposals/529_CRP-Tool-Explorer-implement-the-five-missing-actions-i/Specification CRP-529.md  
Purpose: Tool Explorer: implement the five missing actions in the DO daemon  
Path: LCM_Inventory/docs/Proposals/529_CRP-Tool-Explorer-implement-the-five-missing-actions-i/Specification CRP-529.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 09:36:43

```yaml
CRP-ID: CRP-529
Title: Tool Explorer: implement the five missing actions in the DO daemon
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 09:36:43
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Replaces CRP-504 (withdrawn): implement Rename, Delete short name, Archive, Cleanup and Add option. New item because: Operator 2027-01-01: withdraw CRP-504 and implement the functions.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The five actions of the Tool Explorer work through the DO daemon instead of answering 501. Behaviour follows the
retired controller (root history, `563edc9~1:.lcm/modules/LcmDaemon/Classes/DaemonActionController.ps1`), adapted to
the current layout (tools.db, overrides file, DoT launchers):
- Add option: a new Subsystem, Role or Category value is stored and offered again.
- Delete short name: removes one launcher, never the last one, and the next catalog build does not recreate it.
- Cleanup: shows, then deletes, the chosen tool's logs and retired snapshots; only files named `<tool>-*`.
- Archive: moves the script to `data/retired_tools/<tool>/` with a time stamp and rebuilds the catalog.
- Rename: renames the script and its short name and rebuilds the catalog.

### Invariants and Exit Criteria
Each action is covered by a Go or Python test on a temporary tree; a refused action changes nothing; every deletion or
move is confirmed on the page and logged. Logic in a Python tool, the daemon only calls it (RULE-EFF-011).

### Explicit Non-Goals
Other Tool Explorer features; the page layout.

## Added by the operator (2027-01-01, choice B with the stepper)
References to a script (repository files, scheduled tasks, URL handlers, FileMenu commands) stop Rename and Archive.
Each is decided in a review table stepped through in the chat; the operator may also proceed and leave them.

## Added by the operator (2027-01-01, item states)
Showing a review table or a row names each item's ledger state; this is a rule (RULE-LCM-037).

## Open Items

Carried to CRP-528.
