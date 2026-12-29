# Walkthrough: CRP-410 - Display Home Page And Display Hierarchy

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Purpose: Evidence of the CRP-410 implementation (DOIT 2026-12-15 00:00:00).  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Walkthrough CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: In Progress  
Date: 2026-12-19 15:03:16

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
  `ControlHubSafety` (pre-existing, attention item 2026-12-14 00:00:00).
- `lcm_doc_check.py gate` LCM_Inventory: exit 0; `lcm_rule_drift.py`: no drift.

## Live-test corrections O1-O13 (operator "GO" 2026-12-18 00:00:00, Specification T6)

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

## Live-test corrections round 2 (O14, O15; operator GO 2026-12-19 00:00:00)

- O14 cause: `LCMToolCatalog.css` and inline styles carried dark-mode hex colors (light blue / light green text,
  `#161b22` button background, `#0d1117` reset / set buttons) without light values; the light base palette
  (`--text-muted #839496` on `#fdf6e3`) is faint. Fix: `--te-*` tokens with dark values (unchanged look) and light
  values from the canonical RULE-DSP-001 palette; light mode also remaps the base variables of this display.
- O15 cause: the drawer set `innerText` with the raw output, so the ESC of `ESC[36;1m` showed as a replacement glyph.
  Fix: `ansiToHtml` renders SGR (bold, dim, italic, underline, 16 colors foreground / background, 256-color index
  below 16, resets) and strips cursor / erase / OSC sequences; Copy keeps the plain text.
- Checks: `node --check lcm-tool-explorer.js` ok; Parser 0 errors (LcmToolCatalog.psm1); ANSI pre-test 9 of 9 (ESC,
  U+FFFD, bare `[36;1m`, `[messages]` untouched, HTML escaped, CSI / OSC stripped, CRLF, 256-color); no hex color
  left in lcm-tool-explorer.js / LcmToolCatalog.psm1 (print header excepted); ToolExplorerVersion.Tests 4 of 4;
  UTF-8 without BOM, LF; `POST /displays/refresh/tools` state Current.
- Operator live test 2026-12-19: light colors look ok where available (O14 accepted in the live test).

## Live-test corrections round 2 (O16, O17; operator GO 2026-12-19 00:00:00)

- O16 cause: the Inventory Explorer button toggled `body.light-theme`, but the page had no light rules and never read
  the saved choice. Fix: light token block, `#30363d` / `#79c0ff` / row line as tokens, `applyThemeLocal` on load and
  on toggle (guarded for a page without body, as in the test stub).
- O17 cause: the Control Hub had no theme at all (light only). Fix: "Theme" button (`toggleHubTheme`), `data-theme`
  set in the head from `lcm_theme`; `:root[data-theme="dark"]` remaps the tokens and overrides the fixed light
  surfaces (filter inputs, row hover / selection, passive buttons) and chips (states, switches, cohorts).
- Checks: inline scripts of both pages compile (node vm); UTF-8 without BOM, LF; ControlHubLaunchFilters.test.cjs 7 of
  8 (the failing restore-state test is known, listed since 2026-12-14 00:00:00; the Inventory test my first version broke
  passes again); ControlHubSafety 9 of 11 (both failures also with the committed template: `{{REPO_NAME}}` from
  LCM_Shared docs, missing `if (prio === 0) return false;`); test_lcm_display_registry 9 of 9 (the nav script test
  expected the wording before the O4 rework: `meta[name="lcm-display-parent"]` and `data-lcm-back`; now `meta('lcm-display-parent')`
  and `data-lcm-keep`, same requirement, Implementation.md); `POST /displays/refresh/hub` and `/inventory` state Current; served pages carry the new code.
- Operator live test 2026-12-19: theme switch works in Control Hub and Inventory Explorer (O16, O17 accepted in the
  live test).

## Live-test corrections round 2 (print preview; operator GO 2026-12-19 00:00:00)

- Grayscale cause: `filter: grayscale(100%)` on badges and cells turned colored text on tinted chips into grey on
  light grey; in dark mode the column headers printed white on light grey. Fix: black text, white chips and headers
  with dark borders; preview and print set the light theme for their duration (removed only if the atom set it).
- Page cause: the live preview was one 1200 px sheet without paper size, orientation or breaks; printing stayed on one
  clipped page because html / body / container are fixed to the window height with overflow hidden, and the Tool
  Explorer container carried an inline `overflow: auto !important` that beat every print rule. Fix: preview sheets
  in mm per paper size / orientation, rows measured, break band "Page n" plus repeated header at each break,
  too-wide table scaled (zoom, as the browser shrinks it when printing); print unclamps the layout; inline overflow
  removed.
- Found on the way: the column badges (subsystem, role, user, dev, admin, NoExit) had dark-mode colors only, also in
  normal light mode; light variants added in StandardTableDisplay.css.
- Checks (headless Edge, CDP, Tool Explorer, 341 rows, starting in dark mode): preview A4 landscape 19 pages, portrait
  9 pages, portrait grayscale 9 pages; grayscale header and badge computed black on white, no filter; after exit no
  break rows, no light theme left, no zoom; print emulation: body and container overflow visible; printToPDF portrait
  grayscale 9 pages (equal to the preview); screenshots checked (sheets, bands, chips readable). `node --check`
  lcm-table-print-atom.js; Parser 0 errors LcmToolCatalog.psm1; ToolExplorerVersion 4 of 4, LcmDisplayFreshness 17
  of 17, test_lcm_atoms 13 of 13; UTF-8 without BOM, LF.
- Operator live test 2026-12-19: preview landscape / portrait ok; printed output tiny and lines cut, no page breaks.
  Cause: printing from inside the preview kept the preview's sheet width (297 mm + padding), zoom and screen styles
  (dark background, top padding) in the print layout. Fix: preview styles `@media screen` only;
  `suspendPreviewLayout` (break rows, sheet width, padding, zoom) before printing (button and `beforeprint`, i.e.
  Ctrl+P too), preview restored after printing. Check (operator path in headless Edge, 1920x1080, light mode: header
  Print -> Live Preview -> wait 9 s -> Print / Save PDF): breaks kept after 9 s (18), at `window.print()` 0 break rows,
  no sheet width, no zoom; PDF printed inside the preview landscape 19 pages = preview, portrait 9 pages = preview;
  portrait PDF rendered: full lines, all columns, black on white. Cosmetic: page 1 shows the title twice (page margin
  header on every page plus the display's own print header block).
## Live test 2026-12-19 00:00:00, round 3

- Tool Intents counters: tools.db had 6 of 711 intents counted, newest 2026-12-18 20:52:00. `do.exe "BootIdentity -h"`
  left bootidentity at 1. `Update-LcmToolIntentCall` against a scratch copy of tools.db: not counted. Cause in
  `record_call`: name = whole command line. Fix: first token (quoted first token unquoted); the script regex over the
  whole line stays. No intent key equals a plain program name (pwsh, cmd, python, git, ...), so first-token matching
  counts no plain program calls. `tests/test_tool_intent_record_call.py` 6 tests: 1 failure before the fix, 6 of 6
  after; py_compile and flake8 (E9,F63,F7,F82,F401,F541,F841) clean. Live: `do.exe "BootIdentity -h"` -> bootidentity
  2 calls, 2026-12-19 14:25:29.
- More-columns arrow removed (operator dropped the requirement): `node --check` lcm-display-nav.js ok, no reference
  left in tests or daemon; test_lcm_display_registry 9 of 9.
- Window reuse: running browser windows: Zen Browser, title "LCM Atoms Explorer - Zen Browser" (active tab only);
  `Open-LcmStandardDisplay` asks `/foreground` with the page title; displays in background tabs are not found.

## Live test 2026-12-19 00:00:00, round 4 (print footer; operator: remaining behaviour OK)

- Zen check (headless Zen 1.27b, WebDriver BiDi, own temporary profile, portrait PDF of the Tool Explorer): 9 pages,
  column header repeated on every page, no page-margin header or footer (Firefox-based browsers do not render CSS
  margin boxes; BiDi printing has no browser header / footer).
- Footer change in `lcm-table-print-atom.js` (see Plan). On print (`beforeprint`) the module refreshes the page rules
  and header / footer from the saved print settings (a first version read the dialog fields and printed Zen in the
  wrong orientation, 19 instead of 9 pages; corrected, 9 pages again).
- Edge PDF printed from inside the preview, portrait: 9 pages; page 1 rendered: header block once ("LCM Tool Explorer",
  "Short-Names", "SHOW_TOOLS.html"), footer "Printed 2026-12-19 14:55:00 | Data 2026-12-19 13:55:45",
  "LCM Tool Explorer - LCM", "1 / 9".
- Tests: LcmDisplayFreshness + ToolExplorerVersion 21 of 21; test_lcm_atoms, test_lcm_display_registry,
  test_tool_intent_record_call OK; `node --check`; UTF-8 without BOM, LF.
- Operator 2026-12-19: remaining behaviour found OK (round 1 corrections, Execution Output colors, CRP-363); open:
  HaSSD06 inventory keyboard scrolling (not testable yet), Zen print footer from the browser's own option.
- Operator 2026-12-19: Zen prints no footer (also not its own); the operator waits for Zen to improve (no change here).
  The HaSSD06 keyboard-scrolling live test is carried over to CRP-414 (section 5). Operator accepts CRP-363 and
  CRP-410 together, then publish.

## Live tests (operator)

- Open `ShowHome` (or `http://127.0.0.1:9876/`): groups, filters, Open links, "Choose report".
- From ShowAtoms press Back three times: Tool Intents -> Tool Explorer -> Home (LCM_Inventory group).
- Back in Control Hub, Dates, Readiness, Supervision Hub.
- Corrections O1-O13: Refresh and the uniform button group on every display; ShowHome frozen top; open ShowHome (or any
  display) twice: the second call brings the window to the front; (arrow on the last visible column: dropped);
  Tool Intents counters grow after calls (Refresh); Dates Inspect dialog; HaSSD06 inventory scrolling with keys;
  Supervision Errors card text.
- O14 / O15: Tool Explorer in light and dark mode (texts, badges, buttons, menus, modals); run a tool with colored
  output (e.g. a tool writing `[INFO]` lines) and look at Execution Output in both modes.
- O16 / O17: Inventory Explorer and Control Hub: switch the theme, reload (the choice stays), switch in one display
  and open the other (same theme); Control Hub dark mode: table, filters, switches, dialogs readable.
- Print preview (Tool Explorer, Print / PDF -> Live Preview): switch Landscape / Portrait and paper size (page count and
  sheet width change, bands "Page n" with repeated header), Grayscale (black on white), then Print / Save PDF (pages as
  in the preview); also from dark mode. Other displays with Print (Control Hub, Rules) use the same module.
