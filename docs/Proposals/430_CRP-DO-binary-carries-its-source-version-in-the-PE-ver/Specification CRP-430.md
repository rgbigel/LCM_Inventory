# Specification: CRP-430

Module: docs/Proposals/430_CRP-DO-binary-carries-its-source-version-in-the-PE-ver/Specification CRP-430.md  
Purpose: DO binary carries its source version in the PE version resource  
Path: LCM_Inventory/docs/Proposals/430_CRP-DO-binary-carries-its-source-version-in-the-PE-ver/Specification CRP-430.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-22 13:44:21

```yaml
CRP-ID: CRP-430
Title: DO binary carries its source version in the PE version resource
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 13:44:21
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22 (BUG-429 review): the DO display shows the PE header of DoT/do.exe, but the binary has no version resource (FileVersion / ProductVersion empty), so the display cannot show the source version (now 10.2.20, the Version reported by /status from daemon.go). Target: every build of src/do embeds the source version (and product name) in the PE version resource, from the one version constant of the source, and the DO display shows it.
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
