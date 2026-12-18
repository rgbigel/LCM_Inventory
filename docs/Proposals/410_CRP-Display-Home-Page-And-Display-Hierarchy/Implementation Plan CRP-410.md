# Implementation Plan: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Purpose: Concrete changes per file for T1..T5 of CRP-410.  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-18 20:49:35

---

| Target | File | Change |
|:---|:---|:---|
| T1 | `tools/lcm_display_registry.py` (new) | Table `standard_displays`, 13 seed rows (Specification section 3 + Q4), `load` (subsystem from the renderer's tools row, Back URL), `check`, `export` to `data/tools/standard_displays.json`. |
| T1 | `tools/sync_tool_catalog_db.py` | Schema setup creates the table; `rebuild_atoms` (every store write) refreshes seed and export; `verify` runs the registry check. |
| T2 | `tools/Show-Home.py` (new) | ShowHome renderer (subsystem groups, App column and filter, predecessor, call-up, report list of failure analysis, hierarchy tree). |
| T3 | `assets/lcm-display-nav.js` (new) | Back to the registered parent; existing page-level Back controls redirected, missing ones added. |
| T3/T4 | `src/do/registry.go` (new), `src/do/daemon.go` (10.2.14), `src/do/registry_test.go` (new), `src/do/auth_test.go` | Routes, display endpoint, artifacts and render list from the export; `/` = home for browsers; Back meta + script injected into display and snapshot pages. |
| T4 | `modules/LcmDisplayDependencies.psm1`, `modules/LcmDisplayHttp.psm1`, `modules/LcmStandardDisplay.psm1`, `tools/Invoke-LcmDisplayRender.ps1` | `Get-LcmDisplayRegistry` / `Test-LcmDisplayId`; definitions, routes and ids from the registry; render arguments passed as switches. |
| T5 | `Show-Home.py`, registry seed | Subsystem groups (`/home#<subsystem>` Back target of top-level displays), App column from `app_constituents`. |
| Catalog | `config/tool_catalog_overrides.json`, `Update-ToolCatalog.ps1`, `Sync-LcmCatalogMacros.ps1` | `ShowHome` (level 1, User), `lcm_display_registry.py` (Internal); macro `ShowHome`; Claude adapter row, drift hashes. |
| Docs | `docs/DataDesign-Tools.md` 2.6, `docs/Implementation.md` 3.12, `docs/Requirements.md` section 3 item 6, `docs/Architecture.md` section 1 | Registry, home page, Back. |
| Tests | `tests/test_lcm_display_registry.py` (new), `tests/test_lcm_atoms.py` | Registry seed / check / Back / export / former routes, ShowHome rows and page, Back script rules, no hard-coded daemon list. |

## Open Items (operator live test 2026-12-18; collect, process on the operator's go)

Status 2026-12-18 20:41:52: all processed on the operator's "GO" (Specification T6); evidence in the Walkthrough.
Resolution per item: O1, O4, O5, O9 common layer `assets/lcm-display-nav.js` (+ daemon meta); O2 `Show-Home.py`;
O3 `LcmToolCatalog.psm1` + `lcm-tool-explorer.js`; O6 `Open-LcmStandardDisplay`; O7 `lcm-display-nav.js`; O8
`Show-Rules.ps1`; O10 `src/do/intentcalls.go` + `route.go`; O11 `CM_CRP_DATES_READONLY.html`; O12
`HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1` (+ keyboard focus of the common layer); O13
`LCM_Supervision/assets/SUPERVISION_HUB.html`. O5 "top not frozen" was not reproducible (headless Edge
1600x900 and 900x650: title, filters and column headers stay); open for the live test.

- O1 ShowHome has no Refresh button; Refresh needed on every display (RULE-DSP-003). Drafted on disk, not built or
  checked: daemon injects lcm-display-nav.js into the home page too plus meta lcm-display-refresh-id (registry.go,
  registry_test.go); lcm-display-nav.js adds a Refresh button where a page has none (adapter refresh, else POST
  /displays/refresh/<id> + reload, else reload; F5 the same).
- O2 ShowHome: the top part of the scroll area (title, filters) must stay frozen; column headers stick below it
  (RULE-DSP-004). Drafted in Show-Home.py, not rendered or checked.
- O3 Tool Explorer: the subsystem selection at the top is still a dropdown (operator: "subsystem at the top is still
  dropdown").
- O4 Position of Theme and the other header buttons must be uniform across all displays.
- O5 Tool Intents: no Refresh and the top part is not frozen (same as O1 / O2).
- O6 Opening ShowHome opens a new window although a home window is already open; same for the other displays
  (expected: reuse / bring the existing window to the front).
- O7 Tables wider than the window: show a small arrow in the header of the last visible column when more columns lie
  to the right (operator asks whether this is possible).
- O8 Rules Explorer header repeats too many version tags.
- O9 Rules display (ShowRules): header incomplete, the standard buttons are missing.
- O10 Tool Intents: all counters still show 0.
- O11 Proposal & CRP Dates: the Inspect dialog (e.g. CRP-410 state history) is cut through by the table's sticky column
  header and filter row, which are drawn on top of the dialog (stacking order: sticky thead above the modal);
  operator screenshot 2026-12-18.
- O12 HaSSD06 Subsystem Inventory: no Up / Down / Top (navigation key or button) support, and no scroll bar visible or
  working.
- O13 "Workspace Status Observations & Telemetry Ledger" reports that errors occurred, but the Workspace Supervision Hub
  shows no errors (the two displays disagree).

## Open Items, round 2 (operator live test 2026-12-18; collect, process on the operator's go)

- O14 Tool Explorer, light mode: very strange text colors; standardize the colors and avoid faint contrast, in light
  mode especially.
- O15 Tool Explorer, Execution Output: formatting "not nice"; ANSI color sequences (e.g. `[36;1m`) appear as
  replaced characters instead of being rendered or stripped.
