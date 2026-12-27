# Specification: CRP-461

Module: docs/Proposals/461_CRP-BCR-baseline-commands-one-operation-each-backup-fi/Specification CRP-461.md  
Purpose: BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced  
Path: LCM_Inventory/docs/Proposals/461_CRP-BCR-baseline-commands-one-operation-each-backup-fi/Specification CRP-461.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 12:13:46

```yaml
CRP-ID: CRP-461
Title: BCR baseline commands: one operation each, backup file date, stale unpinned baseline replaced
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 12:13:46
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-27. `bcr -Unpin` mounted the newest image elsewhere and left the stale drive mounted. `-Unpin` is
replaced by `-UseDrive <X:>`; no further commands are needed. Review: this Specification.

## 2. Gate 0 Contract
### Target State
- `bcr` has no `-Unpin`.
- `bcr -UseDrive F:` clears the pin, and reviews the newest Macrium backup file on F:; an older baseline mounted there
  is unmounted first.
- The date of a baseline comes only from the Macrium backup file, never from a log inside the image.

### Invariants and Exit Criteria
- RULE-REV-013 applies before an unmount: changes or review markers on the drive need the operator's yes.
- RULE-REV-012 is changed with it (baseline identity; unmount by `-UseDrive`).
- Macrium assigns the first free letter: when F: cannot be obtained, `bcr` stops and says why.

### Explicit Non-Goals
Separate unpin, unmount or refresh commands.
