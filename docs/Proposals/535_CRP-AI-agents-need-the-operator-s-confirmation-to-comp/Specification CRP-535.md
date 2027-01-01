# Specification: CRP-535

Module: docs/Proposals/535_CRP-AI-agents-need-the-operator-s-confirmation-to-comp/Specification CRP-535.md  
Purpose: AI agents need the operator's confirmation to complete or publish  
Path: LCM_Inventory/docs/Proposals/535_CRP-AI-agents-need-the-operator-s-confirmation-to-comp/Specification CRP-535.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: In Review  
Date: 2027-01-01 13:08:22

```yaml
CRP-ID: CRP-535
Title: AI agents need the operator's confirmation to complete or publish
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 13:08:22
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent
Continues CRP-532: complete and publish asked by an AI agent are confirmed by dialog and Windows prompt. New item because: Operator 2027-01-01: do the two follow-ups of CRP-532.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Complete-Review and Invoke-LCM_Push ask the daemon; a caller with an AI agent on its process chain runs only after the operator confirmed (RULE-REV-016).

### Invariants and Exit Criteria
Shown by tests; the remaining live checks are named in the Walkthrough.

### Explicit Non-Goals
Other hosts' permission settings; programs that write the ledger or run git themselves.
