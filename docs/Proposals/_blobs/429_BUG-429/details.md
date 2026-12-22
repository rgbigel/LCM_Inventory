---
CRP-ID: BUG-429
column_name: details
title: "BUG: Tool Explorer edits are not saved (writes go to retired daemon routes)"
---
Operator 2026-12-22: register the Tool Explorer save defect as a new BUG (found by CRP-422 Part 1, formerly CRP-428 open item 5).
Defect: Tool Explorer cell edits (Admin, Audience, ...) and "Set" (finalize) post to /sync_json, a route of the retired PowerShell daemon (tools/LcmDesktopDaemon.ps1) only; the DO daemon (src/do/daemon.go) answers every unknown route with its status reply (HTTP 200, handleStatusOrPing on "/"), and assets/lcm-tool-explorer.js swallows errors (.catch(() => {})), so an edit lives only in the browser localStorage (lcm_tools_overrides) and never reaches tools.db or config/tool_catalog_overrides.json (last written 2026-12-19); the page reports success. Same for /rename, /archive, /cleanup, /query_cleanup, /delete_short_name, /add_explorer_option.
Target: every Tool Explorer write reaches its store or fails visibly; no write reports success without a confirmed store write.
Related: CRP-428 (transparent Tool Explorer), CRP-427 (catalog build precedence may replace a stored value at the next sync).
