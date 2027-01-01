# Specification: CRP-531

Module: docs/Proposals/531_CRP-One-name-per-action-prohibit-action-aliases/Specification CRP-531.md  
Purpose: One name per action: prohibit action aliases  
Path: LCM_Inventory/docs/Proposals/531_CRP-One-name-per-action-prohibit-action-aliases/Specification CRP-531.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 09:59:57

```yaml
CRP-ID: CRP-531
Title: One name per action: prohibit action aliases
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 09:59:57
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2027-01-01: action aliases are too confusing; prohibit them. New item because: Operator 2027-01-01: new rule across rules, code and pages; CRP-530 only renames one button.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Every action has exactly one name, on the pages, as a typed command, in the code and in the rules; a rule forbids
aliases. The names are decided in the review table of this item.

### Invariants and Exit Criteria
No lifecycle transition changes; a removed name is refused with the name to use.

### Explicit Non-Goals
Decided in the review table.

## Operator statements (2027-01-01)

- Publish and push are distinct, not aliases. Publish is the action everywhere; ShowCM offers no push action. Push
  happens only at GoodNight, with its own rules and hooks, and GoodNight does not use publish.
- Found: today `Invoke-LCM_GoodNight.ps1 -Push` runs `Invoke-LCM_Push.ps1`, the publish pipeline; this contradicts the
  statement and is to be changed here. The names `PUSH`, `Invoke-LCM_Push.ps1` and the macro aliases are affected.

## Decided names (review table closed 2027-01-01)

| Action | The one name | Removed |
|:--|:--|:--|
| Release a held item | resume | continue, reopen (for held) |
| Send a verified or reviewed item back to work | reopen | - |
| Accept a review and commit | complete | completed, accept, commit |
| Publish | publish | push as an action name (push: GoodNight only) |
| Abandon an item | withdraw | cancel |
| Skip the review | immediately | FORCE, -Force |
| Advance one step | proceed | advance |
| Tool commands | unchanged (only lifecycle actions) | - |
| Form | no at-sign, upper or lower case ignored | @ form |
