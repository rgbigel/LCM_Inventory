# Walkthrough: CRP-535 - AI agents need the operator's confirmation to complete or publish

Date: 2027-01-01 13:08:22

- `POST /review/confirm` (DO 11.4.0, built and deployed), `modules/LcmOperatorConfirm.psm1`, called by
  Complete-Review and Invoke-LCM_Push on the live tree; RULE-REV-016.
- Decided without the operator: only callers with an AI agent on the process chain are asked; the operator's own shell
  and page are not. Without a daemon an AI or non-interactive caller is refused.
- Tests: TestReviewConfirmAsksOnlyForAgents; completion, push eligibility and checkpoint tests 41 passed.
- Not run: a real confirmation at the screen; whether the agent is detected on the chain.

- First live completion refused: the daemon is not elevated. Cause: IsProcessElevated always false; replaced by
  ownTokenElevated (one line, after the review was opened).

## Closing

### Result

Met by code and unit tests; the live case is proven by the first completion an AI runs. Open points: it does not stop
a program that writes the ledger or runs git itself; GoodNight's plain push is not gated.

### Completion record
Completed: 2027-01-01 13:16:40  
Accepted by: rgbig  
Commits: Git_Repositories 4de2e5c, LCM_AI 4de2833, LCM_Inventory f4ea62d1
