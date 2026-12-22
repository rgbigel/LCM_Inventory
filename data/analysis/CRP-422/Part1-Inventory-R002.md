# CRP-422 Part 1 Inventory R002: Elevation And Tool Catalog

Module: data/analysis/CRP-422/Part1-Inventory-R002.md  
Purpose: Rerun of the Part 1 inventory (CRP-422 T4, Plan step 5) after the documentation steps 1-4; every entry of R001 with its new status.  
Path: LCM_Inventory/data/analysis/CRP-422/Part1-Inventory-R002.md  
Authors: Rolf, Claude  
Version: 10.8.0  
Status: Evidence (run R002, immutable)  
Date: 2026-12-22 14:52:00

---

## Provenance

- Scope and method as R001 (`Part1-Inventory-R001.md`); documents read after the steps 1-4: Implementation 10.8.24
  (section 3.19, sections 3.6 / 3.7 / 3.11 kept), Architecture 10.8.9 (section 7), Requirements 10.8.16
  (REQ-WINV-019, section 1 items 3 / 4), DataDesign-Tools 10.8.13; security document read for contradictions only.
- Mention counts rerun (same unit list); Mermaid blocks of Architecture (8) and Requirements (2) rendered with `mmdc`
  12.2.0 (all exit 0).
- Level of description: Implementation per code unit; Architecture and Requirements per mechanism (catalog build,
  trampoline launch, DO elevation decision), not per unit.

## Data

| Unit | R001 | R002 | Where | Follow-up |
|:--|:--|:--|:--|:--|
| `tools.admin` | contradicting | described (deviation marked) | DataDesign 2.1, Impl 3.19.1, Req WINV-019 | CRP-427 |
| `tools.audience` | contradicting | described (deviation marked) | DataDesign 2.1, Impl 3.19.1, 3.19.7 | CRP-428 |
| `tools.role`, `domain` | missing | described | DataDesign 2.1, Impl 3.19.1 | CRP-428 |
| `tools.intent_elevated` | missing | described (deviation marked) | DataDesign 2.1, Impl 3.19.1 | CRP-427 |
| `tools` other columns, DDL | contradicting | described (live DDL, status line) | DataDesign 2.1 | - |
| `tool_intents` | partial | described (live DDL) | DataDesign 2.1.1, Impl 3.19.1 / 3.19.2 | CRP-428 (copied columns) |
| `_lcm_tools_db_metadata` | - | described | DataDesign 2.1.2 | - |
| `atoms`, `v_atoms`, `atom_calls` | partial / described | described | DataDesign 2.4, 4.5, Impl 3.11 / 3.19.1 | - |
| `atom_permissions`, `tool_atom_permissions` | missing | described (deviation marked) | DataDesign 2.4, Impl 3.19.1 | CRP-427 |
| `tool_aliases`, `tool_parameters`, `tool_dependencies`, `intent_parameters`, `runtimes` | missing (Impl) | described | Impl 3.19.1, DataDesign 2.2 / 2.3 | - |
| views `v_user_tools`, `v_developer_tools`, `v_tool_intents_summary` | contradicting / missing | described (live) | DataDesign 4.1, 4.2, 4.4 | CRP-428 |
| view `v_maintenance_tools` | contradicting | marked not present | DataDesign 4.3 | CRP-428 item 4 |
| indexes | partial | described (live list) | DataDesign 3 | - |

## Code

| Unit | R001 (Impl) | R002 | Where | Follow-up |
|:--|:--|:--|:--|:--|
| `tools/Update-ToolCatalog.ps1` | partial | described (9 steps, precedence, policy export) | Impl 3.19.2, Arch 7.1 | CRP-427 / CRP-428 (precedence) |
| `modules/LcmToolCatalog.psm1` | missing | described | Impl 3.19.3 | - |
| `modules/LcmToolScanLocations.psm1` | described | described | Impl 3.6, 3.19.2 | - |
| `modules/LcmRuntimeAtoms.psm1` | missing | described | Impl 3.19.3 | - |
| `tools/Sync-LcmToolCatalogDb.ps1`, `tools/sync_tool_catalog_db.py` | partial | described (actions) | Impl 3.19.3, DataDesign 5 | - |
| `tools/lcm_atom_calls.py` | described | described | Impl 3.11 | - |
| `tools/Create-LcmTool.ps1` | missing | described | Impl 3.19.2 (writers) | CRP-427 (level-3 review) |
| `tools/Sync-ToolSymlinks.ps1` | missing | described | Impl 3.19.2 (writers) | - |
| `tools/Show-ToolsExplorer.ps1`, `assets/lcm-tool-explorer.js` | partial | described (filters, run, edits, help) | Impl 3.19.7, Arch 7.1 | CRP-428 (items 1-6, 8, 10, 11) |
| `tools/Show-ToolIntents.ps1`, `tools/Show-Atoms.py` | partial / described | described | Impl 3.11, 3.19.7 | - |
| `tools/Show-ToolIndex.ps1` | missing | described (broken call marked) | Impl 3.19.7 | CRP-428 item 8 |
| `DoT/*.cmd` | partial | described (templates, elevation branch) | Impl 3.19.4, 3.7, Arch 7.2 | CRP-427 |
| `tools/Export-LcmElevationPolicy.py`, `elevation_policy.json` | partial | described (rules, output, violations, run by the build) | Impl 3.19.5 | - (BUG-429 closed CRP-427 item 9) |
| `src/do/elevation.go` `verifyLegalElevation`, `callerDecision` | missing | described (deviation marked) | Impl 3.19.6, Arch 7.3, Req WINV-019 | CRP-427 |
| `src/do/elevation.go` `elevationRefusal`, `route.go`, `client.go` | described | described | Impl 3.7 | - |
| `src/do/callerid.go`, `auth.go` | partial | described (slow path, key, shim renewal) | Impl 3.19.6 | - |
| `src/do/intentcalls.go` | missing | described | Impl 3.19.2 (writers) | - |
| `src/do/legacy_routes.go` | - | described (`/sync_json`, 501 routes) | Impl 3.6, 3.19.2 | CRP-431 (name) |
| `src/do/winutil.go`, `modules/LcmDoClient.psm1` | described / partial | described | Impl 3.6, 3.7, 3.19.6 | - |

## Result

- No entry is left `missing` or `contradicting`; every deviation names its follow-up (CRP-427, CRP-428, CRP-431) or the
  BUG that closed it (BUG-429, BUG-433).
- The security document (`Implementation of Security in LCM.md`, sections 1-2) agrees with the code; it states the
  elevation decision in short form (elevated atom of an admin tool) without the slow path; the full decision is
  Implementation 3.19.6.
