# Specification: BUG-526

Module: docs/Proposals/526_BUG-LCM-version-lines-in-the-session-files-are-not-che/Specification BUG-526.md  
Purpose: BUG: LCM version lines in the session files are not checked against version.json  
Path: LCM_Inventory/docs/Proposals/526_BUG-LCM-version-lines-in-the-session-files-are-not-che/Specification BUG-526.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 08:36:37

```yaml
CRP-ID: BUG-526
Title: BUG: LCM version lines in the session files are not checked against version.json
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 08:36:37
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
ACTIVE_SESSION.md and ACTIVE_CONTEXT.md still stated LCM 10.8 after version.json moved to 11.0; no tool checks these lines. Fix: GoodNight checks and corrects them before its checkpoint commit. New item because: Operator instruction 2027-01-01: register as own BUG and close it immediately.
- Review: none; operator instruction IMMEDIATELY (2027-01-01).

## 2. Gate 0 Contract
### Target State
After every GoodNight the statements of the current LCM version in `ACTIVE_SESSION.md` and `ACTIVE_CONTEXT.md` equal
`LCM_AI/.agents/version.json`.

### Invariants and Exit Criteria
1. The four stale lines state the version of version.json.
2. GoodNight runs the check before its checkpoint commit; a failure never stops it.
3. Dated history keeps its version; line endings stay.

### Explicit Non-Goals
Other hand-written statements of the session files.
