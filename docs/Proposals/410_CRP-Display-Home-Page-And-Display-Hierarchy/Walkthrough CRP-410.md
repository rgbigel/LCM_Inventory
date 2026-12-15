# Walkthrough: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Purpose: Evidence of the CRP-410 implementation (DOIT 2026-12-15).  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-15 17:47:28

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

## Live tests (operator)

- Open `ShowHome` (or `http://127.0.0.1:9876/`): groups, filters, Open links, "Choose report".
- From ShowAtoms press Back three times: Tool Intents -> Tool Explorer -> Home (LCM_Inventory group).
- Back in Control Hub, Dates, Readiness, Supervision Hub.
