# Walkthrough: CRP-385 - Common Next Step Defined At GoodNight

Date: 2026-11-20 12:00:09

- Section 1 `Next Step` written by GoodNight (`-NextStep`, `-NextTicket`, open ticket required); the host field is
  retired and flagged; GoodMorning reports the step; RULE-LCM-030 (8); the Claude skills ask and report it.
- The field was removed from the three host blocks of ACTIVE_SESSION.md, including the other hosts' blocks (target 5).
- Decided without the operator: without -NextStep the line stays; a ticket that has since closed is not reported.
- Tests: LcmSessionStateAtoms and CheckpointCommit passed after fixing a fixture; lifecycle and drift checks OK.
- Not run: a real GoodNight or GoodMorning with these changes; Antigravity.

## Closing

### Result

1. No host acts on an unconfirmed step: met by rule and by GoodNight writing only what it is given.
2. GoodNight writes section 1, GoodMorning reports it, a private step is flagged: flag tested; writing and reporting
   parsed, not run.

Open points: no real GoodNight / GoodMorning run; Antigravity not tried.

### Completion record
Completed: 2027-01-01 10:40:36  
Accepted by: rgbig  
Commits: LCM_AI 605de8c, LCM_Inventory 017ca89f
