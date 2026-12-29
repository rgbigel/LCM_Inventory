# Implementation Plan: CRP-419 - Live display data follow-up: display state rule, query action, guided live review page

Module: docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Implementation Plan CRP-419.md  
Purpose: Segments and concrete changes per file of CRP-419 (operator GO 2026-12-19 00:00:00).  
Path: LCM_Inventory/docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Implementation Plan CRP-419.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-19 19:44:05

---

## A. Rule (T4 and RULE-DSP-002 wording; ADMINMODE on, actor rgbig)

- `LCM_AI/.agents/rules/DisplayStandardsPolicy.md`: new RULE-DSP-017 "Display State Invariant" (ledger is the
  authority, time and source of the data on every display, read-after-write or stale mark, live data through the
  daemon for database data); RULE-DSP-002 title and the light-mode wording of RULE-DSP-001 / 002 without
  "Antigravity-IDE".
- RULE-AUTH-002 sync: `LCM_AI/docs/LCM-Rules-Cross-Reference.md` (row 21: rule ids and summary),
  `LCM_AI/.claude/rules/lang/DisplayStandardsPolicy.md` (adapter projection), drift hashes
  (`lcm_rule_drift.py --update-hashes`), `Test-LCMRuleHealth.ps1`. `AGENTS.md` and `GEMINI.md` list only the file (no
  change).

## B. Time and source on every display (T4 item 2)

- Daemon: the status of a rendered (not live) display names its source (`render <renderer file>`), so the badge
  shows time and source on every display with the revision adapter.
- Displays without the adapter: readiness, supervision, ha_inventory get the display id meta and the adapter script
  (badge; a refresh re-renders them and the adapter reloads the page); failure-analysis report pages are retained
  evidence and keep their own creation time.

## C. Query action (S6)

- `lcm_data_service.py query <view> [terms...] [--fields a,b]`: JSON lines, one per row of a registered payload view
  (rows of list views, entries of the intents and ledger documents), search tokens like the displays (`term`,
  `!term`, `field:value`), each line with the fields that matched; read-only, CLI (launcher `lcmdataservice.cmd`).

## D. Guided live review page (S6, CRP-386 option B)

- Data service view `live_review`: latest non-superseded run per item with its steps (proposals.db).
- New display `live_review` (registry seed row: macro ShowLiveReview, renderer `tools/Show-LiveReview.py`, artifact
  `data/artifacts/SHOW_LIVE_REVIEW.html`, route `/live_review`, parent hub, data view `live_review`).
- Page: runs and steps; per step Passed / Failed / Skipped with note, Continue / Fix now / Defer for a failed step,
  Start (item id) and Write to Walkthrough; every answer runs `lcm_live_review.py` (launcher `lcmlivereview.cmd`)
  synchronously through the daemon, then refreshes (read-after-write, RULE-DSP-017); the note travels Base64-encoded
  (`--note-b64`, deviation from the first plan: no character filter, no text loss).
- `macro-definitions.md` (RULE-LCM-021): ShowLiveReview among the managed Show macros; adapter in sync.

## Segment Status (2026-12-19 00:00:00)

- A done: RULE-DSP-017 and RULE-DSP-002 wording (canonical rule 10.8.1, Claude adapter 10.8.5, cross-reference
  10.8.12, root `AGENTS.md` quick reference row: it is the quick reference the Rules Explorer reads), drift hashes,
  rule health 11/11 in compliance.
- B done: daemon 10.2.17 `renderSource`; readiness, supervision, ha_inventory with badge; adapter without
  `LcmDisplayApply` for rendered pages.
- C done: `query` action (CLI, JSON lines).
- D done: view `live_review`, `Show-LiveReview.py`, registry row 13, `--note-b64` of `lcm_live_review.py`, catalog
  entry and macro ShowLiveReview (`macro-definitions.md` 10.8.6, adapter 10.8.9).
- Next: operator live test with the page (Specification, Live Test).

## Order

- A, B, C, D; each with mechanical tests and Walkthrough evidence; operator live test with the new page (the
  Specification gets a Live Test table).
