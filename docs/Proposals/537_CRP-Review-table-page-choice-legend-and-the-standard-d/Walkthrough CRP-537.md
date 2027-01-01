# Walkthrough: CRP-537 - Review table page: choice legend and the standard display colors

Date: 2027-01-01 13:31:34

- Own palette replaced by the shared one; legend added; the shared stylesheet had stopped the page from scrolling,
  fixed by a scrolling main area.
- Checked with a headless screenshot in light mode; dark mode not looked at.

- Operator 2027-01-01: the folding was hard to read. Decision and buttons share one column, fixed column widths,
  item and title on one line; the inherited minimum table width of 1280 px is removed. Checked at 950 px.

- Operator 2027-01-01: header and body follow one theme (operator: all standard displays theme the whole tab; RULE-DSP-001 / 003 aligned);
  the Do indicator says in text why it is off. Screenshots: light and dark.

- Operator 2027-01-01: heading drop-downs for State and Decision; Show with open (default) and unfinished work as in
  ShowCM; affected repositories per item. A heading filter overrides Show. test_lcm_review_page 5 passed; screenshot.

- Operator 2027-01-01: Implement button (choice C + B), automatic close, green while anything is outstanding, buttons
  in the title line. DO 11.5.0 withdraws a list after one prompt. test_lcm_review_page 6 passed; screenshot.
  Implement itself has not been run on the real page.

- Operator 2027-01-01: Show opens as all; line choices P, H, B; Publish marks P (no publication by itself); Bypass all;
  Implement publishes the repositories of completed P items. Page 7 and stepper 9 tests passed. Not run on the page.

- Operator 2027-01-01: P, H and B moved to their own column "Line"; decisions are never changed by them.

- Operator 2027-01-01 (after a proposal): P, H and B are independent marks; Reset; Publish clears or sets P;
  hidden lines return from the header; "Listen: off" only while not waiting; GoodMorning starts the wait.

## Closing

### Result

Met in light and dark mode (screenshots).

Open points: Implement has not been run on the real page

### Completion record
Completed: 2027-01-01 15:07:02  
Accepted by: rgbig  
Commits: LCM_AI 22cf5b6, LCM_Inventory 93e0036a
