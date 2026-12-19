# Specification: CRP-419

Module: docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Specification CRP-419.md  
Purpose: Live display data follow-up: display state rule, query action, guided live review page  
Path: LCM_Inventory/docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Specification CRP-419.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Suggested  
Date: 2026-12-19 18:59:17

```yaml
CRP-ID: CRP-419
Title: Live display data follow-up: display state rule, query action, guided live review page
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 18:59:12
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-382 (completed with segments S1-S4, operator 2026-12-19): S5 display state invariant T4 as rule text (ADMINMODE, RULE-AUTH-002 sync) together with the RULE-DSP-002 title correction (Antigravity-IDE wording); S6 read-only query action of the data service (JSON lines, for agents) and the guided live review page (CRP-386 option B) on the data service.

## 2. Gate 0 Contract

### Target State

T4 (from CRP-382): the display state invariant is rule text (DisplayStandardsPolicy): a display never shows a lifecycle
state that differs from the ledger; every display shows the time and source of its data; after an action it refreshes
only after the ledger write has completed (read-after-write), otherwise it marks its data as stale. The RULE-DSP-002
title and the same wording in the rule body no longer name the Antigravity IDE. The data service has a read-only
`query` action for agents, and the guided live review runs on a display page that reads its tables through the
daemon data route.

### Invariants and Exit Criteria

- Rule edits under ADMINMODE (RULE-REV-011), in the same change set: AGENTS.md quick reference, cross-reference,
  Claude adapter (RULE-AUTH-002).
- The query action serves registered views only (no SQL from the network), like the CRP-382 data service.
- Exit: rule text and adapters in sync (drift check); query action and live review page tested mechanically and
  live-tested by the operator.

### Explicit Non-Goals

- Live data for displays whose data is in files (rules, inventory, readiness, failure analysis, supervision,
  HaSSD06 inventory): no new tables here.

## 3. Open Items Carried From CRP-382 (operator 2026-12-19: complete CRP-382 with S1-S4, follow-up CRP)

Original text quoted unchanged (RULE-LCM-031).

- From the CRP-382 Implementation Plan, S5: "Display state invariant as rule text (ADMINMODE, RULE-AUTH-002 sync:
  AGENTS.md, cross-reference, Claude adapter)."
- From the CRP-382 Implementation Plan, S6: "Read-only `query` action of the data service (JSON lines, for agents)."
  and "Guided live review page (from CRP-386) once S1/S2 exist."
- Open item (CRP-382 Specification, SQLite search/locking review 2026-11-20): "A read-only `query` action of the data
  service that returns JSON lines, for agents and research (token search with field context)."
- Open item (CRP-382 Specification, absorbed from CRP-386): "a display page for the guided live review (CRP-386 option
  B: the live test steps of an item shown and answered on a page served on port 9876, besides the chat-guided run of
  `tools/lcm_live_review.py`). It follows once this CRP's data service exists (T2: the page reads the
  `live_review_runs` / `live_review_steps` tables through a daemon data route). CRP-386 is pushed with option A only."
- Open item (CRP-382 live test, operator 2026-12-19): "Rule title RULE-DSP-002 "Antigravity-IDE Light Mode Default &
  Dynamic Theme Persistence" is misleading (not related to the IDE; operator 2026-12-19); the same wording in
  `DisplayStandardsPolicy.md` lines 34, 35 and 48 ("Antigravity-IDE-like Light Mode"). Correct with S5 (rule text,
  ADMINMODE, RULE-AUTH-002 sync), e.g. "Light Mode Default & Theme Persistence" and "canonical light palette"."
