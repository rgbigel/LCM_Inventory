# Walkthrough: CRP-536 - Open points of a completed item become rows of the running table

Date: 2027-01-01 13:19:09

- `tools/lcm_open_rows.py`, called by Complete-Review; CRP-528's table is marked as the running table.
- Tests: test_lcm_open_rows 2 passed; completion tests passed.

## Closing

### Result

Met by tests; the first real use is the completion of this item.

Open points: rows are written after the commit and ride with the next one

### Completion record
Completed: 2027-01-01 13:21:25  
Accepted by: rgbig  
Commits: LCM_Inventory ab705908
