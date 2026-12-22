# Implementation Plan: BUG-429 - Tool Explorer edits are not saved (writes go to retired daemon routes)

Date: 2026-12-22 12:44:38

| File | Change |
|:--|:--|
| `src/do/legacy_routes.go` 10.2.12 | `handleSyncOverrides` (`validateOverrides`, `mergeOverrides`, `writeOverridesFile`, catalog build through `runGovernedTool`), `handleRetiredToolRoute` (501), `retiredToolRoutes` |
| `src/do/daemon.go` 10.2.20 | routes `/sync_json`, `/sync_overrides`, retired routes registered |
| `src/do/legacy_routes_test.go` 10.2.12 | validation, merge, file write, refused requests, 501 routes |
| `assets/lcm-tool-explorer.js` 10.8.2 | edits staged; `saveOverridesToStore` as the only store write (Set / Set all); Revert local; unsaved browser edits shown as unsaved; add-option failure reported |
| `DoT/do.exe` | rebuilt and redeployed (logon task) |
| `tools/Update-ToolCatalog.ps1` 10.8.18 | step 6.6: elevation policy export at the end of the build (isolated store honoured); failure fails the build |
| `modules/LcmToolCatalog.psm1` 10.8.11, `assets/lcm-tool-explorer.js` | details dialog: the command the DO runs (`getDispatcherCommand` = `buildToolCommandFromParams`) |
| `tools/Show-ToolsExplorer.ps1` 10.8.3 | header: current dispatch, staged edits, admin level words |
| `docs/Implementation.md` | 3.6 (`legacy_routes.go`), 3.19.2 (writer table, export), 3.19.5, 3.19.7 |
