# Specification: CRP-428

Module: docs/Proposals/428_CRP-Tool-Explorer-audience-model-Internal-as-a-stored/Specification CRP-428.md  
Purpose: Tool Explorer audience model: Internal as a stored audience value  
Path: LCM_Inventory/docs/Proposals/428_CRP-Tool-Explorer-audience-model-Internal-as-a-stored/Specification CRP-428.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-30 19:11:35

```yaml
CRP-ID: CRP-428
Title: Tool Explorer audience model: Internal as a stored audience value
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 15:09:46
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 8
App-ID: None
```

---

## 1. Executive Summary & Intent
Follow-up of CRP-422 part 1 (deviation found 2026-12-22 00:00:00). Current behaviour: tools.audience holds only User / Developer; the Internal dropdown selection is derived in assets/lcm-tool-explorer.js from audience, category, group or domain starting with "intern" plus the Int. button (3 tools match). Operator 2026-12-22: LCM-internal CM machinery (e.g. Get-LcmRuntime, lcm_*.py) is Internal, its privileges LCM-defined; Developer mainly belongs to SystemConfiguration. Target: one audience column with All / Internal / User / Developer semantics and reassigned tools; decided after CRP-422 part 1 is documented. (DONE: decided and implemented)
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Contract accepted by the operator 2026-12-30 (choice A, audience only). Every tool has one stored audience, `Internal`, `User` or `Developer`; the Tool Explorer filters on that column only, without deriving `Internal` from name prefixes, and without the `Int.` button.

### Invariants and Exit Criteria
- Stored values survive a catalog update; views and `docs/DataDesign-Tools.md` match them.
- The operator has checked the assignment rules.

### Explicit Non-Goals
- The Tool Explorer actions that are not implemented, per-browser staging and the broken `Show-ToolIndex` call: CRP-504.

## 3. Open Items

Items 8, 10 and 11 are carried to CRP-504 (2026-12-30); 5, 7 and 9 were moved to BUG-429 before.

Deviations found by CRP-422 Part 1 (inventory `LCM_Inventory/data/analysis/CRP-422/Part1-Inventory-R001.md`); documented there as current behaviour:

1. [DONE] `tools.audience` holds only `User` / `Developer`; DataDesign-Tools documents `User` / `Maintenance` / `Internal`.
2. [DONE] The Tool Explorer `Internal` selection is derived in `assets/lcm-tool-explorer.js` from audience, category, group or domain starting with `intern`; the Int. button suppresses such items.
3. [DONE] `tools.role` holds `Internal` for 3 tools; `tool_intents` carries its own `audience` and `role` per intent.
4. [DONE] Views: `v_developer_tools` filters `User`, `Developer` (DataDesign: `User`, `Maintenance`); the documented `Maintenance` view does not exist.
5. [DONE (BUG-429)] Registered as BUG-429 (operator 2026-12-22 00:00:00). Tool Explorer edits are not saved: cell edits and "Set" (finalize) post to `/sync_json`, a route of the retired PowerShell daemon only; the DO daemon answers every unknown route with its status reply (HTTP 200, `handleStatusOrPing`), the page swallows errors (`.catch(() => {})`), so the edit lives only in the browser `localStorage` (`lcm_tools_overrides`) and never reaches `tools.db` or `config/tool_catalog_overrides.json` (last written 2026-12-19 00:00:00). The same applies to `/rename`, `/archive`, `/cleanup`, `/query_cleanup`, `/delete_short_name`, `/add_explorer_option`. The page reports success.
6. [carried to CRP-504] Catalog build precedence (`tools/Update-ToolCatalog.ps1`): the stored `tools.db` row is overridden by the code dictionary `$metadataOverrides` inside the script (29 `Admin`, 67 `Audience` entries), which is overridden by `config/tool_catalog_overrides.json`; a tool without a declared level gets 3 from a text heuristic (patterns such as `Administrator`, `HKLM:`, `icacls`, role Invariants / Repair, a fixed name list) else 0; a repository whose `AGENTS.md` says `Elevation: Administrator` forces 3 (unless 2). A value stored in `tools.db` is therefore replaced at the next catalog sync wherever a higher source names it. Applies to `Audience`, `Role`, `Category` and the other columns as well.
7. Moved to BUG-429 (operator 2026-12-22 00:00:00). Run dialog shows a dispatch command naming the retired `tools/internal/Invoke-InteractiveDesktop.ps1` (`getDispatcherCommand`), while the run posts `/api/action` with another command: the shown command is not what runs.
8. [carried to CRP-504] `tools/Show-ToolIndex.ps1` 10.8.0 runs the file `tools/Show-Tools.ps1` (`& pwsh -File $PSScriptRoot\Show-Tools.ps1`), which does not exist as a file; `Show-Tools` / `ShowTools` exists as an alias name of `Show-ToolsExplorer.ps1` (trampoline `ShowTools.cmd`, intent `showtools`), so the call must name `Show-ToolsExplorer.ps1`. Operator 2026-12-22: the tool is internal (not for the operator), but its audience is `Developer` (code dictionary of `Update-ToolCatalog.ps1`).
9. Moved to BUG-429 (operator 2026-12-22 00:00:00). The header of `tools/Show-ToolsExplorer.ps1` still describes dispatch through `Invoke-InteractiveDesktop` "elevated based on Admin column"; the page never asks for elevation.
10. [carried to CRP-504] Staging is per browser (operator 2026-12-22 00:00:00, found with BUG-429): staged Tool Explorer edits live in the browser `localStorage` (`lcm_tools_overrides`, origin `127.0.0.1:9876`), so an edit staged in one browser or profile is invisible in another and a Set there cannot save it; a server-side staging area would remove this.
11. [carried to CRP-504] The Tool Explorer offers Rename, Archive, Cleanup, Delete short name and Add option, which the DO daemon does not implement (since BUG-429 they answer 501 and the page reports it; before, they reported false success). Decide per action: implement in the DO daemon (through governed tools, non-elevated) or remove it from the page (operator 2026-12-22 00:00:00, BUG-429 non-goal follow-up).
12. [DONE] Rarely used maintenance tools stay out of the operator's default Tool Explorer view (operator 2026-12-22 00:00:00, CRP-434 review): `RepairNodeNpm`, `InstallMermaidCli`, `RepairExternalToolPaths` (SystemConfiguration, today audience Developer, category Machine Setup) are to be treated as Internal; their trampolines stay (they are needed again after tool upgrades and on a new machine).
