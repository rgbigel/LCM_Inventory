# Walkthrough: CRP-381 - Standard Navigation Hierarchy Of Fundamental LCM Displays

Date: 2026-12-20 14:17:40

## Path Taken

- T1 / T2: already delivered by CRP-410 (`python lcm_display_registry.py list`: 14 displays, home as root, every
  Back to the registered parent, 0 findings). The open question "which displays are fundamental, which is the root"
  is answered by that registry.
- T3: the hub's `?Id=` is a launch filter of the work queue; reusing it for every selection would filter the queue
  on each click, so the selected ITEM got its own parameter `?Item=` (other launch parameters kept). Decision
  without the operator.
- T3, on the way: closing an item view first used `history.back()`; that would land on the previous item (e.g. the
  previous document), so closing now writes the plain page URL as a new entry; browser Back still returns to the item.
- T4: no LCM code chooses a browser: the DO daemon opens a display with `cmd /c start "" <url>` (Windows default);
  `Invoke-InteractiveDesktop.ps1` names browsers only to recognise window titles. Unchanged.
- Operator live remark 2026-12-20: "LCM Home, then start ShowCM: the home tab is replaced by ShowCM; expected a new
  tab". Open on the home page (and the failure-analysis report links) opens a new tab now.
- Inventory Explorer live test remarks (2026-11-20 00:00:00): Close button of the documents window removed (Back closes it),
  "n of m selected" in its top section, list scrolls and shares the height with the preview (with CRP-390 B8).

## Test Evidence (2026-12-20 14:17:40)

- Headless Edge flows through the daemon:
  - Rules: open InvariantRules.md, then LanguagePolicy.md -> `?Rule=`, title `<file> - ...`; Back -> previous
    rule; Close -> `/rules`, Back -> rule again; deep link `/rules?Rule=ElevationPolicy.md` opens it.
  - Hub: select CRP-381, CRP-390 -> `?Item=CRP:381` / `CRP:390`, title `CRP-390 - ...`; Back -> CRP-381
    selected; deep link `/hub?Item=CRP:390` selects it after the live ledger arrived.
  - Inventory: Docs LCM_Inventory -> `?repo=`; preview -> `?repo=&doc=`; Back -> list, Back -> page; deep link
    `?repo=LCM_AI&doc=README.md` opens the preview; Close then Back -> the document again.
  - Home: Open now carries `target="_blank"` (rendered page checked).
- ControlHubLaunchFilters.test.cjs: new test "Hub applies a pending deep-link ITEM once the live ledger arrives"
  passes; 8/9 overall (the restore test failure is the known one from 2026-12-14 00:00:00).