# App: 3 - Review Tables Requirements

Module: docs/App#3-ReviewTables/Requirements.md  
Purpose: Binding contract of review tables and their stepper.  
Path: LCM_Inventory/docs/App#3-ReviewTables/Requirements.md  
Authors: Rolf, Claude  
Version: 11.0.1  
Status: Authoritative  
Date: 2027-01-01 09:48:32

---

Authors of tables and users of the stepper rely on these statements. Each has a test (see Implementation).

## Table contract

- **REQ-RT-001 (table)**: a review table is the first Markdown table of a file whose header has a column `Decision`; its
  rows are those whose first column is a number. `Sugg.` (the suggested letter) and `Choices` are optional.
- **REQ-RT-002 (choices)**: without own choices a row takes D do, T you test or act, C own item, K keep open, X drop.
  Own choices are written `**Y** text - **P** text`, in the row's `Choices` or, for the whole table, in a line that
  starts with `Dispositions:`.
- **REQ-RT-003 (answers)**: `y` takes the suggestion; `yes` picks a choice Y; a letter may name a row or a range
  (`k 5-9`) and carry a note (`d 3 text`); `w` marks a row waiting on a test; a letter that is no choice is refused.
- **REQ-RT-004 (file)**: the file is read again for every step, so it may be edited meanwhile; line endings are kept.
- **REQ-RT-005 (close)**: closing is refused while a row is undecided; before it, what is handed over is shown and
  rows that delete or remove are marked; a `Closed by the operator:` line records it. Nothing is carried out.

## Calls

- **REQ-RT-006 (entry)**: stepping happens in the chat: `step <ID>`; the AI shows one row and records the operator's
  answer with the tool. The ShowCM action "Review table" shows the newest table of the item's folder and puts that
  command on the clipboard (operator 2026-12-31: no terminal dialog).
- **REQ-RT-007 (see before deciding)**: starting opens the table and the documents of the item of the first undecided row;
  each new row opens its item's documents; the AI says what the item is and what each letter does (operator 2026-12-31).
- **REQ-RT-008 (windows)**: moving to the next row closes the preview window of the decided row's item; closing the
  table closes its window too (operator 2026-12-31).
- **REQ-RT-009 (do at once)**: `do <item>` decides that item's row D, keeps its window, and the item is worked at once;
  stepping continues with `next` after it is completed (operator 2026-12-31).
- **REQ-RT-011 (reference tables, CRP-529)**: a row with a `File` column opens that file; closing also hands over the
  reference decisions (update, archive, leave).
- **REQ-RT-012 (item states, CRP-529)**: a shown row and the list name each item's ledger state; a `State` column of the
  table is brought up to date at every step (operator 2027-01-01, RULE-LCM-037).
- **REQ-RT-013 (open points, CRP-536)**: completing an item adds each open point of its closing as an undecided row to
  the running table, once.
- **REQ-RT-014 (page filters and repositories, CRP-537)**: the page offers all (default), open, unfinished work, undecided,
  all, drop-downs in the State and Decision headings, and names the affected repositories of an item where known.
- **REQ-RT-015 (Implement, CRP-537)**: Implement carries out the D and X decisions of the rows shown; D rows need a
  listening AI, else nothing changes. The table closes itself when nothing is left, and MUST NOT close while a row is
  undecided, not carried out, or kept without an item.
- **REQ-RT-016 (line choices, CRP-537)**: the column Line holds the marks P (publish), H (hide) and B (bypass), each on or off by
  itself, and they MUST leave the decision unchanged; Publish clears every P or, with none set, marks all lines not
  hidden or bypassed; Bypass all sets B; Reset clears H and B. A hidden line is not shown and MUST NOT be processed; the
  header count of hidden lines clears H on all of them. The page opens showing all
  lines except hidden ones.
- **REQ-RT-018 (Reset)**: Reset MUST leave every line visible: it clears H and B and all filters and sets Show to all.
- **REQ-RT-019 (work lists and tabs)**: on a row about a file, Implement archives X (unless code or a system entry names it) and settles K, writing done;
  a row that is not complete is visible under open; each table has its own browser tab.
- **REQ-RT-024 (Unarchive, CRP-516)**: a row reading "done: archived" MUST offer Unarchive, which puts the script, its launchers, its catalog entry and its documentation row back.
- **REQ-RT-020 (self-reload)**: an open page MUST take over a rebuilt page by itself, keeping the view.
- **REQ-RT-021 (next step on a row)**: a row whose open item has its own table MUST say what it waits for and link there.
- **REQ-RT-022 (look closer)**: choosing "look closer" MUST ask the AI at once and show its answer on the row.
- **REQ-RT-023 (Hide undecided)**: it MUST set H on every line without a decision, and those lines MUST still block Close.
- **REQ-RT-017 (documents in view)**: Documents on the page MUST bring the preview window to the front, else say so.
- **REQ-RT-010 (done work)**: a row decided D whose item is completed reads `done: completed <date>` at the next step
  and is not handed over again at close.
