---
CRP-ID: CRP-117
column_name: details
title: "Single Authoritative Tool Catalog Architecture (Single Source of Truth)"
---
Consolidates tool metadata management into a single authoritative tool_catalog.json file. Deprecates the hardcoded $metadataOverrides dictionary in Update-ToolCatalog.ps1, retires tool_catalog_overrides.json, and eliminates on-the-fly daemon regex parsing of 191 .cmd trampoline files.
