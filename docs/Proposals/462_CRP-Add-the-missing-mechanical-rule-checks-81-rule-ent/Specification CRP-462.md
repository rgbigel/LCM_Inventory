# Specification: CRP-462

Module: docs/Proposals/462_CRP-Add-the-missing-mechanical-rule-checks-81-rule-ent/Specification CRP-462.md  
Purpose: Add the missing mechanical rule checks (81 rule entries)  
Path: LCM_Inventory/docs/Proposals/462_CRP-Add-the-missing-mechanical-rule-checks-81-rule-ent/Specification CRP-462.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 12:25:11

```yaml
CRP-ID: CRP-462
Title: Add the missing mechanical rule checks (81 rule entries)
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 12:25:11
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-373: these rule entries have no mechanical check yet. Review: this Specification.

## 2. Gate 0 Contract
### Target State
Each entry below has a relevance-checked check in `tools/lcm_rule_checks.py` or is marked not mechanizable in its table.

### Invariants and Exit Criteria
`docs/RuleChecks.md` shows no `no check yet`.

### Explicit Non-Goals
None beyond the default.

## 3. Rule entries (81)
- CMDRules: `errorlevel-handling`, `ascii-default`
- DisplayStandardsPolicy: `RULE-DSP-001`, `RULE-DSP-002`, `RULE-DSP-003`, `RULE-DSP-004`, `RULE-DSP-005`, `RULE-DSP-006`, `RULE-DSP-007`, `RULE-DSP-008`, `RULE-DSP-009`, `RULE-DSP-010`, `RULE-DSP-011`, `RULE-DSP-012`, `RULE-DSP-013`, `RULE-DSP-014`, `RULE-DSP-015`, `RULE-DSP-016`, `RULE-DSP-017`
- DocumentationStandardsPolicy: `RULE-DOC-003`, `RULE-DOC-003.1`, `RULE-DOC-004`, `RULE-DOC-005`, `RULE-DOC-006`, `RULE-DOC-007`, `RULE-DOC-010`, `RULE-DOC-012`, `RULE-DOC-013`
- ElevationPolicy: `RULE-ELEV-002`, `RULE-ELEV-004`, `RULE-ELEV-005`
- InvariantRules: `ascii-default`, `constant-string-apostrophes`, `indent-2`, `english-default-language`, `tool-and-log-timestamp-precision`, `universal-header-modification-timestamp-invariant`, `single-commit-version-increment-invariant`
- JsonRules: `schema-declaration`, `ascii-default`
- LanguagePolicy: `RULE-LANG-001`, `RULE-LANG-004`, `RULE-LANG-005`
- MethodEfficiencyPolicy: `RULE-ENV-003`
- PowerShellRules: `ps7-exclusive`, `inline-single-quotes`, `mandatory-ast-syntax-gate`, `ascii-default`, `no-posix-backslash-escapes`, `no-interpolated-calls`
- PowerShellStandardsPolicy: `RULE-PS-001`, `RULE-PS-002`, `RULE-PS-003`, `RULE-PS-006`, `RULE-PS-007`, `RULE-PS-008`, `RULE-PS-009`, `RULE-PS-010`, `RULE-PS-011`, `RULE-PS-012`, `RULE-PS-014`, `RULE-PS-015`, `RULE-PS-016`, `RULE-PS-017`, `RULE-PS-018`, `RULE-PS-019`, `RULE-PS-020`, `RULE-PS-022`, `RULE-PS-025`
- PythonRules: `RULE-PY-001`, `RULE-PY-002`, `RULE-PY-003`, `RULE-PY-006`, `RULE-PY-007`, `RULE-PY-009`, `RULE-PY-008`
- SubsystemGovernancePolicy: `RULE-SUB-001`, `RULE-SUB-002`, `RULE-SUB-004`, `RULE-SUB-005`, `RULE-SUB-006`
