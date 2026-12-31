# Walkthrough: BUG-519

Module: docs/Proposals/519/Walkthrough BUG-519.md  
Purpose: One document folder per item  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 18:51:53

---

- Cause: the documents of CRP-510 and CRP-514 were written by hand into LCM_Inventory although the ledger records the folder in the item's repository; lcm_closing.py then took the first folder found.
- tests/test_lcm_closing.py: 3 passed. No other item since CRP-394 has two folders.

## Closing
### Result
- One folder per item: met for CRP-510 and CRP-514; a second folder is now refused at completion.
- Open points: the refusal acts only at completion, not when a folder is written; folders of items before CRP-394 were not searched.

### Completion record
Completed: 2026-12-31 18:53:31  
Accepted by: rgbig  
Commits: InstallFonts d6dc780, OutlookVBAConversion 7c1cbbc, LCM_Inventory 01ec604d
