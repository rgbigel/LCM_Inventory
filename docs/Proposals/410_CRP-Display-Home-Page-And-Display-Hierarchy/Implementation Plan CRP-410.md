# Implementation Plan: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Purpose: Concrete changes per file for T1..T5 of CRP-410.  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-19 15:03:46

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

## Open Items (operator live test 2026-12-18 00:00:00; collect, process on the operator's go)

Status 2026-12-18 20:41:52: all processed on the operator's "GO" (Specification T6); evidence in the Walkthrough.
Resolution per item: O1, O4, O5, O9 common layer `assets/lcm-display-nav.js` (+ daemon meta); O2 `Show-Home.py`;
O3 `LcmToolCatalog.psm1` + `lcm-tool-explorer.js`; O6 `Open-LcmStandardDisplay`; O7 `lcm-display-nav.js`; O8
`Show-Rules.ps1`; O10 `src/do/intentcalls.go` + `route.go`; O11 `CM_CRP_DATES_READONLY.html`; O12
`HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1` (+ keyboard focus of the common layer); O13
`LCM_Supervision/assets/SUPERVISION_HUB.html`. O5 "top not frozen" was not reproducible (headless Edge
1600x900 and 900x650: title, filters and column headers stay); open for the live test.

- DONE (live test passed, operator 2026-12-19 00:00:00) - O1 ShowHome has no Refresh button; Refresh needed on every display (RULE-DSP-003). Drafted on disk, not built or
  checked: daemon injects lcm-display-nav.js into the home page too plus meta lcm-display-refresh-id (registry.go,
  registry_test.go); lcm-display-nav.js adds a Refresh button where a page has none (adapter refresh, else POST
  /displays/refresh/<id> + reload, else reload; F5 the same).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O2 ShowHome: the top part of the scroll area (title, filters) must stay frozen; column headers stick below it
  (RULE-DSP-004). Drafted in Show-Home.py, not rendered or checked.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O3 Tool Explorer: the subsystem selection at the top is still a dropdown (operator: "subsystem at the top is still
  dropdown").
- DONE (live test passed, operator 2026-12-19 00:00:00) - O4 Position of Theme and the other header buttons must be uniform across all displays.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O5 Tool Intents: no Refresh and the top part is not frozen (same as O1 / O2).
- carried into CRP-414 (operator 2026-12-19 00:00:00, browser extension) - O6 Opening ShowHome opens a new window although a home window is already open; same for the other displays
  (expected: reuse / bring the existing window to the front).
- DROPPED (operator 2026-12-19 00:00:00) - O7 Tables wider than the window: show a small arrow in the header of the last visible column when more columns lie
  to the right (operator asks whether this is possible).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O8 Rules Explorer header repeats too many version tags.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O9 Rules display (ShowRules): header incomplete, the standard buttons are missing.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O10 Tool Intents: all counters still show 0.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O11 Proposal & CRP Dates: the Inspect dialog (e.g. CRP-410 state history) is cut through by the table's sticky column
  header and filter row, which are drawn on top of the dialog (stacking order: sticky thead above the modal);
  operator screenshot 2026-12-18 00:00:00.
- carried into CRP-414 (live test, HaSSD06 not testable yet) - O12 HaSSD06 Subsystem Inventory: no Up / Down / Top (navigation key or button) support, and no scroll bar visible or
  working.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O13 "Workspace Status Observations & Telemetry Ledger" reports that errors occurred, but the Workspace Supervision Hub
  shows no errors (the two displays disagree).

## Open Items, round 2 (operator live test 2026-12-18 00:00:00; collect, process on the operator's go)

- DONE (live test passed, operator 2026-12-19 00:00:00) - O14 Tool Explorer, light mode: very strange text colors; standardize the colors and avoid faint contrast, in light
  mode especially.
- DONE (live test passed, operator 2026-12-19 00:00:00) - O15 Tool Explorer, Execution Output: formatting "not nice"; ANSI color sequences (e.g. `[36;1m`) appear as
  replaced characters instead of being rendered or stripped.
- DONE (live test passed, operator 2026-12-19 00:00:00) - Done on the operator's GO 2026-12-19: O14 (`assets/LCMToolCatalog.css`: every color a `--te-*` token with a dark
  and a light value, light mode on the canonical RULE-DSP-001 palette incl. the base variables of this display;
  inline hex colors in `lcm-tool-explorer.js` and `LcmToolCatalog.psm1` replaced by tokens or classes); O15
  (`ansiToHtml` in `lcm-tool-explorer.js`: SGR colors rendered as `.ansi-*` spans with a palette per theme, other
  control sequences stripped, ESC also as U+FFFD or lost; stderr marked; the drawer follows the theme).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O16 Inventory Explorer does not react to the theme change (operator live test 2026-12-19 00:00:00).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O17 Control Hub has no theme button (operator live test 2026-12-19 00:00:00; RULE-DSP-002: Light/Dark switch in the topbar).
- DONE (live test passed, operator 2026-12-19 00:00:00) - Done on the operator's GO 2026-12-19: O16 (`assets/LCM_INVENTORY_VIEWER.html`: light palette on the RULE-DSP-001
  tokens under `body.light-theme`, fixed colors made tokens, saved theme applied on load, key `lcm_theme` shared with
  the other displays); O17 (`assets/CM_CONTROL_HUB.html`: "Theme" button in the topbar, theme applied in the head
  before the first paint, dark mode of the canonical tokens and of the fixed light surfaces and chips; light stays
  the default).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O18 Tool Explorer print preview in grayscale: text on light grey, not enough contrast (operator live test 2026-12-19 00:00:00).
- DONE (live test passed, operator 2026-12-19 00:00:00) - O19 Tool Explorer print preview ignores the landscape / portrait choice and shows one very long page without page
  breaks (operator live test 2026-12-19 00:00:00; RULE-DSP-007: @page, repeating thead, break-inside: avoid).
- DONE (live test passed, operator 2026-12-19 00:00:00) - Done on the operator's GO 2026-12-19 00:00:00 (O18, O19): `assets/lcm-table-print-atom.js` (shared by every display with
  Print): live preview on sheets of the chosen paper size and orientation with page-break bands and repeated column
  headers, too-wide tables scaled to the sheet, page count in the toolbar; grayscale = black text on white chips and
  headers (no grayscale filter); printing unclamps the window-height layout; light theme during preview and print.
  `assets/StandardTableDisplay.css`: light variants of the column badges (subsystem, role, user, dev, admin, NoExit).
  `modules/LcmToolCatalog.psm1`: no inline overflow on the table container.

## Live test 2026-12-19 00:00:00, round 3 (operator)

- O7 (arrow on the last visible column): requirement dropped by the operator ("I guess it can't be done"); the arrow
  code is removed from `assets/lcm-display-nav.js`.
- O10 (Tool Intents counters): counters did not rise; cause: `record_call` (`tools/sync_tool_catalog_db.py`) compared
  the whole command line with the intent key, so a call with arguments ("BootIdentity -h") was never counted. Fixed:
  the program is the first token; unit test `tests/test_tool_intent_record_call.py`. Counted are calls through the DO
  (`do.exe`, Tool Explorer runs); opening a display by macro is not a DO call.
- O12 (HaSSD06 inventory keyboard scrolling): operator cannot test yet (HaSSD06 not saved yet); stays open.
- O6 (second open brings the existing window to the front): does not work. Cause: the operator's browser is Zen; a
  display is found by its window title, and Windows shows only the active tab's title of each browser window, so a
  display in a background tab is never found (documented limitation). Operator 2026-12-19: carried over to CRP-414
  (browser extension); CRP-410 keeps the title-based reuse (works for a display that is the active tab of its window).
- Print header and footer (operator 2026-12-19 00:00:00): the display's print header block stays; a footer with date, time and
  page number is wanted. Done: page margin without the title line (it doubled the header block); bottom margin box
  "Printed <date time> | Data <date>", "<display> - <subsystem>", "page / pages" (Chromium browsers); bottom margin at
  least 10 mm; the list's end block shows print and data time ("End of list" instead of a fixed "1 / 1"). Zen /
  Firefox ignore CSS margin boxes and print their own footer (print option "Print headers and footers": date and
  page x of y).
- Operator 2026-12-19: all remaining live-test behaviour found OK (round 1 corrections, Execution Output colors,
  CRP-363); HaSSD06 inventory keyboard scrolling not testable yet.
- Found on the way: BUG-413 (BootIdentity fails at start, missing LCM_Tools Modules LoggingTools.psm1), registered,
  not started.
