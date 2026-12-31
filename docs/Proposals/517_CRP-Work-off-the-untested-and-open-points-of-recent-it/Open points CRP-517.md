# Open points review: CRP-517

Module: docs/Proposals/517_CRP-Work-off-the-untested-and-open-points-of-recent-it/Open points CRP-517.md  
Purpose: One disposition per open point  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 17:37:44

---

Dispositions: **D** do it in this item (I do it) - **T** you test or act, result recorded here - **C** carry into its own item - **K** keep open, ask again - **X** drop.
Answer in chat: `y` (take the suggestion), a letter, or a range (`y 1-6`); or write in the Decision column.

| # | From | Open point | Suggestion | Sugg. | Decision |
|---:|---:|:---|:---|:---:|:---:|
| 1 | 510 | Registry entries, shortcuts, context menus of the old installers never fully checked | I search them and list findings | D | |
| 2 | 510 | NextBootTray not yet started from its repository | you check the tray after your next logon | T | |
| 3 | 510 | BackgroundModifier has no scheduled tasks on this PC | you decide whether it shall run; I run Setup.ps1 if so | K | |
| 4 | 510 | Old cmd files and runtime folders not deleted (3 files, 3 folders) | delete permanently | D | |
| 5 | 513 | Cohort completion never run, lists no commits | add the commit list and a test | D | |
| 6 | 515 | Tool Explorer page not opened in a browser (audience TestSupport) | you look at the page | T | |
| 7 | 428 | Tool Explorer page not checked in a browser | same look as row 6 | T | |
| 8 | 487 | Other tools not run after the logging change | I run the help call of each tool | D | |
| 9 | 492 | Ext volume never file-system checked, -Repair never ran | drop unless the volume matters to you | X | |
| 10 | 496 | Automatic start of the sandbox DO daemon never tried in a sandbox | test at the next sandbox use (CRP-512) | C | |
| 11 | 501 | -Undo never tested | I test it on a temporary junction | D | |
| 12 | 435 | Beyond Compare entry "IDE preview" not registered; Mermaid display unchecked | registers when BC closes; you check a diagram | T | |
| 13 | 508 | Beyond Compare "Elsewhere" still calls cmd\elsewhere.cmd | you change it to DoT\elsewhere.cmd %b, then I delete the old one | T | |
| 14 | 508 | Task DesktopBGInfo_AutoGenerate points to a missing script | repoint or remove the task | C | |

## Closer
Runs only when every row has a disposition and you say `close`:

1. Carry out the D rows, record results and T results.
2. Record the C rows as items; K rows are carried into a new item, so none stays behind.
3. Write `## Closing` in the Walkthrough and open the review.
