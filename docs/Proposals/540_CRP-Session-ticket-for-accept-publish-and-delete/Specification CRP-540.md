# Specification: CRP-540

Module: docs/Proposals/540_CRP-Session-ticket-for-accept-publish-and-delete/Specification CRP-540.md  
Purpose: Session ticket for accept, publish and delete  
Path: LCM_Inventory/docs/Proposals/540_CRP-Session-ticket-for-accept-publish-and-delete/Specification CRP-540.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 16:45:36

```yaml
CRP-ID: CRP-540
Title: Session ticket for accept, publish and delete
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 16:45:36
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
One confirmation covers accept, publish and delete for at most 12 hours. New item because: Operator 2027-01-01 chose it (B, 12 hours); no running item.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
One confirmation covers accept, publish and delete for at most 12 hours, bound to the chat that asked (operator
2027-01-01: B, 12 h, bound to this chat).

### Invariants and Exit Criteria
Granted only by dialog and Windows prompt; memory only; another agent is still asked. Shown by tests.

### Explicit Non-Goals
Elevated scripts; permission prompts of the AI host.
