# Unfinished items review (prototype of CRP-518)

Module: docs/Proposals/518_CRP-Review-table-stepper-as-a-ShowCM-action/Item review CRP-518.md  
Purpose: One disposition per unfinished item  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 21:56:00  

---

Dispositions: **D** work on it now (in_review: accept) - **K** keep as it is - **H** hold - **X** withdraw.
Chat: `start`, `y` (take the suggestion), a letter, a range (`y 1-6`), `stop`; `close` runs the closer.
Order: by priority, held items last. Rebuilt from the ledger; earlier decisions are in Git.

| # | Item | What | Sugg. | Decision | State | Prio |
|---:|:---|:---|:---:|:---:|:---|---:|
| 1 | CRP-385 | Common Next Step Defined At GoodNight | K | K | suggested | 5 |
| 2 | CRP-444 | Rule documentation convergence: adapt tools, retire cross reference and docs/Rules | K | D | suggested | 5 |
| 3 | CRP-507 | Standard Displays App and contract | K | | suggested | 5 |
| 4 | CRP-474 | Compare documentation prose with behaviour line by line | K | | suggested | 3 |
| 5 | CRP-512 | Sandbox App and contract | K | | suggested | 3 |
| 6 | CRP-516 | Clean up tools that no repository holds and nothing calls | K | | suggested | 3 |
| 7 | CRP-374 | Language Direction And Recurring PowerShell Pitfalls | K | | in_progress | 2 |
| 8 | CRP-509 | Move the DoT launchers into OneDrive | K | | suggested | 2 |
| 9 | CRP-392 | Governed Tool Discovery And SystemConfiguration tools Folder | K | | held | 5 |
| 10 | BUG-500 | System-1 client does not speak the strands-decider request and response format | K | | held | 4 |
| 11 | CRP-495 | Update SystemConfiguration automatically after UniGetUI or Windows changes the PC configuration | K | | held | 3 |
| 12 | CRP-504 | Tool Explorer: remove dead actions, restore adapted later | K | | held | 3 |
| 13 | CRP-508 | Remove the duplicate OneDrive sync script and its launcher | K | | held | 3 |
| 14 | CRP-379 | Goodies Collection | K | | held | 2 |
| 15 | CRP-387 | Methodology Based Reimplementation Of Large Tools | K | | held | 2 |
| 16 | CRP-523 | Try the automatic start of the sandbox DO daemon in a sandbox | K | | held | 2 |
| 17 | CRP-524 | Open points kept from the review table of CRP-517 | K | | held | 2 |

## Closer
On `close`: apply H and X, then work the D rows in table order; K rows stay unchanged.
