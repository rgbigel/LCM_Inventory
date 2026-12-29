# Specification: CRP-410

Module: docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Specification CRP-410.md  
Purpose: Display Home Page And Display Hierarchy  
Path: LCM_Inventory/docs/Proposals/410_CRP-Display-Home-Page-And-Display-Hierarchy/Specification CRP-410.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-18 20:41:52

```yaml
CRP-ID: CRP-410
Title: Display Home Page And Display Hierarchy
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-15 17:19:49
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent

- Operator 2026-12-15: "we need a master home page that allows access to every standard display, giving its title,
  technical name/template, and allows call-up to it. When call-up can only be done/only makes sense when "outside"
  settings are chosen first, show that caller page instead. in the master home display, which is also a standard
  display (but does not need to show itself as a member), indicate the predecessor page in the display hierarchy.
  order the entries by significance number: Showtools, showcm etc. every page follows to its hierarchical parent when
  back is pressed".
- Facts 2026-12-15: seven displays are served by the DO daemon on port 9876 (tools, hub, dates, rules, inventory,
  tool_intents, atoms); further HTML pages are written by Show-* tools without the daemon (Readiness, Strategies,
  failure-analysis snapshots). Their identities are hard-coded in seven places (`src/do/daemon.go` routes and two maps,
  `LcmDisplayDependencies.psm1`, `LcmDisplayHttp.psm1`, `LcmStandardDisplay.psm1`, `Invoke-LcmDisplayRender.ps1`);
  adding ShowAtoms (CRP-363) needed all seven. Back buttons exist on some pages only and go to the browser history,
  not to a defined parent.
- Review: Specification (Gate 1). Gate 0 sign-off prototype: `Prototype ShowHome CRP-410.html` in this bundle (static, data of section 3; its links call up the live displays).

## 2. Gate 0 Contract

### Target State

T1 Display registry: one table `standard_displays` in `tools.db` holds every standard display: display id, title,
macro / short name, renderer, template, artifact, route, significance number (unique, 1 = most significant), parent
display id (hierarchy; NULL = the home page), caller display id (set when the display needs outside settings first:
the home page then opens the caller page). The DO daemon reads a generated export (it has no SQLite driver), like the
elevation policy.

T2 Home page `ShowHome` (display id `home`, route `/` and `/home`, served on port 9876): one row per registered
display except itself, ordered by significance: significance, title, technical name (macro, display id, template),
predecessor (parent display), call-up (link to the display, or to its caller page with a note).

T3 Back: every standard display has a Back control that opens its parent display (the home page for top-level
displays), not the browser history; the home page itself has none.

T5 Subsystem level and App column (operator 2026-12-15 00:00:00, Q4 a): the home page groups the displays by subsystem (`tools.subsystem` of the renderer; group order by the lowest significance in the group), with displays of other subsystems as members (ShowHaInventoryApp of HaSSD06, ShowSupervision of LCM_Supervision); an App column with filter comes from the App catalog (`app_constituents` of `proposals.db`) and fills as Apps are registered. Back of a top-level display leads to its subsystem group on the home page (`/home#<subsystem>`), not to the page top.

T4 Registration from the registry: the daemon routes, the render list and the PowerShell display lists take the
displays from the registry (export), so a new display is registered in one place.

T6 Live-test corrections (operator 2026-12-18 00:00:00, items O1-O13 of the Implementation Plan; operator "GO"): every display
has Refresh and one uniform group of the standard header buttons (Theme, Print, Refresh, Help, Back), keyboard
scrolling of its main area and a marker when columns lie to the right; ShowHome keeps title and filters frozen; an open
display window is brought to the front instead of opening a second one; intent call counters count; the display
defects found (Tool Explorer subsystem dropdown, Rules header, Dates dialog, HaSSD06 inventory scrolling, Supervision
error counts) are fixed. Affected repositories widen to LCM_Inventory, HaSSD06_Inventory, LCM_Supervision.

### Invariants and Exit Criteria

- Every display reachable on port 9876 before the change stays reachable under its current routes.
- Each registered display appears once on the home page (the home page not), in significance order; each Back leads to
  the registered parent; no hierarchy cycle (check in the store verify).
- Tests: registry check (unique significance, parents exist, no cycle, every route served), page render, Back targets
  in each template; live test by the operator.

### Explicit Non-Goals

- No redesign of the displays themselves beyond the Back control, their registry entry and the T6 corrections.
- No new displays other than the home page.

## 3. Proposed Registry Content (for operator decision Q2)

| Sig. | Display (macro) | Display id | Renderer / template | Parent | Caller first |
|---:|:---|:---|:---|:---|:---|
| 1 | Tool Explorer (`ShowTools`) | tools | `Show-ToolsExplorer.ps1` / `SHOW_TOOLS.html` | home | - |
| 2 | Control Hub (`ShowCM`) | hub | `Show-LcmControl.ps1` / `CM_CONTROL_HUB.html` | home | - |
| 3 | Rules Explorer (`ShowRules`) | rules | `Show-Rules.ps1` | home | - |
| 4 | Tool Intents Explorer (`ShowToolIntents`) | tool_intents | `Show-ToolIntents.ps1` | tools | - |
| 5 | Atoms Explorer (`ShowAtoms`) | atoms | `Show-Atoms.py` | tool_intents | - |
| 6 | CRP Dates | dates | `Show-LcmControl.ps1 -DatesMode` / `CM_CRP_DATES_READONLY.html` | hub | - |
| 7 | Strategy Engine (`ShowStrategies`) | strategies | `Show-Strategies.ps1` / `ShowStrategies.html` | hub | - |
| 8 | Workspace Inventory (`ShowLCMInventoryApp`) | inventory | `Show-LCM_InventoryApp.ps1` / `LCM_INVENTORY_VIEWER.html` | home | - |
| 9 | Readiness Explorer (`ShowLCMReadiness`) | readiness | `Show-LCM_Readiness.ps1` | inventory | - |
| 10 | Failure Analysis (`ShowFailureAnalysis`) | failure-analysis | `Show-FailureAnalysis.ps1` (snapshot) | hub | needs a retained report: caller page (Q3) |

## 4. Operator Decisions (Gate 0 signed off 2026-12-15 00:00:00 with the ShowHome prototype: "q1 a, q2 a, q3 a, do 410")

- Q1 Registry: DECIDED a (table `standard_displays` in `tools.db` with T4).
- Q2 Members, significance and parents: DECIDED a (section 3; plus ShowSupervision 11 and ShowHaInventoryApp 12 by Q4).
- Q4 Further hierarchy: DECIDED 2026-12-15 00:00:00 (operator): subsystem level plus App column; Back of a top-level display goes to its subsystem group (T5).
- Q5 Data design element per subsystem: DECIDED 2026-12-15 00:00:00 (operator, option a, now a placeholder only): each subsystem group of ShowHome ends with a placeholder row "Data design"; the display itself is passed on -> CRP-411.
- Q3 Failure Analysis: DECIDED a (the home page lists the retained reports; the row opens that list).
