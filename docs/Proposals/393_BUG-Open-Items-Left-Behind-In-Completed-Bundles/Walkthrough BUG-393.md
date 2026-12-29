# Walkthrough: BUG-393 - Open Items Left Behind In Completed Bundles

Module: docs/Proposals/393_BUG-Open-Items-Left-Behind-In-Completed-Bundles/Walkthrough BUG-393.md  
Purpose: Path taken and evidence for BUG-393.  
Path: LCM_Inventory/docs/Proposals/393_BUG-Open-Items-Left-Behind-In-Completed-Bundles/Walkthrough BUG-393.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-09 18:35:00

---

## 1. Tool (T2 sweep, T3 gate): `tools/lcm_open_items.py`

- `sweep` lists unpointed open items in the bundles of closed items; `check <ID>` is the gate for one item.
- Recognition (refined in three steps on the real bundles): entries below an "Open Item(s)" heading; lines starting
  with "Not done", "Follow-up", "Still open", "TODO", "Open item"; "can follow" outside double quotes.
- Passed on = explicit carry phrase (`-> carried into <ID>`, "carried ... <ID>", "moved to <ID>") or `DONE` /
  `DROPPED`. A bare ID mention is provenance ("Found in CRP-394"), not a pointer; first draft counted any ID and
  then only live IDs, both too weak or too fragile (a pointer must stay valid after its owner completes).
- Sweep result before the carry-over: 29 entries in 9 closed bundles (plus 10 work-list entries of the
  Specification with wording outside the patterns, judged by hand).

## 2. T1 / T2: dispositions (2026-12-09 00:00:00)

Decided by Claude under the operator's general acceptance of 2026-11-20 00:00:00 (carry or DONE with evidence); no DROP was
needed, so no operator decision was required.

| Disposition | Entries |
|:---|:---|
| DONE (evidence) | BUG-348 items 2, 5, 6 (Walkthrough items 2 and 5; `Test-MountedBaselineCurrency`); CRP-346 and BUG-347 (same follow-ups as BUG-348 items 6 and 2); BUG-365 commit note, `GEMINI.md` note, ACTIVE_CONTEXT line 68 (now LF); BUG-370 exit-2 decision (implemented); CRP-361 Gate 2 live tests, BUG-352 browser tests, CRP-354 button (accepted at Gate 2 and pushed) |
| -> CRP-358 | BUG-348 item 1 (routes through the governed tools) and live tests (push dry run, Maintenance button); CRP-361 T4 intent statistics and DO rollback copies; CRP-366 backup `tools-before-crp366.db`; BUG-375 statistics reset (operator decision) |
| -> CRP-387 | CRP-361 T1 (do.exe when touched); BUG-365 76 CRLF writers; CRP-366 bare launches; BUG-395 item 4 (`complete -Immediately` defect) |
| -> CRP-392 | CRP-332 catalog registration of the line-ending tool; CRP-345 8 external executables; BUG-395 item 3 (catalog registration) |
| -> CRP-253 | BUG-395 items 1 (restore gap) and 2 (onboarding of guard and hooks) |
| -> CRP-379 | CRP-366 Windows Store aliases; CRP-204 query index scenario; CRP-247 try / trap / switch analysis |
| -> CRP-390 | CRP-361 Notepad++ placement (operator choice); CRP-212 controls "Available in a later lifecycle-action release" (still in the Control Hub) |
| -> CRP-339 | BUG-364 lifecycle transition matrix (operator decision) |
| -> CRP-343 | CRP-361 admin level of `Set-LcmWindowZone.py` |
| -> CRP-371 | BUG-370 absolute hook path in `.claude/settings.json` |
| -> CRP-374 | CRP-366 inline Python `-c` in four PowerShell tools |
| -> CRP-382 | CRP-386 display page (B) (already carried 2026-12-01 00:00:00; pointer added) |

- Mechanics: `scratchpad/bug393/carry_open_items.py` (exact fragment check per line, nothing written unless all
  entries match): pointer or DONE marker appended to the source line in 20 closed bundles (no other change);
  section "Open Items Carried By BUG-393" appended to the Specification of each of the 10 owners (24 items).
- Sweep after: `[SUMMARY] 0 open item(s) without pointer in closed bundles.`

## 3. T3: completion gate

- `modules/ProposalManager.psm1` (10.2.16) `Move-LcmProposalLifecycleState`: the move to `verified` throws while
  `lcm_open_items.py check` exits 1 (exit 2 = not in the live ledger, e.g. a test store: not blocked).
- `tools/Complete-Review.ps1` (10.7.9): before any change, every open member is checked; `-Force` continues with a
  warning (same pattern as the CRP-386 live-review check).
- CRP-374 `verified` ground rule: item (e) "every open item is passed on" added.

## 4. Tests

- Syntax: `py_compile` and flake8 (E9,F63,F7,F82,F401,F541,F841) clean for `lcm_open_items.py`; `Parser::ParseFile`
  0 errors for `ProposalManager.psm1` and `Complete-Review.ps1`.
- Exit criterion (scratch ledger with one item, scratch bundle): an unpointed entry and a bare "Found in CRP-394"
  entry -> `check` exit 1 with both listed; after `-> carried into CRP-358` and `DONE` -> exit 0.
- BUG-393 itself: `check` exit 0 (its own problem description quotes the phrases and is not counted).
- Live proof of the gate: the first move of this item to `verified` was refused (10 entries of its own Walkthrough):
  the document title "... - Open Items Left Behind ..." counted as an "Open Items" heading. Fixed: a heading counts only
  when its name (after the numbering) begins with "Open Item(s)". Retest: BUG-393 exit 0, sweep 0, test item with
  "Open Items" in its title still refused for its real open entry (exit 1). The second move passed the gate.
