# Open points review: CRP-517

Module: docs/Proposals/517_CRP-Work-off-the-untested-and-open-points-of-recent-it/Open points CRP-517.md  
Purpose: One disposition per open point  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 21:03:06

---

Dispositions: **D** do it in this item (I do it) - **T** you test or act, result recorded here - **C** carry into its own item - **K** keep open, ask again - **X** drop.
Answer in chat: `y` (take the suggestion), a letter, or a range (`y 1-6`); or write in the Decision column.

| # | From | Open point | Suggestion | Sugg. | Decision |
|---:|---:|:---|:---|:---:|:---:|
| 1 | 510 | Registry entries, shortcuts, context menus of the old installers never fully checked | I search them and list findings | D | D |
| 2 | 510 | NextBootTray not yet started from its repository | you check the tray after your next logon | T | T |
| 3 | 510 | BackgroundModifier has no scheduled tasks on this PC | you decide whether it shall run; I run Setup.ps1 if so | K | K |
| 4 | 510 | Old cmd files and runtime folders not deleted (3 files, 3 folders) | delete permanently | D | D |
| 5 | 513 | Cohort completion never run, lists no commits | add the commit list and a test | D | D |
| 6 | 515 | Tool Explorer page not opened in a browser (audience TestSupport) | you look at the page | T | done: seen by operator |
| 7 | 428 | Tool Explorer page not checked in a browser | same look as row 6 | T | done: seen by operator |
| 8 | 487 | Other tools not run after the logging change | I run the help call of each tool | D | D |
| 9 | 492 | Ext volume never file-system checked, -Repair never ran | drop unless the volume matters to you | X | X |
| 10 | 496 | Automatic start of the sandbox DO daemon never tried in a sandbox | test at the next sandbox use (CRP-512) | C | C |
| 11 | 501 | -Undo never tested | I test it on a temporary junction | D | D |
| 12 | 435 | Beyond Compare entry "IDE preview" not registered; Mermaid display unchecked | registers when BC closes; you check a diagram | T | done: test worked 2026-12-31 21:37:13 |
| 13 | 508 | Beyond Compare "Elsewhere" still calls cmd\elsewhere.cmd | you change it to DoT\elsewhere.cmd %b, then I delete the old one | T | T |
| 14 | 508 | Task DesktopBGInfo_AutoGenerate points to a missing script | repoint or remove the task | C | K |
| 15 | 511 | Deactivating an agent, and refusal after a kept script changes, not run live | you try both | T | K |
| 16 | 511 | Copilot and Antigravity (agy.exe) refusal not seen live | you request an elevation from inside each | T | K |
| 17 | 511 | Gemini desktop app not registered as an agent | register only if it can run commands | K | K |
| 18 | 511 | Elevation dialog shows context, not the catalog description (G6) | show the description | D | K |
| 19 | 511 | No real admin launcher run since only the script being run is elevated | you start one admin tool | T | K |
| 20 | 511 | Limits: permission file and permitted scripts writable without elevation; programs found through PATH | keep for a later hardening item | K | K |
| 21 | 514 | Converted scripts never run; convert_code.py does not reproduce them | keep until the conversion is used | K | K |
| 22 | 498 | Advisor never switched ON for real | you try ClaudeAdvisor on | T | K |
| 23 | 522 | Commit of a closing record in another repository not yet seen | check at the next such completion | K | K |

## Closer
Runs only when every row has a disposition and you say `close`:

1. Carry out the D rows, record results and T results.
2. Record the C rows as items; K rows are carried into a new item, so none stays behind.
3. Write `## Closing` in the Walkthrough and open the review.
