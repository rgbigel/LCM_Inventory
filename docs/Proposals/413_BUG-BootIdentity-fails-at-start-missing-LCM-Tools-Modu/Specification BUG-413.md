# Specification: BUG-413

Module: docs/Proposals/413_BUG-BootIdentity-fails-at-start-missing-LCM-Tools-Modu/Specification BUG-413.md  
Purpose: BootIdentity fails at start: missing LCM_Tools Modules LoggingTools.psm1  
Path: LCM_Inventory/docs/Proposals/413_BUG-BootIdentity-fails-at-start-missing-LCM-Tools-Modu/Specification BUG-413.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Withdrawn  
Date: 2026-12-19 14:26:32

```yaml
CRP-ID: BUG-413
Title: BootIdentity fails at start: missing LCM_Tools Modules LoggingTools.psm1
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 14:26:32
Status: Withdrawn
Plan-State: withdrawn
Progress-State: deferred
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
BootIdentity (LCM_Tools/tools/BootIdentity.ps1, trampoline BootIdentity.cmd) fails at start, also for -h: line 30 imports LCM_Tools\Modules\LoggingTools.psm1, which does not exist (Import-Module error, exit 1). Found 2026-12-19 00:00:00 by Claude while testing the Tool Intents call counters (CRP-410 live test). Not started; operator decides when.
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
