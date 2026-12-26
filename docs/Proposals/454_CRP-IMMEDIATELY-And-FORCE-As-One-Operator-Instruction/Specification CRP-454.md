# Specification: CRP-454

Module: docs/Proposals/454_CRP-IMMEDIATELY-And-FORCE-As-One-Operator-Instruction/Specification CRP-454.md  
Purpose: IMMEDIATELY And FORCE As One Operator Instruction  
Path: LCM_Inventory/docs/Proposals/454_CRP-IMMEDIATELY-And-FORCE-As-One-Operator-Instruction/Specification CRP-454.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Completed  
Date: 2026-12-26 15:03:19

```yaml
CRP-ID: CRP-454
Title: IMMEDIATELY And FORCE As One Operator Instruction
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-26 15:03:19
Status: Completed
Plan-State: completed
Progress-State: completed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-26: (1) FORCE, the -Force lifecycle switch and the ShowCM Force button are aliases of IMMEDIATELY: implicit acceptance, AR-BC may be skipped; code rules, documentation updates and correct administrative data are never skipped. The order form is "IMMEDIATELY COMPLETE", not a parameter. -Force of unrelated tools (e.g. dismount) is unchanged. (2) Proposed by Claude, not yet confirmed: one instruction applies to the named target, ends at completed, is not inherited by reopen, reinstate or new items, gives no relief at push; no BUG reclassification and no quality deferral. (3) Operator decision B: IMMEDIATELY on a single cohort member (head or not) accepts only that member; it needs no review and the cohort completes once the others are reviewed. IMMEDIATELY COH-nnn covers all members. Affects RULE-LCM-002/007/008/014/026, RULE-REV-001, their rationale documents, Invoke-ProposalAction, completion tooling and ShowCM.
- Review: completed without review (operator IMMEDIATELY); the Walkthrough records where the result deviates from this text.

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.
