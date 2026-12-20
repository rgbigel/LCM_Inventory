# Implementation Plan: CRP-390 - UX Uniformity Of Standard Displays

Date: 2026-12-20 14:17:40

Executed together with CRP-381 (operator 2026-12-20: "do CRP-390 and CRP-381"); the common layer serves both.

| File | Change | Gate 0 clause |
|:---|:---|:---|
| `LCM_Inventory/assets/lcm-display-nav.js` | one theme state (`lcm_theme`, light default, all open displays follow), common Theme control replaces the page's own, one label set, frozen header for whole-page scrolling, applied after the page's own load handlers | T1, B5, B7 |
| `LCM_Inventory/assets/LCM_INVENTORY_VIEWER.html` | page = window height, only the table scrolls; compact cards; dark muted text readable; column filter drop-downs; documents window full height, list and preview share it; light default | B2, B3, B4, B6, B7, B8 |
| `LCM_Inventory/assets/ShowStrategies.html` | dark palette, tokens instead of fixed colors | B5, B7 |
| `LCM_Inventory/tools/Show-Rules.ps1` | shared `lcm_theme` instead of `lcm_rules_theme`, light default | B5 |
| `LCM_Inventory/assets/StandardTableDisplay.css` | light tokens = canonical RULE-DSP-001 palette (before cream) | B7, T2 |
| `LCM_Inventory/assets/CM_CONTROL_HUB.html` | Execution Output opens after every completed action | L2 |
| `HaSSD06_Inventory/tools/Show-HaInventoryApp.ps1` | light default in a fresh browser | T2 (found by the T3 check) |
| `LCM_Inventory/tools/lcm_display_contract_check.py` (new) | mechanical contract check of every registered display | T3 |
| `LCM_Inventory/docs/Requirements.md`, `Implementation.md`, `HaSSD06_Inventory/docs/Implementation.md` | contract (section 3 item 7), section 3.16 | T1 |
| `LCM_Inventory/tests/test_lcm_atoms.py` | table bounding checked on the new layout | exit criterion "no regression" |