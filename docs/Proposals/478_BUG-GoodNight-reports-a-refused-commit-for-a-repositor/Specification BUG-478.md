# Specification: BUG-478

Module: docs/Proposals/478_BUG-GoodNight-reports-a-refused-commit-for-a-repositor/Specification BUG-478.md  
Purpose: BUG: GoodNight reports a refused commit for a repository with nothing to stage  
Path: LCM_Inventory/docs/Proposals/478_BUG-GoodNight-reports-a-refused-commit-for-a-repositor/Specification BUG-478.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Completed  
Date: 2026-12-29 12:37:05

```yaml
CRP-ID: BUG-478
Title: BUG: GoodNight reports a refused commit for a repository with nothing to stage
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-29 12:37:05
Status: Completed
Plan-State: completed
Progress-State: completed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-29 00:00:00 (fix the GoodNight root commit). The root repository records SystemConfiguration as a nested repository; GoodNight committed the root before it, add -A staged nothing, git commit exited 1 and the warning said hook or git refused.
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

## Defect and fix

The root repository records `SystemConfiguration` as a nested repository. GoodNight committed the root first; with only uncommitted changes inside the nested repository, `git add -A` staged nothing, `git commit` exited 1 and the warning read "hook or git refused". Fix in `tools/Invoke-LCM_GoodNight.ps1`: the root is committed last, a repository with nothing staged is skipped.

Why the entry exists: it was added by root commit `5c08d5d` (2026-11-12 00:00:00) when `LCM_SystemConfiguration` became `SystemConfiguration`; the root `.gitignore` lists the child repositories by name and lacks this one. There is no `.gitmodules`. Operator 2026-12-29: remove the entry as part of this BUG. Done: `/SystemConfiguration/` added to the root `.gitignore`, the entry removed from the root index; the folder and its repository are unchanged.
