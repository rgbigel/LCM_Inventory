# Walkthrough: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Purpose: Evidence of the CRP-410 implementation (DOIT 2026-12-15).  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-18 20:41:52

---

## Gate 0

- Prototype `Prototype ShowHome CRP-410.html` (static, two versions: flat, then with subsystem level and App column
  after Q4 a); operator 2026-12-15: "q1 a, q2 a, q3 a, do 410"; Q4 a with Back to the subsystem group.

## Results

- Registry: `sync` created the table (schema backup `scratch/db-backups/tools-20261215_173634_931163.sql`), 13 rows,
  `lcm_display_registry.py`: 0 findings; `sync_tool_catalog_db.py --action verify`: all PASS incl. display registry.
- DO daemon 10.2.14 built, task `LCM_DesktopDaemon_rgbig` restarted, `/health` 10.2.14. Every renderable display
  refreshed through `POST /displays/refresh/<id>` (Current, 0.7..4.7 s) and fetched at its first route (200) with the
  Back target: home none; tools, hub, rules, inventory `/home#LCM_Inventory`; tool_intents `/tools`; atoms
  `/tool_intents`; dates, strategies `/hub`; readiness `/inventory`; supervision `/home#LCM_Supervision`;
  ha_inventory `/home#HaSSD06`. Strategies, Readiness, Supervision and HaSSD06 Inventory are now served on port 9876.
- `GET /` with `Accept: text/html`: `LCM Home`; without: status JSON `ONLINE` (clients unchanged).
- Headless Edge: Control Hub shows the added Back (header), Dates' former inert Back leads to `/hub`, ShowHome
  renders 12 / 12 displays in 3 subsystem groups with 4 retained reports.
- Q5 placeholder: every subsystem group ends with an italic "Data design" row (tbd, CRP-411), not counted as a display;
  ShowHome refreshed through the daemon (Current).
- Catalog: `Show-Home.py` ShortName `ShowHome` level 1, trampoline `DoT/ShowHome.cmd`, macro synced.

## Mechanical checks

- `gofmt -l` empty, `go vet` clean, `go test` ok (`registry_test.go`: lookup by route / alias, artifact
  containment, Back injection, `/` home only for browsers).
- Parser 0 errors (LcmDisplayDependencies, LcmDisplayHttp, LcmStandardDisplay, Invoke-LcmDisplayRender);
  `py_compile` and flake8 clean; Python suite 53 OK (1 skipped), incl. `test_lcm_display_registry.py`.
- Pester display suites 68 run: the fixtures of LcmDisplayFreshness / LcmStandardDisplay / ToolExplorerVersion built
  workspaces without the registry export; `Get-LcmDisplayRegistry` now falls back to the module's registry and the
  opener checks only the id format (the daemon refuses unknown ids); afterwards 2 failures remain, both
  `ControlHubSafety` (pre-existing, attention item 2026-12-14).
- `lcm_doc_check.py gate` LCM_Inventory: exit 0; `lcm_rule_drift.py`: no drift.

## Live-test corrections O1-O13 (operator "GO" 2026-12-18, Specification T6)

- Daemon 10.2.14 rebuilt (`go build`, task `LCM_DesktopDaemon_rgbig` restarted twice, `/health` ONLINE); home, tools,
  rules, dates, ha_inventory, supervision, tool_intents refreshed through `POST /displays/refresh/<id>` (all Current).
- O10: `do.exe "pwsh -NoProfile -File LCM_Inventory\tools\Show-ToolIntents.ps1 -h" -sync` (local path) -> tools.db
  `tool_intents` rows with `call_count > 0`: 0 before, 3 after (the three intents of that script). First attempt with
  only the daemon hook counted nothing: the call ran on the local path (`Path: local`), hence `POST /intent_call`.
- Headless Edge (CDP, 1400x800), each display: header group / arrow / focus:
  - home: Theme, Refresh (no Back); title and filters frozen while the page scrolls, column headers below them.
  - tools: Theme, Print / PDF, Refresh, Help & Legend, Back; subsystem shown as text.
  - rules: Light Mode, Print / Preview, Refresh, Back in the header; one version tag.
  - tool_intents: Theme, Refresh, Help & Legend, Back; arrow on "Calls"; focus on the table area.
  - atoms: Theme, Refresh, Back; arrow on "Callers (scan)".
  - dates: Light, Print, Refresh, Back; Inspect dialog `z-index` 1000, drawn above the table header (screenshot).
  - ha_inventory: Light Mode, Print / PDF Export, Refresh, Back; active tab scrolls (focus on it, scroll bar shown);
    arrow on "Current Status".
  - supervision: Theme, Refresh, Back (former "Back to CM Hub" now leads to the parent); Errors card "Latest run of each
    task - 5 earlier run(s) with errors in the ledger"; arrow on "Actions".
  - readiness (no header): group fixed at the top right; inventory, hub, strategies: group in the header.
- O5 frozen top of Tool Intents: not reproducible (1600x900 and 900x650 keep title, filters and column headers).
- O6 needs the real desktop (window to the front): live test.

## Mechanical checks (live-test corrections)

- `gofmt -l` empty, `go vet` clean, `go test` ok; Parser 0 errors (LcmStandardDisplay.psm1, LcmToolCatalog.psm1,
  Show-Rules.ps1, Show-HaInventoryApp.ps1); `py_compile` and flake8 clean (Show-Home.py); `node --check`
  lcm-display-nav.js, lcm-tool-explorer.js.

## Live tests (operator)

- Open `ShowHome` (or `http://127.0.0.1:9876/`): groups, filters, Open links, "Choose report".
- From ShowAtoms press Back three times: Tool Intents -> Tool Explorer -> Home (LCM_Inventory group).
- Back in Control Hub, Dates, Readiness, Supervision Hub.
- Corrections O1-O13: Refresh and the uniform button group on every display; ShowHome frozen top; open ShowHome (or any
  display) twice: the second call brings the window to the front; arrow on the last visible column in a narrow window;
  Tool Intents counters grow after calls (Refresh); Dates Inspect dialog; HaSSD06 inventory scrolling with keys;
  Supervision Errors card text.
