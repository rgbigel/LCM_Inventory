```yaml
CRP-ID: CRP-266
Title: Standard Display Model Controller Architecture
Scope: LCM_Inventory
Baseline-Version: 10.2.0
Author: rgbig
Date: 2026-10-13 12:55:58
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 0
App-ID: None
```

---

## 1. Executive Summary & Intent
CRP-266 was accepted and pushed with design documents only (`Requirements.md`, `Architecture.md`, `Implementation.md`);
the design was not built. Reinstated and ordered by the operator 2026-12-27 00:00:00.
Review: this Specification.

State on disk, 2026-12-27:

| Requirement | State |
|---|---|
| Typed Standard Display Interface, contract catalog `data/catalog/contracts.json` | missing |
| Control Hub submits typed requests, no PowerShell command strings | missing: the Hub builds `pwsh ... Invoke-ProposalAction.ps1` strings and posts them |
| Expected state revision, impact preview, structured errors | missing |
| Status Control as sole transition authority | partial: lifecycle tables (CRP-398) hold the transitions |
| Cohort, flow-switch and FIX validation as tested atoms | missing: inside the large lifecycle scripts |

## 2. Gate 0 Contract
### Target State
- A controller offers three typed operations on a target (CRP, COH, workspace): state, preview, execute; with the
  expected state revision and structured errors. Contracts in `config/contracts.json` (operator
  2026-12-27 00:00:00; the requirement named `data/catalog/`, which review commits skip).
- Eligibility of every lifecycle, cohort, flow-switch and FIX action comes from one tested status module.
- The Control Hub renders that state and sends typed requests; it assembles no command strings.

### Invariants and Exit Criteria
- Lifecycle and governance behaviour is unchanged; an invalid or stale request changes nothing.
- The preview of a multi-member action equals its result; unit tests per status atom and contract tests per request.

### Explicit Non-Goals
Migration of other displays; removing the generic `/execute` route.
