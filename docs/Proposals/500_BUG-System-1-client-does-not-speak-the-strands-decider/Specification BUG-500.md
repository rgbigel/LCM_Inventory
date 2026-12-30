# Specification: BUG-500

Module: docs/Proposals/500_BUG-System-1-client-does-not-speak-the-strands-decider/Specification BUG-500.md  
Purpose: System-1 client does not speak the strands-decider request and response format  
Path: LCM_Inventory/docs/Proposals/500_BUG-System-1-client-does-not-speak-the-strands-decider/Specification BUG-500.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-30 14:07:52

```yaml
CRP-ID: BUG-500
Title: System-1 client does not speak the strands-decider request and response format
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 14:07:52
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Found 2026-12-30 (CRP-498 test): Invoke-LcmSystemOneClient.ps1 posts proposal_id/context/intent/timestamp to /v1/systemone; strands-decider 0.5.0 requires state and questions and answers 422. The client also reads choice/decision/confidence at the top level, the server returns them below answers.<name>. Not fixed; LEV stays out of rule checking.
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
