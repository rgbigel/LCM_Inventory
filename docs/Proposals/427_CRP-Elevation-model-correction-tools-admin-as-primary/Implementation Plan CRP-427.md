# Implementation Plan: CRP-427 - Elevation model correction: tools.admin as primary eligibility, atom check secondary

Date: 2026-12-22 12:01:49

Implemented 2026-12-25 00:00:00; deviations and results: Walkthrough.

## Planned Changes

Accepted inputs: Gate 0 contract (Specification section 2) and `Level3_Tool_Review.md` (operator 2026-12-25 16:47:11).
Data and code switch together (one deploy). Database backup taken: `scratch/db-backups/crp427-gate0-tools-*.sql`.

| # | Place | Change |
|--:|:--|:--|
| 1 | new `tools/convert_crp427_admin.py` | dry run by default; reads the accepted review table and levels 0/1/2; sets `tools.admin` 0/1; fills the permission list (own elevated atoms plus recorded calls; level 2 keeps its list) |
| 2 | `tool_atom_permissions` / `atom_permissions` | keep one (by path and intent key, survives catalog rebuilds); the other is emptied after its users are moved |
| 3 | `tools/Export-LcmElevationPolicy.py` | yes/no and list per tool; no level words; consistency check: zero elevated calls without permission |
| 4 | `src/do/elevation.go`, `callerid.go` | one decision: tool is yes AND atom in its list AND user is admin; a catalogued caller on the process chain must list the atom (also on the former fast path; replaces CRP-343 decision B); without a catalogued caller the atom must be the tool's own. `go test` for every grant / deny case; deploy with `build_do.py --deploy` |
| 5 | `tools/Update-ToolCatalog.ps1`, `tools/sync_tool_catalog_db.py` | a value in `tools.db` is kept; heuristic and code overrides no longer overwrite it; new tools start as no; the sync regenerates the policy |
| 6 | `assets/lcm-tool-explorer.js`, `modules/LcmToolCatalog.psm1`, `tools/Show-Atoms.py`, `tools/Show-ToolIntents.ps1` | yes/no instead of the four words |
| 7 | rules RULE-ELEV-001 / 003 / 006 / 007 and the RULE-AUTH-002 items | state the model |
| 8 | `docs/Requirements.md`, `docs/Implementation.md`; tests; Walkthrough | document; live test: one permitted tool elevates, one unlisted call is refused |

Before 4 is deployed, the current `do.exe` is copied to `scratch/do-build/do-before-crp427.exe` for rollback.

