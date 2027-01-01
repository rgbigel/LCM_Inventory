# Specification: CRP-527

Module: docs/Proposals/527_CRP-Move-settled-advice-into-the-rules-and-shorten-wor/Specification CRP-527.md  
Purpose: Move settled advice into the rules and shorten worklist and memory at publish  
Path: LCM_Inventory/docs/Proposals/527_CRP-Move-settled-advice-into-the-rules-and-shorten-wor/Specification CRP-527.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 08:39:36

```yaml
CRP-ID: CRP-527
Title: Move settled advice into the rules and shorten worklist and memory at publish
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 08:39:36
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator instruction 2027-01-01: find worklist and memory entries that belong in the rules, and shorten worklist and memory at publish.
(1) Memory: pointer-only files carry no content; delete them and their index lines; move the one rule-bearing note (open matters are named in the chat reply) first.
(2) LEARNED_ADVICE: remove entries already guaranteed by a rule (RULE-LCM-031 Stage 2): marked RECOGNIZED BUG-497 (REV-001, LCM-009, LCM-010, LCM-035); duplicates of INV-001, INV-002, LCM-017, EFF-008, EFF-009, ELEV-007, CTX-006, REV-012, macro-definitions GoodNight.
(3) Rule updates to decide: tool_catalog.json transition fallback (ELEV-006, EFF-008, macro-definitions) against the advice that JSON mirrors are never used again; open matters in chat; self-contained Next step line; live tests offered as choices; language direction Python default.
(4) Worklist: ACTIVE_SESSION attention items, ACTIVE_CONTEXT remarks and WORKPLAN section 3: drop the settled ones, move open ones into live items. New item because: Operator instruction 2027-01-01; no running item has this goal.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Habits that bind every host are rules (RULE-INV-023, RULE-INV-024, RULE-LCM-036, RULE-EFF-011); no rule names the
retired JSON tool catalog; learned advice, the continuity files and Claude's memory hold no entry a rule already
guarantees; open worklist entries live in CRP-524.

### Invariants and Exit Criteria
1. The four rules exist and the rule checks (drift, rule health) pass.
2. No rule file names `tool_catalog.json`.
3. Every removed advice entry is covered by a rule; nothing open is lost.
4. Memory files are deleted before the next publish; the open-matters note after the rule is accepted.

### Explicit Non-Goals
Other hosts' session blocks; tools that still read a JSON catalog.

## Carried Open Points

- BUG-526: the version-line step has not run inside a real GoodNight; `lcm_version_lines.py` is not yet in tools.db.
