# Implementation Plan: CRP-363 - Atom Data Design And ShowAtoms Display

Module: docs/Proposals/363_CRP-Atom-Data-Design-And-ShowAtoms-Display/Implementation Plan CRP-363.md  
Purpose: Concrete changes per file for T1..T5 of CRP-363.  
Path: LCM_Inventory/docs/Proposals/363_CRP-Atom-Data-Design-And-ShowAtoms-Display/Implementation Plan CRP-363.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-15 17:12:00

---

## T1 / T2 (done 2026-11-20 00:00:00 with CRP-358)

- Tables `atoms`, `atom_permissions`, `atom_calls`, view `v_atoms`, column `tool_intents.atom_id` in
  `tools/sync_tool_catalog_db.py`; documented in `docs/DataDesign-Tools.md` section 2.4.

## T3 ShowAtoms Display With Call Scan

| File | Change |
|:---|:---|
| `tools/lcm_atom_calls.py` (new) | Call scan: `is_call_line` (CRP-343 detection rules), `build_leaf_index` (atom script and intent trampolines), `resolve` (caller's repository first), `scan_calls`, `refresh_atom_calls`. |
| `tools/sync_tool_catalog_db.py` | `rebuild_atoms` refreshes `atom_calls` on every store write; `v_atoms` gains `callers` (view recreated; schema change backed up by `guarded_schema_setup`). |
| `tools/Show-Atoms.py` (new) | Renderer of `data/artifacts/SHOW_ATOMS.html` from `v_atoms`, `atom_permissions`, `atom_calls`; conflicts per the CRP-343 rules; filters; `--no-launch`; otherwise `Open-LcmStandardDisplay -DisplayId atoms`. |
| `modules/LcmDisplayDependencies.psm1`, `modules/LcmDisplayHttp.psm1`, `modules/LcmStandardDisplay.psm1`, `tools/Invoke-LcmDisplayRender.ps1` | Display identity `atoms`; the render worker runs a `.py` renderer with the registered python runtime. |
| `src/do/daemon.go` (10.2.13) | Routes `/atoms`, `/show_atoms`, `/show_atoms.html`, `/displays/<kind>/atoms`; `atoms`, `tool_intents`, `intents` renderable. Rebuild `DoT/do.exe`, restart task `LCM_DesktopDaemon_rgbig`. |
| Catalog | `Update-ToolCatalog.ps1` (tool row, intents `showatoms` / `show-atoms`, trampoline `ShowAtoms.cmd`); `Sync-LcmCatalogMacros.ps1` (macro `ShowAtoms` in `macro-definitions.md`); Claude adapter row and drift hashes. |

## T4 ShowToolIntents Level And Elevation

| File | Change |
|:---|:---|
| `tools/sync_tool_catalog_db.py` | `export_intents` adds `atom_id`, `atom_elevated`, `tool_level`, `tool_level_text`. |
| `tools/Show-ToolIntents.ps1` | Column Level (text 0..3) replaces Privilege; column Elevated from the atom with link `atom <id>` to `/atoms?atom=<id>`; filters; CLI columns Level, Elevated, Atom. |

## T5 Horizontal Scrolling

Measured on the served displays at 1100 px and 800 px window width (headless Edge, element widths): ShowTools,
ShowToolIntents and ShowRules already scroll inside a window-bounded table area; Control Hub tables fit.

| File | Change |
|:---|:---|
| `assets/LCM_INVENTORY_VIEWER.html` | `.table-container`: `overflow: hidden` -> `overflow: auto` + `max-height: calc(100vh - 48px)`; sticky header cells. |
| `tools/Show-LCM_Readiness.ps1` | `.table-container`: `overflow: auto` + `max-height: calc(100vh - 40px)`; sticky header cells. |
| `assets/CM_CRP_DATES_READONLY.html` | `body { min-width: 1180px }` removed (the page was wider than the window and clipped). |

## Documentation

- `docs/Requirements.md` section 3 item 5 (horizontal scrolling), REQ-WINV-009 status line; `docs/Architecture.md`
  section 1; `docs/Implementation.md` section 3.11; `docs/DataDesign-Tools.md` section 2.4.
