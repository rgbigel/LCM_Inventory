# Specification: CRP-416

Module: docs/Proposals/416_CRP-Supervision-inventory-owned-by-LCM-Supervision/Specification CRP-416.md  
Purpose: Supervision inventory owned by LCM_Supervision  
Path: LCM_Inventory/docs/Proposals/416_CRP-Supervision-inventory-owned-by-LCM-Supervision/Specification CRP-416.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-20 15:24:42

```yaml
CRP-ID: CRP-416
Title: Supervision inventory owned by LCM_Supervision
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-20 15:24:42
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-19: LCM_Supervision (the supervision box) gets an inventory of its own, inside it or belonging to it. To be taken up later; when work starts, Claude first reports the impact to the operator (rules RULE-SUB-002 subsystem inventory, RULE-SUB-008 / RULE-LCM-034 LCM_Inventory exclusivity, data placement, tools, displays, docs) before any design.
- Review: this Specification and the Walkthrough (decisions without the operator: derived task state, archive instead of delete, real hub actions, no shared core list).

## 2. Gate 0 Contract
### Target State (accepted by the operator 2026-12-20 15:10:32: LCM core, content tasks and runs)
- T1 A new repository `LCM_Supervision_Inventory` (pattern HaSSD06 / HaSSD06_Inventory) holds the inventory of the
  supervision box: SQLite `data/supervision.db` (git-ignored) with the committed projection `data/supervision.sql`.
- T2 Content (operator to confirm): the supervision tasks (today `LCM_Supervision/data/supervision_catalog.json`)
  and their runs (today `data/supervision_history.jsonl`), moved into the database; the JSON / JSON-lines files are
  retired (SQLite only). The supervised objects (BLE entities, hardware invariants) are a later step.
- T3 The supervision tools (`Manage-SupervisionTask.ps1`, `Invoke-SupervisionRunner.ps1`, `Show-Supervision.ps1`)
  read and write the database; the display `supervision` reads it live through the data service (RULE-DSP-017).
- T4 The repository is governed: onboarding checklist (root `.gitignore`, `.agents` / `.githooks` links, hooks,
  `Invoke-LCM_Audit.ps1`), tripartite docs, `docs/DataDesign-Supervision.md` (RULE-DOC-012), README.
- T5 Rules: the governed list of RULE-SUB-008 / RULE-LCM-034 names the new repository; proposals about it live in
  LCM_Inventory; its telemetry (runs) is an auto-accepted artifact (`*_Inventory` patterns of RULE-EFF-001 cover
  logs and subsystem inventory; the database projection is administrative data, RULE-EFF-002).

### Invariants and Exit Criteria
- Before any design, Claude reports the impact to the operator: what the inventory holds; where it lives
  (LCM_Supervision itself versus LCM_Inventory on behalf of LCM_Supervision); affected rules (RULE-SUB-001 / 002
  subsystem inventory and dashboard, RULE-SUB-008 and RULE-LCM-034 LCM_Inventory exclusivity for the governed LCM_*
  repositories, RULE-EFF-001 auto-accepted artifacts); tools, displays (Supervision Hub, ShowHome), docs, publish
  readiness gate 7. The target state is written after the operator's decision on that report.

### Exit Criteria
- Supervision tasks and runs come from the database only; the hub shows them live with time and source.
- `Test-GeneralReadiness.ps1` passes for LCM_Supervision and LCM_Supervision_Inventory; publish creates the new
  remote private (RULE-LCM-013 item 4).
- Live test: run a task, see the run in the hub; add / modify / delete a task through the tool.

### Explicit Non-Goals
- No work before the operator starts this CRP. (Started 2026-12-20.)
- No supervised-object inventory in this item (T2, later step) unless the operator decides otherwise.
- No change to the supervision tasks themselves (BLE, hardware invariants).

### Operator Decisions
- Version line (2026-12-20 15:10:32): LCM core, `10.8.x`, member of the governed list (RULE-SUB-008, RULE-LCM-034, RULE-REV-007).
- Content (2026-12-20 15:10:32): as drafted in T2, tasks and runs; supervised objects later (accepted draft).

## 3. Impact Report (Claude, 2026-12-20 14:41:38, for the operator's decision)

### What exists today
- `LCM_Supervision` is classified `lcm-governed` (LCM core), not `subsystem`.
- Task registry `data/supervision_catalog.json` (2 tasks: BLE fleet stability, host hardware invariants; schedule,
  runner, last run, observation counters) and run history `data/supervision_history.jsonl` (one line per run).
  Tools: `Manage-SupervisionTask.ps1` (CRUD, start / stop / run), `Invoke-SupervisionRunner.ps1`,
  `Show-Supervision.ps1` (display `supervision`, file data, own renderer).
- The registry is a JSON table; the operator retired JSON tables (SQLite only).

### What an inventory would hold (to decide)
- (a) the supervision tasks and their runs (registry + history), or
- (b) additionally the supervised objects (e.g. the 51 BLE entities, the hardware invariants with expected values)
  with their latest observed state.

### Where it can live
- A: in `LCM_Supervision/data/` as SQLite `supervision.db` (git-ignored) with committed `supervision.sql`
  projection. Allowed: RULE-SUB-008 / RULE-LCM-034 and readiness gate 7 forbid only `Proposals`, `DoT` and
  `scratch` outside LCM_Inventory, not data.
- B: in `LCM_Inventory/data/supervision/` on behalf of LCM_Supervision (like `tools.db`); keeps all CM data in
  LCM_Inventory, but the supervision box then depends on LCM_Inventory for its own state.
- C: a new repository `LCM_Supervision_Inventory` (pattern HaSSD06 / HaSSD06_Inventory); new governed
  repository with onboarding, versioning and publish obligations.

### Affected rules, tools, displays, docs
- RULE-SUB-001 / 002 (subsystem docs, `subsystem_inventory.json`, `SUBSYSTEM_DASHBOARD.md`): apply only if
  LCM_Supervision becomes a subsystem; as core repository not required.
- RULE-EFF-001 / 002: auto-accepted artifacts cover `*_Inventory/data/...` and `**/data/artifacts/**`; run
  telemetry written into `LCM_Supervision/data/` (A) is not covered and would need review per change -> one line
  in RULE-EFF-001 (rule change, with adapter and cross-reference). B and C are covered by the existing patterns.
- RULE-DOC-012: a structured database needs `docs/DataDesign-Supervision.md` (DDL, keys, projection, tools).
- RULE-DSP-017: database data is read live through the data service; the display `supervision` moves from its
  renderer to data-service views (as CRP-382 did for the hub).
- Tools: the three supervision tools switch from the JSON files to the database (language direction: Python).
- Displays: Supervision hub; ShowHome lists it under LCM_Supervision; relation to CRP-411 (Data Design display per
  subsystem).
- Publish readiness gate 7: no effect for A, B or C.

### Recommendation
- A with content (a) first: the inventory belongs to the supervision box, SQLite with SQL projection, one
  RULE-EFF-001 line, DataDesign document, live display; (b) as a second step when the supervised objects are named.
