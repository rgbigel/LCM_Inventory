# Specification: BUG-403

Module: docs/Proposals/403_BUG-Main-documentation-not-updated-at-completion/Specification BUG-403.md  
Purpose: Main documentation not updated at completion  
Path: LCM_Inventory/docs/Proposals/403_BUG-Main-documentation-not-updated-at-completion/Specification BUG-403.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-12 19:37:13

```yaml
CRP-ID: BUG-403
Title: Main documentation not updated at completion
Scope: LCM_Inventory
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-12 19:22:12
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-12: at the end of every CRP or BUG - in fact at every commit - the main documentation (each repository's Architecture.md, Requirements.md, Implementation.md, App docs, README) MUST be updated to the code; the proposal bundle is not that documentation (it is history and is purged at push). This is not enforced: Complete-Review.ps1, Submit-ReviewResult.ps1 and Invoke-LCM_Push.ps1 contain no documentation step; RULE-DOC-011 / RULE-LCM-019 / RULE-LCM-025 state the duty without a gate. Evidence 2026-12-12: Implementation.md 3.4 still described the BUG-348 currency logic replaced by CRP-397; BUG-401 (pushed) is in no main document. The operator expects a large divergence between documentation and code from earlier CRPs/BUGs.
Target: (1) every completion commits code only together with the matching main-documentation change (or a recorded "no documentation impact" statement); (2) the existing divergence is measured and closed.
- Review: this Specification only (Plan and Walkthrough not written yet).

### Measurement 2026-12-12 00:00:00 (read-only; `git log --since=2026-10-01`, governed repositories)

| Repository | Item commits with code | of these without any main-doc change | Items with a gap | Tracked code files not named in any main doc |
|:---|---:|---:|---:|---:|
| LCM_AI | 2 | 1 | 2 | 1 of 1 |
| LCM_Inventory | 48 | 22 | 27 | 64 of 603 |
| LCM_Shared | 1 | 0 | 0 | 2 of 3 |
| LCM_Supervision | 2 | 1 | 1 | 1 of 5 |
| LCM_Tools | 4 | 3 | 3 | 136 of 172 |
| **Total** | | | **33 of 85 items** | |

- Lower bound: a commit that touched any main document (even only a README date) counts as documented; whether the text matches the code is not measured.
- File-name presence is coarse: generated `DoT/*.cmd` trampolines are described by the tool catalog, and `LCM_Tools` is the governed bucket of mostly inherited scripts.
- Method: scratch script `doc_divergence.py` (main documents = Architecture, Requirements, Implementation, README, Installation, DataDesign*; code = ps1/psm1/psd1/py/go/cmd/bat/js/css/html/ahk under tools, modules, assets, src, DoT, hooks).

### Scope of "documentation" (operator 2026-12-12 00:00:00)

- Main documentation describes the actual functionality: what the code does (Architecture, Requirements, Implementation, README, Installation, DataDesign).
- Runtime is never a documentation change: `DoT/` launchers and other runtime-only artifacts are not documentation subjects.
- Administration data (inventory, ledger, logs, receipts, catalog exports) changes at runtime and is not documentation of functionality.
- Updating the documentation means: it describes what the code does, at the level of the documents' sections; not an exhaustive per-line description that would take an extreme effort.
- The documentation check function MUST locate every discrepancy between documentation and code (functionality changed or added without a matching description), also the ones not fixed in this item.
- Re-measured without `DoT/`: LCM_Inventory 44 of 225 code files not named in any main document (before 64 of 603); items with a gap unchanged (33 of 85).

## 2. Gate 0 Contract

### Target State

1. Every completion commits functional code only together with the matching main-documentation change of that
   repository, or with a bundle statement `Documentation impact: none (<reason>)` (operator 2026-12-12 00:00:00 Q1 A):
   `Complete-Review.ps1` refuses otherwise (`-Force` continues with a warning); RULE-DOC-011 (5) states the duty.
2. The documentation check `tools/lcm_doc_check.py audit` locates every discrepancy between main documentation and
   functional code (UNDOCUMENTED, STALE), also those not fixed yet.
3. The existing divergence is closed by bringing each governed repository's main documentation in line with the
   current code (operator Q2 A); old bundles serve only as rationale source. Order: LCM_Inventory, LCM_AI, LCM_Shared,
   LCM_Supervision, LCM_Tools.

### Invariants and Exit Criteria

- Runtime (`DoT/`), administration data, tests and bundles are no documentation subjects; section-level detail.
- A change of header stamps only (Date, Updated, Version, Status) does not count as documentation.
- Exit: `lcm_doc_check.py audit` reports 0 UNDOCUMENTED for all governed repositories and every remaining STALE entry
  is reviewed (described or confirmed as non-functional change); unit tests green; the gate refuses and passes as
  specified on the live working trees.

### Explicit Non-Goals

- No rewrite of the documents' structure; no per-line descriptions.
- Repositories outside the five governed LCM repositories (they follow when their own items change code).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.
