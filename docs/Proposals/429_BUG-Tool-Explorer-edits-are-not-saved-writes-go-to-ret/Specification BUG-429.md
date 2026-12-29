# Specification: BUG-429

Module: docs/Proposals/429_BUG-Tool-Explorer-edits-are-not-saved-writes-go-to-ret/Specification BUG-429.md  
Purpose: BUG: Tool Explorer edits are not saved (writes go to retired daemon routes)  
Path: LCM_Inventory/docs/Proposals/429_BUG-Tool-Explorer-edits-are-not-saved-writes-go-to-ret/Specification BUG-429.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 12:56:31

```yaml
CRP-ID: BUG-429
Title: BUG: Tool Explorer edits are not saved (writes go to retired daemon routes)
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 12:26:02
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22: register the Tool Explorer save defect as a new BUG (found by CRP-422 Part 1, formerly CRP-428 open item 5).
Defect: Tool Explorer cell edits (Admin, Audience, ...) and "Set" (finalize) post to /sync_json, a route of the retired PowerShell daemon (tools/LcmDesktopDaemon.ps1) only; the DO daemon (src/do/daemon.go) answers every unknown route with its status reply (HTTP 200, handleStatusOrPing on "/"), and assets/lcm-tool-explorer.js swallows errors (.catch(() => {})), so an edit lives only in the browser localStorage (lcm_tools_overrides) and never reaches tools.db or config/tool_catalog_overrides.json (last written 2026-12-19 00:00:00); the page reports success. Same for /rename, /archive, /cleanup, /query_cleanup, /delete_short_name, /add_explorer_option.
Target: every Tool Explorer write reaches its store or fails visibly; no write reports success without a confirmed store write.
Related: CRP-428 (transparent Tool Explorer), CRP-427 (catalog build precedence may replace a stored value at the next sync).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract

### Target State

- A Tool Explorer edit (cell, bulk, NoExit) is staged in the browser and blocks the tool until Set or Revert; Set (one
  tool or all) writes the staged fields to the store and reports success only when the store write is confirmed.
- Store write (DO daemon `POST /sync_json`, `/sync_overrides`): the fields are merged into
  `config/tool_catalog_overrides.json` (the catalog source that wins over the stored row, Implementation 3.19.2), then
  the catalog build writes `tools.db` and the trampolines; status OK only when both succeeded, else an error with its
  reason.
- The Tool Explorer routes the DO daemon does not implement (`/rename`, `/archive`, `/cleanup`, `/query_cleanup`,
  `/delete_short_name`, `/add_explorer_option`) answer an explicit error (501), never the status reply.
- The page never shows a browser-held value as a catalog value: edits left in the browser by the broken save are
  shown as unsaved (blocked) until Set or Revert (operator wording 2026-12-22 00:00:00).
- Operator 2026-12-22 00:00:00, moved into this BUG: (1) every catalog build ends with the elevation policy export, a failed
  export fails the build (from CRP-427 item 9); (2) the Tool Explorer details dialog shows the command the run posts to
  the DO daemon (from CRP-428 item 7); (3) the header of `tools/Show-ToolsExplorer.ps1` describes the current dispatch
  and the staged edits (from CRP-428 item 9).

### Invariants and Exit Criteria

- Allowed fields only (ShortName, Aliases, Audience, Role, Category, Description, Example, Group, Domain, Subsystem,
  NoExit, Admin as level 0..3); an invalid request changes nothing.
- Entries and fields of the overrides file that an edit does not name stay unchanged.
- The catalog build runs non-elevated (explorer token).
- `gofmt`, `go vet`, `go test` clean; `node --check` of the page; live probes against the redeployed daemon.

### Explicit Non-Goals

- No implementation of rename, archive, cleanup, delete or add-option in the DO daemon.
- No change of the catalog build precedence (CRP-427, CRP-428) or of the admin levels.
- No change of the export rules of `Export-LcmElevationPolicy.py`; `Show-ToolIndex.ps1` stays with CRP-428 item 8.
