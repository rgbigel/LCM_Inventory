# Specification: CRP-427

Module: docs/Proposals/427_CRP-Elevation-model-correction-tools-admin-as-primary/Specification CRP-427.md  
Purpose: Elevation model correction: tools.admin as primary eligibility, atom check secondary  
Path: LCM_Inventory/docs/Proposals/427_CRP-Elevation-model-correction-tools-admin-as-primary/Specification CRP-427.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 12:44:38

```yaml
CRP-ID: CRP-427
Title: Elevation model correction: tools.admin as primary eligibility, atom check secondary
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 12:01:49
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Follow-up of CRP-422 part 1 (deviation found 2026-12-22 00:00:00). Current behaviour: CRP-343 decides elevation per atom (tool_intents.elevated), tools.admin carries four levels 0 TBD / 1 granted / 2 controlled / 3 admin that never reached the rules (CRP-343 T6); the DO fast path elevates any authenticated command naming a level-3 script without checking the user's admin state; BUG-421 made the 86 level-3 tools (101 trampolines) really elevate. Operator model: tools.admin (Tool Explorer admin column) is the first level: admin-required = eligible for elevation, actual elevation depends on whether the user is an admin; the atom check is a secondary check of a tool's internal calls. Target model (binary column, or binary plus a list of permitted elevated callees) decided only after CRP-422 part 1 is documented (operator Q3 open). Includes the review of the 86 level-3 tools by the operator. DONE (2026-12-25 00:00:00, this item).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract

Model decided by the operator 2026-12-25: yes/no plus a list of permitted calls. Data 2026-12-25: `tools.admin` 0 = 20,
1 = 246, 2 = 3, 3 = 86 tools; 190 recorded calls in `atom_calls`.

### Target State

- G1 `tools.admin` is yes/no (1/0): yes = the tool is eligible for elevation. It never elevates by itself; elevation
  happens only when the user is an admin.
- G2 Every eligible tool has a list of the elevated actions (atoms) it may call. An elevated call is granted only when
  the tool is yes, the atom is in its list and the user is an admin. The DO fast path and slow path use the same single
  decision.
- G3 Conversion of the current values: 0 and 1 -> no; 2 -> yes with its existing list; 3 -> yes with its own elevated
  action plus those from its recorded calls (2026-12-25: 85 of the 86 have their own elevated action, 7 a recorded call). A
  level-3 tool with neither -> no. New tools start as no.
- G4 The operator reviews the converted list of level-3 tools (tool, proposed yes/no, permitted actions) before it is
  applied.
- G5 One permission table and one elevation flag per atom; the catalog sync keeps a value set in `tools.db` and
  regenerates the elevation policy.
- G6 RULE-ELEV-001 / 003 / 006 / 007 state this model (RULE-AUTH-002 items in the same change set).

### Invariants and Exit Criteria

- A database backup precedes the conversion; no table column is removed (`tools.admin` stays).
- Tests prove every grant and deny case (yes/no, listed/unlisted atom, admin/non-admin user, fast and slow path).
- The consistency check reports zero elevated calls without permission.
- Non-interactive runners are never blocked by a UAC prompt; elevated consoles stay open (RULE-ELEV-002 / 005).
- Operator live test: one permitted tool elevates, one unlisted call is refused.

### Explicit Non-Goals

- Protecting the tables against changes by the operator account (separate item, section 4).
- Retiring the legacy PowerShell daemon and the end of the key transition (section 4, separate item).
- No change to what any tool does apart from whether it may elevate.

## 3. Open Items

Deviations found by CRP-422 Part 1 (inventory `LCM_Inventory/data/analysis/CRP-422/Part1-Inventory-R001.md`); documented there as current behaviour:

1. `tools.admin` holds four levels (0 TBD / 1 granted / 2 controlled / 3 admin, CRP-343); the operator model is binary; the levels are in no rule (CRP-343 T6 not done). DONE (2026-12-25 00:00:00).
2. DO fast path (`src/do/elevation.go` `verifyLegalElevation`) elevates any authenticated single command naming one elevated atom, without the caller's level and without the user's admin state. DONE (2026-12-25 00:00:00).
3. Slow path `callerDecision`: level 3 any atom, level 2 listed atoms, levels 0 / 1 none. DONE (2026-12-25 00:00:00).
4. Since BUG-421 every level-3 tool (86 tools, 101 trampolines) really elevates when started non-elevated; many need no elevation (operator review of the level-3 list, e.g. `Create-LcmTool.ps1`). DONE (2026-12-25 00:00:00).
5. Three elevation flags: `tools.intent_elevated`, `tool_intents.elevated`, `atoms.elevated`. DONE (2026-12-25 00:00:00).
6. Two permission tables for the same fact: `atom_permissions` (by id) and `tool_atom_permissions` (by path and intent key). DONE (2026-12-25 00:00:00).
7. `Export-LcmElevationPolicy.py` reports 11 open `non-admin-tool-invokes-elevated-atom` violations (also carried in CRP-373).
8. Catalog build precedence (`tools/Update-ToolCatalog.ps1`): the stored `tools.db` row is overridden by the code dictionary `$metadataOverrides` inside the script (29 `Admin`, 67 `Audience` entries), which is overridden by `config/tool_catalog_overrides.json`; a tool without a declared level gets 3 from a text heuristic (patterns such as `Administrator`, `HKLM:`, `icacls`, role Invariants / Repair, a fixed name list) else 0; a repository whose `AGENTS.md` says `Elevation: Administrator` forces 3 (unless 2). A value stored in `tools.db` is therefore replaced at the next catalog sync wherever a higher source names it. Applies to `Admin` (and `AllowedAtoms`). DONE for `Admin` (2026-12-25 00:00:00); other columns -> CRP-428.
9. Moved to BUG-429 (operator 2026-12-22 00:00:00). No tool runs `Export-LcmElevationPolicy.py`; `data/tools/elevation_policy.json` is regenerated only by a manual run (last 2026-12-21 13:30:00), so the DO daemon can decide on a policy older than `tools.db` (CRP-343 T3 "regenerated by every catalog sync" not implemented).

## 4. Carried From CRP-343 (superseded by CRP-427, operator 2026-12-25 00:00:00)

Open at supersession; design context stays in the CRP-343 bundle.

Steps of the CRP-343 Implementation Plan:

| Step | State |
|:-----|:------|
| 3    | done: policy export with levels and lists; open: export run by the catalog sync         |
| 7    | open: legacy daemon retirement and the 9 callers; key transition (`LCM_DO_REQUIRE_KEY`) |
| 8    | open: RULE-ELEV-001/003/006/007 (ADMINMODE)                                             |
| 9    | open: diagrams in `docs/Implementation.md`, use cases in `docs/Requirements.md`         |
| 10   | done for the core: Go call-table test, Pester levels/policy test; open: live tests per T2 row through the DO |

- Open (2026-11-19 00:00:00): retire candidates `LCM_Tools\tools\asus-debloater.ps1` and `SystemConfiguration\Source\asus-debloater.ps1` (kept: `SystemConfiguration\Source\Invoke-AsusDebloater.ps1`); 19 failing unit test cases surfaced by the new LCM_Inventory readiness gate; the remaining conflicts are 11 (Walkthrough section 11).
- Open as well: the 13 remaining conflicts of the consistency check (`data/tools/elevation_policy.json`, `violations`; 31 before 2026-11-19 00:00:00, Walkthrough sections 6 and 7) await step 7 (9 callers of the retired `Invoke-InteractiveDesktop.ps1`) and the keyless-caller migration (4 daemon lifecycle callers); the 5 individual cases are decided (Specification T4); BUG-348 daemon items; then CRP-361.
- Specification T3: end of the key transition (every posting tool sends the key, then `LCM_DO_REQUIRE_KEY=1`).
- Specification section 4: integrity of the intent table (G1 governed atom only changes `admin` / `elevated`, G2 policy
  hash check in the daemon, G3 changes logged and reviewed), planned as a separate item after the model.
- Carried by BUG-393 from CRP-361: admin level of `Set-LcmWindowZone.py` (operator catalog decision).
