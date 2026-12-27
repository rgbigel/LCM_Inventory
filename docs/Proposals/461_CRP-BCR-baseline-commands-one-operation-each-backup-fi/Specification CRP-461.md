# Specification: CRP-461

Module: docs/Proposals/461_CRP-BCR-baseline-commands-one-operation-each-backup-fi/Specification CRP-461.md  
Purpose: BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced  
Path: LCM_Inventory/docs/Proposals/461_CRP-BCR-baseline-commands-one-operation-each-backup-fi/Specification CRP-461.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-27 12:13:46

```yaml
CRP-ID: CRP-461
Title: BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 12:13:46
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-27: (1) The baseline date comes only from the Macrium backup file; never mix it with the last log entry inside the image (changes RULE-REV-012 baseline identity). (2) A stale baseline that is unpinned is ELIGIBLE for unmount; the next bcr mounts the latest baseline in its place (changes "tools never dismount", RULE-REV-012; the change check of RULE-REV-013 stays to be decided). (3) Commands that each do exactly one operation: unpin (no mount, no window), unmount <drive>, refresh <drive>. Observed: bcr -Unpin cleared an empty pin, then mounted the newest image on G: and opened a window while F: stayed mounted.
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
