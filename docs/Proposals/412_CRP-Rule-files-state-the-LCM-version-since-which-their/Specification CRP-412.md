# Specification: CRP-412

Module: docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Specification CRP-412.md  
Purpose: Rule files state the LCM version since which their rule text is unchanged  
Path: LCM_Inventory/docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Specification CRP-412.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Progress  
Date: 2026-12-19 14:08:10

```yaml
CRP-ID: CRP-412
Title: Rule files state the LCM version since which their rule text is unchanged
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 14:08:10
Status: In Progress
Plan-State: in_progress
Progress-State: in_progress
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Every rule file (LCM_AI/.agents/rules/*.md and the Claude adapter projections) carries a header line that states since which LCM version its rule text is unchanged (Content-Since), next to Version (current LCM version). First fill by script from file history (text without header compared); history not traceable before the CRP-246 move is stated as such, never guessed. Afterwards maintained automatically by the rule drift check on every LCM_AI commit touching rules (text changed -> current version; header-only change -> unchanged). Rule change: RULE-DOC-003 header field (ADMINMODE, AGENTS.md, cross-reference, host adapters). Optional: ShowRules column. Order: after CRP-410 and CRP-363 (operator 2026-12-19).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
- Every canonical rule file (`LCM_AI/.agents/rules/*.md`) and every Claude adapter projection
  (`LCM_AI/.claude/rules/**/*.md`) carries one header line `Content-Since: <M.m.p>` next to `Version:`; it names the LCM
  version since which the rule text (file without its header) is unchanged.
- A file whose history cannot be traced before the CRP-246 move says so (`Content-Since: <= <version> (history before
  the move not traced)`); no version is guessed.
- The line stays correct without hand work: the rule drift check run on every LCM_AI commit touching rule files sets it
  to the current version when the rule text changed and leaves it when only the header changed.
- RULE-DOC-003 names the field; AGENTS.md quick reference, `LCM_AI/docs/LCM-Rules-Cross-Reference.md` and the host
  adapters are updated in the same change set (RULE-AUTH-002).

### Invariants and Exit Criteria
- First fill by script from the file history (text compared without header); the script output lists per file the
  version found and the commit it came from (evidence in the Walkthrough).
- Test: a rule text change moves `Content-Since` to the current version; a header-only change (Date, Version at a
  release) leaves it; both cases covered by a unit test of the drift check.
- `Version:` keeps its meaning (current LCM version per RULE-REV-007); no rule text other than the RULE-DOC-003 field
  definition changes.
- Rule file edits under ADMINMODE (RULE-REV-011).

### Explicit Non-Goals
- No change of the version model (RULE-REV-007 / RULE-DOC-005).
- Files other than rule files (docs, tools) get no `Content-Since` line.
- The ShowRules column is optional; it is added only if it costs no change beyond reading the new header line.

## 3. Order
- Operator 2026-12-19: after CRP-410 and CRP-363.