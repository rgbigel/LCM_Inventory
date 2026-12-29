# Walkthrough: CRP-473 - Requirements and architecture name tools that do not exist

Date: 2026-12-29 14:28:22

## Path taken

- Started with `do CRP-473`; the Specification had a placeholder Gate 0, the title and summary supplied the target.
- The drop decisions were made without the operator (see the Implementation Plan); they are open to correction at
  review.
- Besides the names marked "under review", names found missing by a file-name check of the five documents were
  treated the same way.
- The sandbox guard refused the first edit script because a date pattern in it read as a drive path; the pattern was
  rewritten. No other drive was accessed by the script.
- `bcr` not run (operator instruction).

## Open, not changed

- LCM-REQ-037 items 3 to 6 still describe the temporary review session folder (folder removal as consent), which
  `RULE-REV-001` does not know.
- LCM-REQ-SYS-004, LCM-REQ-020/021/031/033 and other statements not about a missing tool name were not checked.
- The version column of the LCM_AI tool table still says `10.0.0`.

## Test evidence (2026-12-29 00:00:00)

- `Test-GeneralReadiness.ps1`: LCM_AI, LCM_Inventory, LCM_Shared all "Readiness: OK"; the warnings are about files
  or headers this item did not change.
- Search of the five documents for the CRP-473 review markers: none left.

## Pull into live, 2026-12-29 17:09:29

- Pulled from the F: sandbox through J: (merge mode): 9 files; ledger set on live with do and verify.
- One clash on the header Date of LCM_Shared/docs/Requirements.md (time fill of BUG-480); solved by filling the sandbox base text the same way before the merge.
- The merge also took the sandbox GoodMorning timestamps of ACTIVE_SESSION.md; restored by hand.

