# Walkthrough: BUG-429 - Tool Explorer edits are not saved (writes go to retired daemon routes)

Date: 2026-12-22 12:45:35

## Mechanical Tests

| Check | Result |
|:--|:--|
| `gofmt -l .` (src/do) | no file listed |
| `go vet ./...` | clean |
| `go test ./...` | `ok lcm/do` (new: TestValidateOverrides, TestMergeOverridesKeepsOtherEntriesAndFields, TestWriteOverridesFile, TestSyncOverridesRefusesWithoutChange, TestRetiredToolRoutesAnswer501) |
| `go build` | exit 0 |
| `node --check assets/lcm-tool-explorer.js` | exit 0 |

## Deployment

`Stop-ScheduledTask LCM_DesktopDaemon_rgbig` -> `DoT/do.exe` replaced -> `Start-ScheduledTask` -> `/status`: ONLINE,
version 10.2.20.

## Live Probes (2026-12-22 00:00:00, key header, live daemon)

| Request | Answer |
|:--|:--|
| `POST /sync_json` `Show-Atoms.py` Admin 7 | 400, "Admin must be a level 0..3; nothing was changed" |
| `POST /sync_json` field RelativePath | 400, "field RelativePath cannot be edited; nothing was changed" |
| `POST /archive` | 501, "/archive is not available in the DO daemon (BUG-429); nothing was changed" |
| `POST /sync_json` `Show-Atoms.py` Admin 1 (value already stored) | 200 OK after 10.3 s (catalog build); overrides file semantically unchanged (0 differences, keys now sorted), `tools.db` rewritten |

## Scope Extension (operator 2026-12-22: policy export, details dialog, header)

| Check | Result |
|:--|:--|
| Impact before enabling the export: fresh export to a scratch file vs. live policy | same 85 elevated atoms, same tool levels, same permission lists |
| Parser `ParseFile`: `Update-ToolCatalog.ps1`, `Show-ToolsExplorer.ps1`, `LcmToolCatalog.psm1` | 0 errors each |
| `node --check assets/lcm-tool-explorer.js` | exit 0 |
| Markdown tables of Implementation 3.19 | 0 mismatches |
| Live `POST /sync_json` (Show-Atoms.py Admin 1, already stored) | 200 OK after 9.0 s; `elevation_policy.json` rewritten by the build (generated_at 2026-12-22 12:44:56), content equal to the pre-check export |
| Pester: ToolExplorerVersion, ToolIntentMetrics, ToolPermissionLevels, LcmDisplayVersion, InvokeLcmDisplayRender | 22 passed, 0 failed |

## Operator Live Test (Gate 2)

1. Tool Explorer: change one value (e.g. Category of a harmless tool), Set: toast "Saved ... to the tool store"; reload: the value is shown from `tools.db`; Revert of another staged edit leaves the store unchanged.
2. Tool Explorer: open the details dialog of a tool: "Command run by the DO daemon" shows the command a run posts.
3. Archive or Rename in the Tool Explorer: an error "not available in the DO daemon (BUG-429)" appears; nothing changes.