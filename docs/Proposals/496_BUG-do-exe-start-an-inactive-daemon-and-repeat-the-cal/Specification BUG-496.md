# Specification: BUG-496

Module: docs/Proposals/496_BUG-do-exe-start-an-inactive-daemon-and-repeat-the-cal/Specification BUG-496.md  
Purpose: do.exe: start an inactive daemon and repeat the call; report a timeout as timeout, not unreachable  
Path: LCM_Inventory/docs/Proposals/496_BUG-do-exe-start-an-inactive-daemon-and-repeat-the-cal/Specification BUG-496.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 13:20:13

```yaml
CRP-ID: BUG-496
Title: do.exe: start an inactive daemon and repeat the call; report a timeout as timeout, not unreachable
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 13:20:13
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: when the DO daemon is not active, do not circumvent by running locally; start the daemon and repeat the action. Observed 2026-12-30 13:17: do.exe -elevated -sync answered "unreachable (context deadline exceeded)" although the daemon (PID 9912) was online and had started the command (Set-ExtVolumeLabel); a repeat must therefore happen only when the daemon did not receive the call (connect failure), never after a timeout. src/do/client.go:130-151.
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

## Open Items

- A sync command longer than -timeout: the daemon kills only its direct child; a grandchild keeps running and holds the answer back. CARRIED to BUG-502 (operator 2026-12-30).
