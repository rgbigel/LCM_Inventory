# Implementation Plan: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Purpose: Concrete changes per file for T1..T5 of CRP-410.  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Implementation Plan CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-15 17:47:28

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
