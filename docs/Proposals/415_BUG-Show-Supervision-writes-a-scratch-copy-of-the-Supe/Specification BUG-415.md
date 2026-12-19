# Specification: BUG-415

Module: docs/Proposals/415_BUG-Show-Supervision-writes-a-scratch-copy-of-the-Supe/Specification BUG-415.md  
Purpose: Show-Supervision writes a scratch copy of the Supervision Hub inside LCM_Supervision  
Path: LCM_Inventory/docs/Proposals/415_BUG-Show-Supervision-writes-a-scratch-copy-of-the-Supe/Specification BUG-415.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-19 15:07:18

```yaml
CRP-ID: BUG-415
Title: Show-Supervision writes a scratch copy of the Supervision Hub inside LCM_Supervision
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 15:07:18
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
LCM_Supervision/tools/Show-Supervision.ps1 (lines 45-48, 95) creates LCM_Supervision/scratch/ and writes SUPERVISION_HUB.html there besides data/artifacts/SUPERVISION_HUB.html. RULE-LCM-034 / RULE-SUB-008 forbid scratch/ in child LCM_* repositories; the publish readiness check (Gate 7, LCM Inventory exclusivity) refused LCM_Supervision on 2026-12-19 (publish of CRP-363 / CRP-410). Workaround on 2026-12-19: the generated copy was deleted so the publish could finish; the next render recreates it. Fix: drop the scratch copy.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- `LCM_Supervision/tools/Show-Supervision.ps1` writes the Supervision Hub only to
  `LCM_Supervision/data/artifacts/SUPERVISION_HUB.html`; it creates no `LCM_Supervision/scratch/`.

### Invariants and Exit Criteria
- A render (`Show-Supervision.ps1 -NoLaunch`) leaves no `scratch/` folder; the artifact is written.
- `Test-GeneralReadiness.ps1 -RepositoryPath LCM_Supervision` passes Gate 7 (LCM Inventory exclusivity).
- Parser 0 errors; UTF-8 without BOM, LF.

### Explicit Non-Goals
- No other change to the Supervision Hub page or its data.