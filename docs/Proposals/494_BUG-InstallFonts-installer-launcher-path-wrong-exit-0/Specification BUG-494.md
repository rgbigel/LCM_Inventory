# Specification: BUG-494

Module: docs/Proposals/494_BUG-InstallFonts-installer-launcher-path-wrong-exit-0/Specification BUG-494.md  
Purpose: InstallFonts: installer launcher path wrong, exit 0 after failures, Windows PowerShell fallback  
Path: LCM_Inventory/docs/Proposals/494_BUG-InstallFonts-installer-launcher-path-wrong-exit-0/Specification BUG-494.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 12:35:32

```yaml
CRP-ID: BUG-494
Title: InstallFonts: installer launcher path wrong, exit 0 after failures, Windows PowerShell fallback
Scope: bug
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 12:35:32
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Found 2026-12-30 while onboarding (CRP-394), recorded in InstallFonts docs/Implementation.md: InstallFonts_Install.cmd points to a path that does not exist; InstallFonts.ps1 exits 0 when files failed; the launchers fall back to Windows PowerShell (RULE-PS-019).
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
