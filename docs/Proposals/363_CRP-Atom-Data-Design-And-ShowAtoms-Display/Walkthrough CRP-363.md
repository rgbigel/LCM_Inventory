# Walkthrough: CRP-363 - Atom Data Design And ShowAtoms Display

Date: 2026-12-15 17:11:04

## T1/T2 tables (2026-11-20 17:32:48, with CRP-358, operator instruction)

- Built per `data/analysis/CRP-363/DataDesign-Atoms-Draft.md` revision 2: `atoms`, `atom_permissions`, `atom_calls`, view `v_atoms`; `tool_intents.atom_id`.
- Open question of the draft decided without the operator (operator 2026-11-20: no trivial questions): `required_switch` is an explicit column, NULL until a catalog entry declares one.
- Result: 330 atoms, 85 elevated, 6 permissions, 0 conflicts (matches the draft facts). `atom_calls` stays empty until the call scan of T3.
- Open: T3 ShowAtoms display incl. the call scan, T4 ShowToolIntents level text / elevation column.

## T3 / T4 / T5 (DOIT, 2026-12-15 17:10:59)

### Facts measured before the change (T5)

- Headless Edge at 1100 px and 800 px against the served displays (port 9876), element widths read from the DOM:
  - ShowTools, ShowToolIntents, ShowRules: table area bounded to the window, `overflow: auto`, horizontal bar visible.
  - Inventory: `.table-container` `overflow: hidden`, at 800 px table 791 px in 705 px: the action column was cut
    without a scroll bar; the page scrolled, not the table.
  - Readiness: `overflow-x: auto` but the table area was not bounded, so the bar sat below the last row only.
  - Dates: `body { min-width: 1180px }` in a `body { overflow: hidden }` page: the right part of the page was cut.
  - Control Hub: tables fit; the cut-off header buttons are not table columns (see Specification, Open Items).

### Results after the change

- T5 at 800 px: Inventory table 790 px in a 690 px area with `overflow: auto`, bounded height, bar in view;
  Readiness the same (745 in 690); Dates page no longer wider than the window, its table area scrolls itself.
- T3: `sync` run: `atom_calls` 179 calls from 71 tools to 81 atoms; `verify`: 0 intents without atom, 0 atom
  conflicts, 0 orphans. ShowAtoms: 340 atoms, 85 elevated, 81 called, 4 with conflicts. The 4 atoms
  (`Invoke-InteractiveDesktop.ps1`, `LcmDesktopDaemon.ps1`, `Register-LcmDesktopDaemon.ps1`,
  `Test-LcmDeterministicGate.ps1`) are exactly the 11 violations `Export-LcmElevationPolicy.py --check` already
  reported before this CRP (unchanged rule, now visible per atom).
- T4: ShowToolIntents shows Level (`3 ADMIN`, `1 GRANTED`, ...) and Elevated (`YES` / `no`) with `atom <id>`
  links; CLI: `showtoolintents ... Level 1 granted, Elevated no`.
- DO daemon 10.2.13 built (`go vet` clean, `go test` ok, `gofmt -l` empty), task `LCM_DesktopDaemon_rgbig`
  restarted, `/health` ONLINE 10.2.13; `POST /displays/refresh/atoms` and `/tool_intents`: Current;
  `GET /atoms` 200 `LCM Atoms Explorer`. Old binary deleted after the restart.
- Catalog: `Show-Atoms.py` (ShortName `ShowAtoms`), intents `showatoms` / `show-atoms`, trampoline
  `DoT/ShowAtoms.cmd`; `Sync-LcmCatalogMacros.ps1` added `ShowAtoms` and the missing `ShowStrategies`.

### Mechanical checks

- Parser: 0 errors (Show-ToolIntents, Invoke-LcmDisplayRender, LcmDisplayDependencies, LcmDisplayHttp,
  LcmStandardDisplay, Show-LCM_Readiness); `py_compile` and flake8 (E9,F63,F7,F82,F401,F541,F841) clean.
- `tests/test_lcm_atoms.py` 13/13 (call lines, repository resolution, scan on a throw-away store, CRP-343
  conflicts, intents export fields, page, registration, T5 templates); Python suite 44 OK (1 skipped).
- Pester (display, tool, rule health suites): 71 run, 68 passed before the test update; `InvokeLcmDisplayRender`
  pinned the old summary text `v10.0.1` (now the component version, test matches any version): 4/4 after the update.
  `ControlHubSafety` 2 failures concern the Control Hub template, which this CRP does not change (pre-existing).
- `lcm_doc_check.py gate` LCM_Inventory / LCM_AI: exit 0; `Test-GeneralReadiness.ps1` LCM_Inventory: 7/7;
  `lcm_rule_drift.py`: no drift (hashes updated for macro-definitions); `Test-LCMRuleHealth.ps1`: exit 0.
- Header wrap (Specification O1): Control Hub and Dates at 800 px after the change: header buttons and toolbar wrap,
  no element beyond the window except the table inside its own scroll area and the status rail (own scroll bar).
- Catalog metadata (Specification O2): `Show-Atoms.py` level 1, audience User; `lcm_atom_calls.py` Internal;
  `Update-ToolCatalog.ps1` and `Sync-LcmCatalogMacros.ps1` rerun (macro description now the catalog description).
