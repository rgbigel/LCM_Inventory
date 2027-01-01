# Walkthrough: CRP-532 - Review table as a standard display with a request channel to the AI

Date: 2027-01-01 12:20:24

- Wake test 2027-01-01 12:21:51: a waiting background command received a request 75 s after it was started and
  resumed the idle AI. Longer waits are not tested.
- Page `assets/lcm-review-table.html`, data and actions through the data service; no daemon rebuild.
- Prototype: not registered as a standard display; header lacks Help and Back; system fonts.
- Tests: test_lcm_review_page 4 passed; test_lcm_data_service 12 passed; page script passes node --check.
- Not run: the page in a browser; a "do" from the page; a close from the page.

- Operator choice B: `POST /review/act` (DO 11.3.0, built and deployed) for accept, delete = withdraw and publish,
  confirmed by dialog and Windows prompt; test TestReviewActRunsOnlyAfterConsent passed. Not run on the desktop.
  It protects the page only: the lifecycle tools can still be run from a shell.

- Operator 2027-01-01: tried with CRP-528, including print (very good). Added a Show selector (all, unfinished,
  undecided, each state) in place of the undecided checkbox.

Live run (operator, 2027-01-01): Implement on the CRP-516 table archived rows 4, 6 and 7, marked rows 2, 3, 5 and 8 kept; row 1 stays because a test names it.

## Closing

### Result

1. Waiting command tested first: met.
2. Only mark, documents, do and close exist: met.
3. The page says whether an AI listens: built, not seen in a browser.

Open points: the browser test; long waits; other hosts.

### Completion record
Completed: 2027-01-01 19:28:40  
Accepted by: rgbig  
Commits: LCM_Inventory a4a3bf32

## Revision (operator 2027-01-01)

- A row with an own review table says "waiting for you: n of m decided" and links to it; the request line reads
  answered and shows the latest only. Test added; not seen in a browser by the operator.
- "Look closer" asks the AI at once (operator: it must not wait); row 4 of CRP-516 answered by hand.
- Operator 2027-01-01: button Hide undecided.
- Operator 2027-01-01 (choice A): Implement carries out work list rows and marks them done. Not run on the real table.
