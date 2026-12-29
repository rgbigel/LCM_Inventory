# Walkthrough: CRP-390 - UX Uniformity Of Standard Displays

Date: 2026-12-20 14:17:40

## Path Taken

- Side-by-side check of all 13 routed displays in both themes (headless Edge screenshots through the DO daemon).
  Findings before the change: home, atoms and live_review ignored the stored theme (always light); rules and
  readiness ignored it the other way (rules had its own key `lcm_rules_theme`); strategies had no theme switch and
  no dark palette; five different label sets for Theme / Refresh / Back; home, strategies, inventory and readiness
  scrolled as a whole page; six displays used a cream light palette, the others the canonical one.
- Decision without the operator: the contract lives in the common layer `lcm-display-nav.js` (already injected into
  every page by the daemon) instead of 13 page edits; pages were changed only where their own code contradicted it.
- Issue on the way: a deferred script runs before the page's own `DOMContentLoaded` handlers, so the Dates page
  relabelled the common Theme control afterwards; the layer now applies itself after them (`setTimeout 0`).
- Issue found by the new check (T3): in a fresh browser the Inventory Explorer and the HaSSD06 inventory stored dark
  as default before the common layer ran, and every display then followed dark; both default to light now
  (RULE-DSP-002). HaSSD06_Inventory joined the affected repositories.
- L1 (Tool Explorer subsystem drop-down) was already settled by CRP-410 (header shows the active filter as text);
  checked, unchanged.
- L2: the hub captured the output of every action, but the drawer stayed collapsed on success ("Exit 0" only);
  it opens after every completed action now.
- Removed on the way: the static badge "LCM Active 10.0.0" in the Inventory Explorer header (RULE-DSP-016).
- BUG-393 open item "Control Hub controls still labeled 'Available in a later lifecycle-action release'": no such
  label exists in the hub any more (search 2026-12-20 00:00:00); settled.

## Test Evidence (2026-12-20 14:17:40)

- `python lcm_display_contract_check.py`: 13 displays, 0 findings (before the HaSSD06 fix: 1 finding, fresh
  browser dark).
- Syntax: `node --check` lcm-display-nav.js; inline scripts of LCM_INVENTORY_VIEWER.html, ShowStrategies.html,
  CM_CONTROL_HUB.html and the rendered artifacts SHOW_RULES.html, CM_CONTROL_HUB.html, LCM_INVENTORY_VIEWER.html:
  clean; `Parser::ParseFile` Show-Rules.ps1, Show-HaInventoryApp.ps1: 0 errors; `py_compile` / flake8 gate
  set lcm_display_contract_check.py, Show-Home.py: clean.
- Screenshots of all displays in both themes: one theme state, one label set, canonical light palette everywhere.
- Hub L2: maintenance `-DryRun` through `executeDaemonCommand`: drawer 231 px with the report (before 27 px).
- Unit tests: test_lcm_atoms 13/13 (after the layout alignment), test_lcm_display_registry 9/9,
  LcmDisplayFreshness + LcmDisplayVersion Pester 23/23, ControlHubLaunchFilters.test.cjs 8/9 (the failing restore
  test is the known one from 2026-12-14 00:00:00, `document is not defined` in `LcmDisplayRestoreState`, unchanged).