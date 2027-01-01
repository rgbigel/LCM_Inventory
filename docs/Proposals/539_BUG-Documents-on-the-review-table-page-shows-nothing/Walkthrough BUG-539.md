# Walkthrough: BUG-539 - BUG: Documents on the review table page shows nothing

Date: 2027-01-01 15:33:29

- Not reproduced: a hidden process started from the shell brought the window to the front. Assumed cause: the data
  service may not take the foreground. The page now raises the window through the daemon.
- test_lcm_review_page 9 passed.

- Operator 2027-01-01 (added): Reset also sets Show to all and clears the other filters (page script, parsed).

- Operator 2027-01-01 (added): three page faults. Open shows every row that is not complete; Implement leaves work
  list rows (no item, no origin) for after closing; LCM Display Tabs 11.0.2 matches review tables by item. The
  extension change is not tried in a browser.

- Operator 2027-01-01 (added): the page reloads itself when its file changes (parsed; revision stamp present; not
  seen in a browser).

## Closing

### Result

Met by test; the cause is an assumption until the operator's click shows it.

Open points: none

### Completion record
Completed: 2027-01-01 16:11:20  
Accepted by: rgbig  
Commits: LCM_Inventory 3b88b4ec
