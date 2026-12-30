# Specification: CRP-506

Module: docs/Proposals/506_CRP-DO-gateway-contract/Specification CRP-506.md  
Purpose: DO gateway contract  
Path: LCM_Inventory/docs/Proposals/506_CRP-DO-gateway-contract/Specification CRP-506.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 20:08:50

```yaml
CRP-ID: CRP-506
Title: DO gateway contract
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 20:08:34
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: DO is highly important and has no proper contract. State its behaviour as binding requirements with implementation text and tests; check whether DO and the standard displays belong into an App structure.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
The DO gateway has a binding contract: every behaviour a caller relies on is a requirement, has its place in the
implementation document and has a test. It covers the command switches, exit codes, the route decision, elevation and
refusal, starting a stopped daemon, the decision on a timeout, the request and answer of `/execute`, and the log.

### Invariants and Exit Criteria
- Requirement, implementation text and test are written together, one behaviour group at a time.
- The contract states what `do.exe` does today; a difference between intent and code is shown to the operator.
- `go vet` and `go test` pass.

### Explicit Non-Goals
- No new behaviour. The display pages and their daemon routes are a separate contract.
