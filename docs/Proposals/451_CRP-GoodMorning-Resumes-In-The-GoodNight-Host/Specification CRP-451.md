# Specification: CRP-451

Module: docs/Proposals/451_CRP-GoodMorning-Resumes-In-The-GoodNight-Host/Specification CRP-451.md  
Purpose: GoodMorning Resumes In The GoodNight Host  
Path: LCM_Inventory/docs/Proposals/451_CRP-GoodMorning-Resumes-In-The-GoodNight-Host/Specification CRP-451.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-26 12:19:25

```yaml
CRP-ID: CRP-451
Title: GoodMorning Resumes In The GoodNight Host
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-26 12:19:25
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-26 (register record-and-warn, change immediately): GoodMorning resumes in the AI host that did the last GoodNight. Section 1 of ACTIVE_SESSION.md records Resume Host (written by the workspace GoodNight and by a host close). GoodMorning started in another host stops before it changes anything and names the recorded host. An explicit host switch (tool lcm_resume_host.py, Claude skill switch-host) is the safe path to move to another host without defeating the record.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
GoodMorning continues in the AI host that did the last GoodNight. Section 1 of `ACTIVE_SESSION.md` records
`Resume Host`; GoodMorning in another host stops before changing anything; an explicit switch moves the record.

### Invariants and Exit Criteria
1. `tests/test_lcm_resume_host.py` passes (record, refusal, switch, insertion, unknown host, detection).
2. GoodMorning with another host exits 4 and leaves `ACTIVE_SESSION.md` unchanged; `-Force` does not override.
3. After `switch-host` (or `lcm_resume_host.py set <host>`) the target host's GoodMorning runs.
4. RULE-LCM-030 (7), macros, host bindings, skills and `docs/Implementation.md` state the behaviour; drift check OK.

### Explicit Non-Goals
Recording or enforcing the AI model; opening or resuming a host application; authenticating the host (the record is
a working agreement, a run without a host name from the operator shell is not checked).