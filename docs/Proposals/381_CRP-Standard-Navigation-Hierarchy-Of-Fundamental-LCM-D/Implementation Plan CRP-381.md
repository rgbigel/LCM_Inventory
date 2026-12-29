# Implementation Plan: CRP-381 - Standard Navigation Hierarchy Of Fundamental LCM Displays

Date: 2026-12-20 14:17:40

T1 / T2 were delivered by CRP-410 (table `standard_displays`, home page as root, Back to the registered parent).
This item adds T3 and checks T4; executed together with CRP-390.

| File | Change | Gate 0 clause |
|:---|:---|:---|
| `LCM_Inventory/assets/lcm-display-nav.js` | `window.LcmNav`: `params`, `item` (pushState + title), `onItem` (popstate) | T3 |
| `LCM_Inventory/assets/CM_CONTROL_HUB.html` | selected ITEM as `?Item=`; deep link applied when the ledger arrives | T3 |
| `LCM_Inventory/assets/LCM_INVENTORY_VIEWER.html` | documents window `?repo=`, preview `?repo=&doc=`; Close button removed, "n of m selected" in the top section, list scrolls and shares the height | T3, live test remarks |
| `LCM_Inventory/tools/Show-Rules.ps1` | rule file read view `?Rule=` | T3 |
| `LCM_Inventory/tools/Show-Home.py` | Open opens a new tab (operator live remark 2026-12-20 00:00:00) | T2 |
| `LCM_Inventory/tests/ControlHubLaunchFilters.test.cjs` | deep-link ITEM test, fixture state `pendingUrlItem` | T3 |
| `LCM_Inventory/docs/Requirements.md`, `Implementation.md` | section 3 item 8, section 3.16 | T1-T4 |