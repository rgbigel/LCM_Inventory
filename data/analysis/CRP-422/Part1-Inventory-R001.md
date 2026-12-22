# CRP-422 Part 1 Inventory R001: Elevation And Tool Catalog

Module: data/analysis/CRP-422/Part1-Inventory-R001.md  
Purpose: Inventory of every code unit of CRP-422 Part 1 against the main documentation of LCM_Inventory (T4); input of the documentation text of Part 1.  
Path: LCM_Inventory/data/analysis/CRP-422/Part1-Inventory-R001.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: Evidence (run R001, immutable; a new run gets R002)  
Date: 2026-12-22 12:03:06

---

## Provenance

- Scope: CRP-422 Specification T3 Part 1 (tool catalog `data/tools/tools.db`, its writers and readers, trampolines
  `DoT/*.cmd`, Tool Explorer, elevation policy export, DO daemon elevation decision).
- Method: (1) code units listed from `src/do/*.go`, `modules/`, `tools/`, `assets/` by name; (2) mention count of every
  unit and concept in `docs/Implementation.md`, `Architecture.md`, `Requirements.md`, `DataDesign-Tools.md`,
  `Implementation of Security in LCM.md`, `README.md`; (3) live DDL of `tools.db` read-only (`sqlite_master`);
  (4) the passages found read and compared with the code (`src/do/elevation.go` 10.2.12, `tools/Update-ToolCatalog.ps1`
  10.8.17, `tools/Export-LcmElevationPolicy.py`, `assets/lcm-tool-explorer.js`).
- Live data 2026-12-22: 350 tools (admin level 0 = 18, 1 = 243, 2 = 3, 3 = 86); audience User 59, Developer 291;
  390 trampolines, 101 with an elevation branch.

## Status Values

- `described`: the documentation states what the code does.
- `partial`: mentioned, but the mechanism (decisions, data flow) is not described.
- `missing`: not described.
- `contradicting`: the documentation states something else than the code or the database.
- `deviation`: the code works as described below, but the behaviour is wrong or unwanted (operator 2026-12-22);
  documented as current behaviour and linked to its follow-up CRP.

## Data (`data/tools/tools.db`)

| Unit | Implementation | Architecture | Requirements | DataDesign-Tools | Finding | Follow-up |
|:--|:--|:--|:--|:--|:--|:--|
| `tools` column `admin` | missing | missing | missing | contradicting | DataDesign: `CHECK(admin IN (0, 1))`, "BOOLEAN"; live: INTEGER without check, levels 0 TBD / 1 granted / 2 controlled / 3 admin (CRP-343); the levels are in no rule (CRP-343 T6 not done) | deviation CRP-427 |
| `tools` column `audience` | missing | missing | missing | contradicting | DataDesign: `User`, `Maintenance`, `Internal`; live: only `User`, `Developer` | deviation CRP-428 |
| `tools` columns `role`, `domain` | missing | missing | missing | partial | listed (CRP-358 reconciliation), meaning not stated; `role` holds `Internal` for 3 tools | CRP-428 |
| `tools` column `intent_elevated` | missing | missing | missing | partial | a third elevation flag beside `tool_intents.elevated` and `atoms.elevated` | deviation CRP-427 |
| `tools` other columns | missing | missing | missing | described | | |
| `tool_intents` | partial | missing | missing | described | own `audience`, `role`, `elevated` per intent (copies of tool and atom data) | CRP-427 / CRP-428 |
| `atoms`, `v_atoms` | partial (3.11) | missing | missing | described | | |
| `atom_calls` | described (3.11) | missing | missing | described | | |
| `atom_permissions`, `tool_atom_permissions` | missing | missing | missing | described | two permission tables for the same fact (by id, and by path + intent key) | deviation CRP-427 |
| `tool_aliases`, `tool_parameters`, `tool_dependencies`, `intent_parameters`, `runtimes` | missing | missing | missing | described | | |
| views `v_user_tools`, `v_developer_tools` | missing | missing | missing | contradicting | DataDesign: `v_developer_tools` filters `User`, `Maintenance`; live: `User`, `Developer` | CRP-428 |
| view for `Maintenance` (DataDesign 4.3) | - | - | - | contradicting | documented, not in the database | CRP-428 |
| `standard_displays` | - | - | - | - | Part 3 scope | CRP-424 |

## Code

| Unit | Implementation | Architecture | Requirements | Finding | Follow-up |
|:--|:--|:--|:--|:--|:--|
| `tools/Update-ToolCatalog.ps1` | partial (3.7: admin trampolines only) | missing | missing | discovery, short names, admin level of a new tool (3 when a heuristic finds admin code, else 0), legacy mapping true -> 3 / false -> 1, trampoline templates per type, catalog write: not described | |
| `modules/LcmToolCatalog.psm1` | missing | missing | missing | store read/write (`Get-` / `Save-LcmToolStoreDocument`), `Update-LcmToolIntentCall` | |
| `modules/LcmToolScanLocations.psm1` | described (3.6) | missing | missing | | |
| `modules/LcmRuntimeAtoms.psm1` | missing | missing | missing | registered interpreter lookup (table `runtimes`) | |
| `tools/Sync-LcmToolCatalogDb.ps1`, `tools/sync_tool_catalog_db.py` | partial (3.11) | missing | missing | import / sync / export / record-call actions not described | |
| `tools/lcm_atom_calls.py` | described (3.11) | missing | missing | | |
| `tools/Create-LcmTool.ps1` | missing | missing | missing | itself at admin level 3 (scaffolding needs no elevation) | review list CRP-427 |
| `tools/Sync-ToolSymlinks.ps1` | missing | missing | missing | | |
| `tools/Show-ToolsExplorer.ps1`, `assets/lcm-tool-explorer.js` | partial (one line, 3.6) | missing | missing | audience filter: `Internal` derived from audience / category / group / domain starting with `intern`, Int. button suppresses such items; `Dev` = `Developer` | deviation CRP-428 |
| `tools/Show-ToolIntents.ps1` | partial (3.11) | missing | missing | | |
| `tools/Show-Atoms.py` | described (3.11) | missing | missing | | |
| `tools/Show-ToolIndex.ps1` | missing | missing | missing | | |
| `DoT/*.cmd` (generated trampolines) | partial (3.7: admin branch only) | missing | missing | plain template per type not described | |
| `DoT/*.cmd` of level-3 tools (101) | described (3.7) | missing | missing | every level-3 tool elevates when started non-elevated; 86 tools, many without admin need | deviation CRP-427 |
| `tools/Export-LcmElevationPolicy.py`, `data/tools/elevation_policy.json` | partial (3.7: one sentence) | missing | missing | export rule (elevated atom = intent elevated and owner level 3), `tools` levels, `allowed_atoms`, `violations` (11 open) not described | CRP-427 |
| `src/do/elevation.go` `verifyLegalElevation` | missing | missing | missing | fast path elevates any authenticated single command naming one elevated atom, without the caller's level and without the user's admin state; slow path (several atoms, missing switch, `-elevated` without atom) identifies the caller tool and applies the level table | deviation CRP-427 |
| `src/do/elevation.go` `callerDecision` | missing | missing | missing | level 3 any atom, level 2 listed atoms, 0 / 1 none | CRP-427 |
| `src/do/elevation.go` `elevationRefusal` | described (3.7) | missing | partial (REQ-WINV-016) | | |
| `src/do/callerid.go` | partial (3.6 one line) | missing | missing | | |
| `src/do/auth.go` | partial (3.6 one line) | missing | missing | Security document describes the key | |
| `src/do/intentcalls.go` | missing | missing | missing | call statistics into `tool_intents` (CRP-410) | |
| `src/do/route.go`, `src/do/client.go` | described (3.7) | missing | missing | | |
| `src/do/winutil.go` | described (3.6, 3.7) | missing | missing | | |
| `modules/LcmDoClient.psm1` | partial (3.6 one line) | missing | missing | | |

## Summary

- Architecture and Requirements contain no description of the tool catalog or the elevation decision; Implementation
  has change notes per CRP (3.7, 3.11) but no description of the mechanism as a whole.
- DataDesign-Tools contradicts the live database in the columns `admin` and `audience` and in the audience views.
- Deviations: 7 entries to CRP-427 (elevation model), 4 entries to CRP-428 (audience model).
