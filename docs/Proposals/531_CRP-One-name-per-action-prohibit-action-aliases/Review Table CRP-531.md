# Review Table CRP-531: one name per action

Date: 2027-01-01 10:00:01

| # | What | Choices | Sugg. | Decision |
|:--|:--|:--|:--|:--|
| 1 | Release a held item (today: continue, resume, reopen) | **A** resume - **B** continue | A | A |
| 2 | Send a verified or reviewed item back to work (today: reopen) | **A** keep reopen, only for this - **B** call it rework | A | A |
| 3 | Accept a review and commit (today: complete, completed, accept, commit) | **A** complete - **B** accept | A | A |
| 4 | Publish (today: publish, push) | **A** publish - **B** push | A | A: publish is the action everywhere and is not used by GoodNight; push is a distinct Git operation of GoodNight only, with its own rules and hooks, and no ShowCM action |
| 5 | Abandon an item (today: withdraw, cancel) | **A** withdraw - **B** cancel | A | A |
| 6 | Skip the review (today: IMMEDIATELY, FORCE, -Force) | **A** immediately - **B** force | A | A |
| 7 | Advance one step (today: proceed, advance) | **A** proceed - **B** drop the action | A | A |
| 8 | Tool commands (ToolExplorer, tools, ShowTools; log, logs, lastlog; GoodNight, SaveAll) | **A** one name each too - **B** only lifecycle actions | B | B |
| 9 | The at-sign form and upper or lower case (@bcr, BCR, bcr) | **A** drop the at-sign, ignore case - **B** keep both | A | A |

Closed by the operator: 2027-01-01 10:06:00
