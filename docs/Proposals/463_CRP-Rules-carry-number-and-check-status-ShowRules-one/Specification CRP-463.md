# Specification: CRP-463

Module: docs/Proposals/463_CRP-Rules-carry-number-and-check-status-ShowRules-one/Specification CRP-463.md  
Purpose: Rules carry number and check status; ShowRules one row per rule; RuleChecks.md retired  
Path: LCM_Inventory/docs/Proposals/463_CRP-Rules-carry-number-and-check-status-ShowRules-one/Specification CRP-463.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-27 13:24:21

```yaml
CRP-ID: CRP-463
Title: Rules carry number and check status; ShowRules one row per rule; RuleChecks.md retired
Scope: LCM_AI
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-27 13:24:21
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-27, in this order: (1) number the 38 named rule entries (RULE-INV/CMD/JSON/PSL), keep the name after the number, remove the duplicate entries; (2) each rule carries a short check tag, the engine lcm_rule_checks.py reads the tags instead of its own lists; a tag-only edit must not force a full rerun; the entry-by-entry review of the entries labelled in bulk (CRP-462) happens while tagging; (3) ShowRules shows one row per rule (ID, core invariant starting with the name, filterable check column), then docs/RuleChecks.md is deleted. Revert if the performance impact (rule size loaded per session) is large.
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
