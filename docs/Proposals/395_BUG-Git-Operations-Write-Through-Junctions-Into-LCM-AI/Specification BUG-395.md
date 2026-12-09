# Specification: BUG-395

Module: docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Specification BUG-395.md  
Purpose: Git Operations Write Through Junctions Into LCM_AI  
Path: LCM_Inventory/docs/Proposals/395_BUG-Git-Operations-Write-Through-Junctions-Into-LCM-AI/Specification BUG-395.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Suggested  
Date: 2026-12-09 16:38:24

```yaml
CRP-ID: BUG-395
Title: Git Operations Write Through Junctions Into LCM_AI
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 16:38:24
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Incident 2026-12-08 16:15:07: Antigravity loop (NewStructure->main fast-forward in 10 repos, task 292, conversation 52ad2b52) deleted 17 of 21 canonical rule files in LCM_AI/.agents/rules through the RollingCalendar .agents junction (old main 4d04cef still tracked them; NewStructure 5b1bec1 had untracked them). Restored 2026-12-09 from LCM_AI HEAD 0003e26, Check 0 OK. Fix, operator order B -> A -> C: B per-repo guard so git never writes or deletes under junctioned paths, root stops tracking docs/ (junction to LCM_AI/docs); A only main, leftover branches converted to tags and deleted locally and remotely; C hooks as alarm. Handled right after the BackgroundModifier CRP.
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
