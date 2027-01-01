# Walkthrough: CRP-531 - One name per action: prohibit action aliases

Date: 2027-01-01 09:59:57

- Public names are translated at the entry of the dispatcher; the lifecycle code keeps its internal words.
- RULE-LCM-038; rule table: `resume`, `publish`, no `commit`; ShowCM page and control use the same names;
  `Complete-Review.ps1 -Immediately` only; `GoodNight -Push` runs `git push` per repository; RULE-LCM-013 excepts it.
- Decided without the operator: spelling variants count as removed words; governance sub-commands, `retire`, and
  `proceed` on a held item are unchanged; the inert rows of `lifecycle_aliases` stay (rows are not removed).
- Tests: status control 11 passed; lifecycle, cleanup, push eligibility, checkpoint and action name tests passed after
  updating three expectations; lifecycle check OK; page scripts pass node --check.
- Not run: the ShowCM page in a browser, a held item resumed, a publish, a GoodNight push.

## Closing

### Result

1. No lifecycle transition changed: met (lifecycle check, tests).
2. A removed word is refused with the name to use: met for the dispatcher (tests).

Open points: nothing tried in the browser; `retire` still abandons an item in the ShowCM FIX group; no real resume,
publish or GoodNight push.

### Completion record
Completed: 2027-01-01 10:12:12  
Accepted by: rgbig  
Commits: Git_Repositories a936f67, LCM_AI fa5075e, LCM_Inventory 10546a4a
