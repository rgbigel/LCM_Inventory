# Walkthrough: CRP-525

Module: docs/Proposals/525/Walkthrough CRP-525.md  
Purpose: Review tables App with its contract  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 21:42:04

---

- test_lcm_review_table.py 3 passed; App 3 in the catalog with requirements defined.

- Operator's live test 2026-12-31 21:48:33: the console opened from ShowCM, but showed the default letters for a table with its own; fixed (the `Dispositions:` line counts), 4 tests passed.

- 2026-12-31 21:52:25 (operator, choice A): stepping moved to the chat (skill step, macro step <ID>); console version and Show-ReviewTable.ps1 removed; button opens the preview and copies the command. 4 tests passed.

## Closing
### Result
- App with contract, requirements and tests: met. Every requirement has a row; REQ-RT-006 is checked by hand only.
- Open: ShowCM button and console still not used live; the ledger's contract table is filled by no tool, the contract is in the App's Requirements.

### Completion record
Completed: 2026-12-31 22:12:53  
Accepted by: rgbig  
Commits: LCM_AI 08bd85f, LCM_Inventory 178d75a8
