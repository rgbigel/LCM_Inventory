# Walkthrough: CRP-540 - Session ticket for accept, publish and delete

Date: 2027-01-01 16:45:36

- `/review/ticket` (DO 11.7.1), page button, `Request-LcmTicket`, RULE-REV-016.
- A page cannot name a chat: a ticket asked in a chat is bound to its agent process; one from the page covers page clicks only.
- go test passed (TestTicketReplacesTheQuestion). Not run live.

- Operator 2027-01-01: wall-clock lifetime; a lock of the session ends the ticket (the next sign-in has none).

## Closing

### Result

Met by tests.

Open points: the ticket has not been granted and used live

### Completion record
Completed: 2027-01-01 16:54:32  
Accepted by: rgbig  
Commits: LCM_AI f7f3458, LCM_Inventory ef5d890e
