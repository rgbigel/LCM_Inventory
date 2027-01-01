# Specification: BUG-543

Module: docs/Proposals/543_BUG-Major-cleanup-faults-that-block-its-next-use/Specification BUG-543.md  
Purpose: Major cleanup: faults that block its next use  
Path: LCM_Inventory/docs/Proposals/543_BUG-Major-cleanup-faults-that-block-its-next-use/Specification BUG-543.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: Suggested  
Date: 2027-01-01 20:28:22

```yaml
CRP-ID: BUG-543
Title: Major cleanup: faults that block its next use
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 20:28:22
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Faults in LCM_Inventory/tools/Invoke-LcmMajorCleanup.ps1 (CRP-355) that stand in the way of its next use. Found by reading the code on 2027-01-01; its 5 tests pass and no run was made on the workspace.
1. The release register in Major_Version_Milestone_Rollup.md has no row for 11.0.0 and nothing adds one: at major 12 -Report stops.
2. The "no release above major" message is never shown: under StrictMode the empty array index fails first.
3. The reconciliation step calls Sync-LcmProposalsDb.ps1 -Action Verify, which reports retired for the live store.
4. The further deletion candidates are a fixed list of 10.x one-off files, partly in the removed Cmd folder.
5. -Apply checks that an entry stays in the workspace on the unnormalized path, so a path with .. passes.
6. The ledger file gets a fixed header version 10.7.4, and the log block is written with CRLF.
7. Scope: scratch and Deletions folders (RULE-DOC-006) are never selected. New item because: Self-found faults in a permanent tool (RULE-LCM-010); no open item covers the major cleanup (2027-01-01).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
