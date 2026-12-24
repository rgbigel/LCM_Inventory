# Specification: CRP-443

Module: docs/Proposals/443_CRP-Rule-Implementation-readable-per-rule-documentatio/Specification CRP-443.md  
Purpose: Rule-Implementation: readable per-rule documentation section (interim)  
Path: LCM_Inventory/docs/Proposals/443_CRP-Rule-Implementation-readable-per-rule-documentatio/Specification CRP-443.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Review  
Date: 2026-12-24 14:18:43

```yaml
CRP-ID: CRP-443
Title: Rule-Implementation: readable per-rule documentation section (interim)
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-24 14:18:43
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
New LCM_AI/docs/Rule-Implementation (README + one page per policy): rule ID, goal, demand, enforcement. No tool or rule text changes; cross reference and docs/Rules stay; not yet the single source.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- `LCM_AI/docs/Rule-Implementation/` holds `README.md` and one page per canonical rule file (same file names, 21 pages).
- Every rule of `LCM_AI/.agents/rules/` has exactly one entry: identifier linked to its rule file, goal (why), what it asks, what enforces it.
- The README explains how `.agents` fits together and states the interim status: the rule files are binding, these pages explain them, and they are not yet the single source.
- `LCM_AI/README.md`, `docs/README.md` or `docs/Architecture.md` link to the section; stale content of `LCM-Rules-Cross-Reference.md` is corrected in place.

### Invariants and Exit Criteria
- No change to any rule text or tool; `LCM-Rules-Cross-Reference.md` and `docs/Rules/` keep path and structure.
- "Enforced by" calls something a gate only after its code was read; other tools are listed because they carry out or cite the rule, and the README says their behaviour was not tested; otherwise it says discipline or no check known.
- A goal not found in the historical text is marked "(inferred)".
- Coverage check: each rule identifier has one entry, no unknown identifier, all relative links resolve; UTF-8 without BOM, LF, DOX headers.

### Explicit Non-Goals
- Tool adaptation, retirement of documents, generated `Show*` entries and a permanent coverage gate (CRP-444).

## 3. Open Items (carried by CRP-444)
- Adapt `Show-Rules.ps1`, `build_offline_docs.py`, `LcmDisplayDependencies.psm1`, `Sync-LcmCatalogMacros.ps1`. Carried to CRP-444.
- Retire the cross reference and `docs/Rules/` and update the rules and documents that name them. Carried to CRP-444.
