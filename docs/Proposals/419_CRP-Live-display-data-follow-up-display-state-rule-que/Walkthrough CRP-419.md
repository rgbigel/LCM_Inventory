# Walkthrough: CRP-419 - Live display data follow-up: display state rule, query action, guided live review page

Module: docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Walkthrough CRP-419.md  
Purpose: Path taken and test evidence of CRP-419.  
Path: LCM_Inventory/docs/Proposals/419_CRP-Live-display-data-follow-up-display-state-rule-que/Walkthrough CRP-419.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: Verified (operator live test pending)  
Date: 2026-12-19 19:52:08

---

## 1. Path Taken

- Operator GO 2026-12-19 00:00:00; set to in_progress (DOIT). ADMINMODE on (Get-AdminModeState: enabled, actor rgbig, source
  local Administrators SID); the shell token is not elevated (Administrators deny-only), which RULE-REV-011 allows.
- Rule (A): RULE-DSP-017 added as the T4 invariant (four items: ledger authority, time and source, read-after-write,
  live database data); RULE-DSP-002 title and the light-mode wording of RULE-DSP-001 / 002 without "Antigravity-IDE".
  Found while checking the Rules Explorer: its description column comes from the root `AGENTS.md` quick reference
  table (not from the cross-reference); that row was updated too (RULE-AUTH-002 names the quick reference).
  `GEMINI.md` files hold no display rule text.
- Time and source (B): rendered displays had no source in their status; the daemon names it now
  (`render <renderer file>`). The revision adapter needed a page-side apply function; for rendered pages that have
  none it now counts the page as current when the presentation revision matches (a re-render always reloads the
  page), so readiness, supervision and ha_inventory carry the badge without own code. Failure-analysis reports are
  retained evidence (creation time; the rule says so).
- Query (C): CLI only (`lcm_data_service.py query`), JSON lines; the network service gained no query route (agents
  run the CLI; no SQL or free view names from the network).
- Live review page (D): the data service stays read-only; answers go through `lcm_live_review.py` (launcher
  `lcmlivereview.cmd`) via `/api/action` synchronously, then the page reloads (read-after-write). Deviation from the
  plan: instead of a character filter the note is Base64 (`--note-b64`), no text loss and nothing of it reaches the
  command line as such. The Specification's Live Test table is the script of the operator live test on the new page.
- Macro (RULE-LCM-021): `Sync-LcmCatalogMacros.ps1` added ShowLiveReview to `macro-definitions.md`; header 10.8.6;
  Claude adapter names it (10.8.9); the first drift check found the adapter citing v10.8.5 (corrected).
- Daemon 10.2.17 built and restarted through its logon task; the old binary deleted after the restart.

## 2. Changes

| Repository | File | Change |
|:---|:---|:---|
| LCM_AI | `.agents/rules/DisplayStandardsPolicy.md` (10.8.1) | RULE-DSP-017, RULE-DSP-002 title, light-mode wording |
| LCM_AI | `.agents/rules/macro-definitions.md` (10.8.6) | ShowLiveReview (catalog sync) |
| LCM_AI | `.claude/rules/lang/DisplayStandardsPolicy.md` (10.8.5), `.claude/rules/process/macro-definitions.md` (10.8.9), `.claude/translation/CANONICAL_HASHES.md` | adapter sync, hashes |
| LCM_AI | `docs/LCM-Rules-Cross-Reference.md` (10.8.12) | row 21 ids and summary |
| root | `AGENTS.md` | quick reference row DisplayStandardsPolicy |
| LCM_Inventory | `src/do/daemon.go`, `src/do/registry.go` (10.2.17), `DoT/do.exe` | source of rendered displays |
| LCM_Inventory | `assets/lcm-display-freshness.js` (10.8.2) | badge for readiness, supervision, ha_inventory, live_review; pages without apply function |
| LCM_Inventory | `tools/Show-LCM_Readiness.ps1` (10.8.4) | display id and adapter |
| LCM_Inventory | `tools/lcm_data_service.py` (10.8.2) | `query`, view `live_review` |
| LCM_Inventory | `tools/lcm_live_review.py` (10.8.6) | `--note-b64` |
| LCM_Inventory | `tools/Show-LiveReview.py` (new), `DoT/lcmlivereview.cmd` / `Cmd/ShowLiveReview.cmd` (generated) | live review page |
| LCM_Inventory | `tools/lcm_display_registry.py` (10.8.3), `config/tool_catalog_overrides.json`, `data/tools/standard_displays.json` | registry row, catalog entry |
| LCM_Inventory | `tests/test_lcm_live_review.py` (new) | write path, view, query helpers |
| LCM_Inventory | `docs/Implementation.md` (10.8.16), `docs/DataDesign-Tools.md` (10.8.12) | documentation |
| LCM_Supervision | `assets/SUPERVISION_HUB.html`, `docs/Implementation.md` (10.8.6) | display id and adapter |
| HaSSD06_Inventory | `tools/Show-HaInventoryApp.ps1` (12.0.4), `docs/Implementation.md` (12.0.5) | display id and adapter (registered instance) |

## 3. Test Evidence

| Check | Result |
|:---|:---|
| `lcm_rule_drift.py --update-hashes` | no drift (after correcting the adapter's cited macro version) |
| `Test-LCMRuleHealth.ps1` | 11/11 repositories in compliance |
| `test_lcm_live_review.py` | 4/4 (start, record and dispose with a Base64 note containing `"`, `&`, `|`, `^`, `%`, umlaut, read back through view `live_review`; invalid Base64 refused; view without tables; query helpers) |
| `test_lcm_data_service.py`, `test_lcm_display_registry.py`, `test_lcm_atoms.py`, `test_tool_intent_record_call.py` | 12/12, 9/9, 13/13, 6/6 |
| `go vet`, `gofmt -l`, `go test` | clean, ok |
| Pester display suites (freshness, version, tool explorer, intent metrics, Control Hub) | 42/42 |
| Parser / `py_compile` / flake8 gate set / `node --check` / inline scripts of the new page | 0 errors |
| `lcm_display_registry.py` | 14 displays, 0 findings |
| `Test-GeneralReadiness.ps1` LCM_Inventory, LCM_AI, LCM_Supervision, HaSSD06_Inventory | all gates passed |
| Query CLI | `query proposals state:in_progress` 3 of 393 rows; `query intents showtools !dev` 2 rows; `query live_review` 4 runs |
| Live test table of the Specification | `parse_script` reads 6 steps |

- Daemon 10.2.17: status of readiness, supervision, ha_inventory, rules names `render <renderer>`; live_review
  `proposals.db`.
- Headless Edge: readiness, supervision, ha_inventory, rules badges "Current - <time> · data: render <renderer>", no
  script errors; the Rules page carries RULE-DSP-017 and no "Antigravity-IDE" wording after the quick reference row
  was updated; the live review page shows the 4 existing runs (latest per item). With `/api/action` stubbed in the
  page (no ledger write): answer and dispose built `lcmlivereview.cmd record|dispose CRP-419 1 ... --note-b64 <b64>`,
  synchronous, the note decodes to the typed text unchanged, the page refreshed after each answer, an item id
  `CRP-1; del x` was refused.
- Not exercised by Claude: a real answer through the daemon (recording answers is the operator's live test; the AI
  never records `passed` on its own).

## 4. Acceptance

- Operator 2026-12-19: "accept 419, then publish". The completion gate refused (Live Test table present, no live
  review run recorded); operator choice "Complete without the run": completed with `-Force`, which waived only the
  live review check (open items, documentation and lifecycle checks passed). No live review record exists for CRP-419.
