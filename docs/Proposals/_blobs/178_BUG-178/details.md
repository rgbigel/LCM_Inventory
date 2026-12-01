---
CRP-ID: BUG-178
column_name: details
title: "Tool Explorer Approved Verb Naming, Catalog Deduplication, Self-Tool Filtering, and Scrollbar Hardening"
---
Aligns Tool Explorer script to Show-ToolsExplorer.ps1 per RULE-PS-002 with ToolExplorer.cmd trampolines, purges obsolete duplicate catalog LCM_Inventory/tools/tool_catalog.json, adds self-tool exclusion filter in lcm-tool-explorer.js, closes missing tbody tag in LcmToolCatalog.psm1, and restores horizontal scrollbar with min-width 1560px and high-contrast thumb in LCMToolCatalog.css.
