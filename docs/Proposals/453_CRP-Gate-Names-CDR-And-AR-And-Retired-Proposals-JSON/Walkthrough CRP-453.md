# Walkthrough: CRP-453 - Gate Names CDR And AR And Retired Proposals JSON

Date: 2026-12-26 16:01:11

## Path Taken

- Rename by script over the tracked texts; readiness check numbers were excluded by pattern.
- Names decided by Claude: AR-A and AR-B for the former Gate 2A and 2B; the operator then renamed AR-B to AR-BC and required it where a flow stops (second pass, 26 changes).
- The first pass spoiled one paragraph of the Use Case Overview (the line defining the names); repaired by hand.
- `proposals.json` was already gone from the live store (CRP-358); only rule and document texts changed.
- The RULE-AUTH-001 dot-folder sentence (former workplan decision D-48) rode with this item.

## Not Verified / Left

- DROPPED (operator 2026-12-26 00:00:00): `tools/Fix-Documentation.ps1` still builds a path to `data/proposals/proposals.json`; not changed.
- Generated rule exports still show the old names until the next PUBLISH rebuilds them.
