# Unfinished items review (prototype of CRP-518)

Module: docs/Proposals/518_CRP-Review-table-stepper-as-a-ShowCM-action/Item review CRP-518.md  
Purpose: One disposition per unfinished item  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 17:48:58

---

Dispositions: **D** work on it now (in_review: accept) - **K** keep as it is - **H** hold - **X** withdraw.
Chat: `start`, `y` (take the suggestion), a letter, a range (`y 1-6`), `stop`; `close` runs the closer.
Order: rows 1-3 are what I want off my back first, then by priority, held items last.

| # | Item | What | Sugg. | Decision | State | Prio |
|---:|:---|:---|:---:|:---:|:---|---:|
| 1 | CRP-392 | Tool discovery and SystemConfiguration\tools: waiting for your acceptance since long (you said: leave it open) | D | H | in_review | 5 |
| 2 | CRP-517 | 14 open and untested points of recent items (own stepper table) | D | | suggested | 4 |
| 3 | CRP-514 | 57 converted scripts do not parse; OutlookVBAConversion fails readiness, so it cannot be published | D | D | suggested | 3 |
| 4 | CRP-511 | DO elevation prompt for administrators | D | D | suggested | 5 |
| 5 | CRP-385 | Common next step defined at GoodNight | K | | suggested | 5 |
| 6 | CRP-444 | Rule documentation: adapt tools, retire cross reference and docs/Rules | K | | suggested | 5 |
| 7 | CRP-507 | Standard displays App and contract | K | | suggested | 5 |
| 8 | BUG-500 | System-1 client speaks the wrong request format | K | | suggested | 4 |
| 9 | CRP-498 | Claude advisor setup, tested outside LCM | K | | suggested | 4 |
| 10 | CRP-474 | Compare documentation prose with behaviour, line by line (large) | K | | suggested | 3 |
| 11 | CRP-512 | Sandbox App and contract (fits CRP-507) | K | | suggested | 3 |
| 12 | CRP-516 | Clean up tools that no repository holds and nothing calls | K | | suggested | 3 |
| 13 | CRP-518 | This stepper as a ShowCM action (you come back to it) | K | | suggested | 3 |
| 14 | CRP-374 | Python default, recurring PowerShell pitfalls (ongoing) | K | | in_progress | 2 |
| 15 | CRP-509 | Move the DoT launchers into OneDrive (later) | K | | suggested | 2 |
| 16 | CRP-495 | Update SystemConfiguration after UniGetUI or Windows changes | K | | held | 3 |
| 17 | CRP-504 | Tool Explorer: remove dead actions | K | | held | 3 |
| 18 | CRP-508 | Duplicate cleanup (dormant; its file changes are already committed by later completions) | K | | held | 3 |
| 19 | CRP-379 | Goodies collection | K | | held | 2 |
| 20 | CRP-387 | Methodology-based reimplementation of large tools | K | | held | 2 |

## Closer
On `close`, when every row has a decision: apply H and X, then work the D rows in table order, one at a time,
each to its review; K rows stay unchanged.
