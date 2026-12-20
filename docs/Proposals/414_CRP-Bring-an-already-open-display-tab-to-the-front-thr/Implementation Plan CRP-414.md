# Implementation Plan: CRP-414 - Bring an already open display tab to the front through a browser extension

Date: 2026-12-20 14:49:57

| File | Change | Gate 0 clause |
|:---|:---|:---|
| `LCM_Inventory/src/do/extension.go` (new), `daemon.go` 10.2.18, `extension_test.go` (new) | `POST /displays/activate`, `GET /ext/poll`, `GET /ext/status`; window raised by the tab title | endpoint "activate display X", answer found / not found within a short timeout |
| `LCM_Inventory/DoT/do.exe` | rebuilt (daemon 10.2.18) | same |
| `LCM_Inventory/extensions/lcm-display-tabs/` (new) | extension: long-poll, find and activate the display tab | extension lists, activates and answers the daemon |
| `LCM_Inventory/modules/LcmStandardDisplay.psm1` 10.8.3 | ask the extension first, then window lookup, then new tab | second open brings the tab to the front; without extension as today |
| `LCM_Inventory/tools/lcm_browser_extension.py` (new) | default browser, build, install (policy file), uninstall, status | prerequisite handling, browser matrix |
| `LCM_Inventory/tools/Invoke-LCM_GoodMorning.ps1` 10.8.10 | `[BROWSER EXTENSION]` attention item | GoodMorning reports a missing extension |
| `LCM_Inventory/docs/Requirements.md` (section 3 item 9), `Implementation.md` (3.17), `install/Installation.md` (prerequisite, matrix) | documentation | prerequisite documented with the one-time steps |