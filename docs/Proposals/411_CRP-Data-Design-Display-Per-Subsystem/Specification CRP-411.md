# Specification: CRP-411

Module: docs/Proposals/411_CRP-Data-Design-Display-Per-Subsystem/Specification CRP-411.md  
Purpose: Data Design Display Per Subsystem  
Path: LCM_Inventory/docs/Proposals/411_CRP-Data-Design-Display-Per-Subsystem/Specification CRP-411.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-15 17:53:40

```yaml
CRP-ID: CRP-411
Title: Data Design Display Per Subsystem
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf
Date: 2026-12-15 17:53:40
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 4
App-ID: None
```

---

## 1. Executive Summary & Intent

- Operator 2026-12-15 00:00:00 (CRP-410, Q5 a): each subsystem group of the home page ShowHome gets a "Data design" entry that
  opens the data design of that subsystem; "at this time, just make data design a dummy entry, tbd by a new crp".
- Today: CRP-410 shows a placeholder row "Data design" (tbd, CRP-411) at the end of every subsystem group.
- Review: Specification (Gate 1).

## 2. Gate 0 Contract

### Target State

T1 A data design display per subsystem, called up from the "Data design" row of its ShowHome group, showing the
subsystem's data design documents (`DataDesign*.md` of the subsystem's repositories) and their tables.

### Invariants and Exit Criteria

- The display is a registered standard display (table `standard_displays`), its Back leads to its subsystem group.
- The placeholder rows of CRP-410 are replaced by real call-ups.

### Explicit Non-Goals

- No change to the data design documents themselves.

## 3. Questions (answered by operator 2026-12-26 00:00:00)

- Content: rendered documents only, or also the live schema of the subsystem databases (tables, columns, row counts)? **Answer: the live schema (tables, columns, row counts) too.**
- One display with a subsystem parameter, or one display per subsystem? **Answer: one display with a subsystem parameter.**

## 4. Reopened 2026-12-26 00:00:00 (operator)

- Drill-down: hierarchical tables to follow (database -> table -> sub-tables -> column definitions); structure only.
- Missing relations are declared as real foreign keys (tools.db).
- Column descriptions are copied into a descriptions table for the display.
- Home numbers are <group>-<position> (home 0-0); "Data design" is <group>-0.
