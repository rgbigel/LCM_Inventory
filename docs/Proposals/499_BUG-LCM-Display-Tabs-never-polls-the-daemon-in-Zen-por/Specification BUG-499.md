# Specification: BUG-499

Module: docs/Proposals/499_BUG-LCM-Display-Tabs-never-polls-the-daemon-in-Zen-por/Specification BUG-499.md  
Purpose: LCM Display Tabs never polls the daemon in Zen: port in match patterns  
Path: LCM_Inventory/docs/Proposals/499_BUG-LCM-Display-Tabs-never-polls-the-daemon-in-Zen-por/Specification BUG-499.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: Suggested  
Date: 2026-12-30 13:45:03

```yaml
CRP-ID: BUG-499
Title: LCM Display Tabs never polls the daemon in Zen: port in match patterns
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 13:45:03
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 3
App-ID: None
```

---

## 1. Executive Summary & Intent
Finding 2026-12-29 (CRP-414), likely cause, fix not tested: Firefox-based browsers do not accept a port in match patterns. extensions/lcm-display-tabs/manifest.json permissions and TAB_PATTERNS in background.js use http://127.0.0.1:9876/*. Remedy: http://127.0.0.1/* and http://localhost/*, check port 9876 in code, rebuild and reinstall the extension. Awaits operator go.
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
