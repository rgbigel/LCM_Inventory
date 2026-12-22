# Implementation Plan: CRP-422 - Documentation of all LCM_* repositories consistent with the current code

Date: 2026-12-22 12:03:54

Part 1 (CRP-422): `LCM_Inventory` elevation and tool catalog. Input: inventory `LCM_Inventory/data/analysis/CRP-422/Part1-Inventory-R001.md`.

| Step | File | Change |
|:--:|:--|:--|
| 1 | `docs/Implementation.md` | new section "Tool Catalog And Elevation" describing the whole mechanism: `tools.db` columns and their meaning, writers (`Update-ToolCatalog.ps1`, `sync_tool_catalog_db.py`, `LcmToolCatalog.psm1`, `Create-LcmTool.ps1`, `Sync-ToolSymlinks.ps1`), trampoline templates, elevation policy export, DO decision (fast path, slow path, caller table, refusal), readers (Tool Explorer filters, ShowToolIntents, ShowAtoms, ShowToolIndex), call statistics; sections 3.7 / 3.11 kept and referenced; deviations marked "current behaviour, under review (CRP-427 / CRP-428)" |
| 2 | `docs/DataDesign-Tools.md` | `tools` DDL and column meanings corrected to the live database (`admin` levels, `audience` values, `role`, `domain`, `intent_elevated`); views corrected; the non-existing `Maintenance` view marked as not present; deviations linked |
| 3 | `docs/Architecture.md` | catalog and elevation topology: one left-to-right chart per mechanism (catalog build, trampoline launch, DO elevation decision), printable in landscape |
| 4 | `docs/Requirements.md` | the normative statements the current code implements (with the deviations marked under review), no new requirement invented |
| 5 | inventory R002 | rerun of the inventory: no entry left `missing` or `contradicting` |
| 6 | Gate 2 | `lcm_doc_check.py audit` for `LCM_Inventory` (findings listed), Markdown structure check, BCR, `COMPLETE` |
