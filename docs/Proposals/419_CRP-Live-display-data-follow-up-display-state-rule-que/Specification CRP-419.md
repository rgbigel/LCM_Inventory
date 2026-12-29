# Specification: CRP-419

Module: docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Specification CRP-419.md  
Purpose: Live display data follow-up: display state rule, query action, guided live review page  
Path: LCM_Inventory/docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Specification CRP-419.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-19 18:59:17

```yaml
CRP-ID: CRP-419
Title: Live display data follow-up: display state rule, query action, guided live review page
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 18:59:12
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-382 (completed with segments S1-S4, operator 2026-12-19 00:00:00): S5 display state invariant T4 as rule text (ADMINMODE, RULE-AUTH-002 sync) together with the RULE-DSP-002 title correction (Antigravity-IDE wording); S6 read-only query action of the data service (JSON lines, for agents) and the guided live review page (CRP-386 option B) on the data service.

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

### Live Test

| # | Action | Expected | Gate 0 |
|---:|:---|:---|:---|
| 1 | Run `ShowLiveReview`, type `CRP-419` into the item field, press "Start run" | page on `127.0.0.1:9876/live_review` lists the steps of this table; header badge shows time and source (`proposals.db`) | live review page |
| 2 | Answer this step "Passed" with a note that contains quotes, `&` or umlauts | the page shows "writing", then the step as passed with the note unchanged | read-after-write, note safe |
| 3 | Open ShowCM, Dates, ShowTools, ShowRules, ShowLCMReadiness, ShowSupervision, ShowHaInventoryApp | every header badge shows "Current - <time> · data: <source>" (live: database; rendered: `render <renderer>`) | RULE-DSP-017 item 2 |
| 4 | In ShowRules open DisplayStandardsPolicy.md | RULE-DSP-002 reads "Light Mode Default & Dynamic Theme Persistence", RULE-DSP-017 is present, no "Antigravity-IDE" wording | rule T4, title |
| 5 | In ShowCM change an item's priority | the new value appears without a re-render; the badge time moves | read-after-write, live data |
| 6 | Press "Write to Walkthrough" on the live review page | the Walkthrough of CRP-419 gets the section "Operator Live Test" with the answers | guided live review |

A step that really fails: answer "Failed" with a note, then choose Continue / Fix now / Defer.

## 3. Open Items Carried From CRP-382 (operator 2026-12-19: complete CRP-382 with S1-S4, follow-up CRP)

Original text quoted unchanged (RULE-LCM-031).

- From the CRP-382 Implementation Plan, S5: "Display state invariant as rule text (ADMINMODE, RULE-AUTH-002 sync:
  AGENTS.md, cross-reference, Claude adapter)." DONE 2026-12-19 00:00:00 (segment A: RULE-DSP-017, sync of the root AGENTS.md
  quick reference, cross-reference, Claude adapter, drift hashes).
- From the CRP-382 Implementation Plan, S6: "Read-only `query` action of the data service (JSON lines, for agents)."
  and "Guided live review page (from CRP-386) once S1/S2 exist." DONE 2026-12-19 00:00:00 (segments C and D).
- Open item (CRP-382 Specification, SQLite search/locking review 2026-11-20 00:00:00): "A read-only `query` action of the data
  service that returns JSON lines, for agents and research (token search with field context)." DONE 2026-12-19 00:00:00
  (segment C: `lcm_data_service.py query`).
- Open item (CRP-382 Specification, absorbed from CRP-386): "a display page for the guided live review (CRP-386 option
  B: the live test steps of an item shown and answered on a page served on port 9876, besides the chat-guided run of
  `tools/lcm_live_review.py`). It follows once this CRP's data service exists (T2: the page reads the
  `live_review_runs` / `live_review_steps` tables through a daemon data route). CRP-386 is pushed with option A only."
  DONE 2026-12-19 00:00:00 (segment D: ShowLiveReview, `/live_review`).
- Open item (CRP-382 live test, operator 2026-12-19 00:00:00): "Rule title RULE-DSP-002 "Antigravity-IDE Light Mode Default &
  Dynamic Theme Persistence" is misleading (not related to the IDE; operator 2026-12-19 00:00:00); the same wording in
  `DisplayStandardsPolicy.md` lines 34, 35 and 48 ("Antigravity-IDE-like Light Mode"). Correct with S5 (rule text,
  ADMINMODE, RULE-AUTH-002 sync), e.g. "Light Mode Default & Theme Persistence" and "canonical light palette"."
  DONE 2026-12-19 00:00:00 (segment A: title "Light Mode Default & Dynamic Theme Persistence", "canonical LCM Light Mode").
