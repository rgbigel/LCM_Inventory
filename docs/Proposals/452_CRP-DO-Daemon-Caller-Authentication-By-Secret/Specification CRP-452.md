# Specification: CRP-452

Module: docs/Proposals/452_CRP-DO-Daemon-Caller-Authentication-By-Secret/Specification CRP-452.md  
Purpose: DO Daemon Caller Authentication By Secret  
Path: LCM_Inventory/docs/Proposals/452_CRP-DO-Daemon-Caller-Authentication-By-Secret/Specification CRP-452.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-26 13:43:49

```yaml
CRP-ID: CRP-452
Title: DO Daemon Caller Authentication By Secret
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-26 13:43:49
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-26 00:00:00 (former workplan decision D-36): the DO daemon authenticates callers by a secret that a web page cannot obtain, never by a self-declared caller field. The CRP-309 tokens are inadequate; the BUG-347 guard (foreign origin 403, non-JSON 415) is only the first layer. The current daemon code has not been checked against this.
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
