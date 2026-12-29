# Walkthrough: CRP-448 - Automatic Scratch And Temp Cleanup At GoodNight

Date: 2026-12-24 16:42:32

Not written yet: records the path taken (deviations, decisions made without the operator, issues on the way) and the test evidence during implementation.

## Path Taken and Evidence (2026-12-24 00:00:00)

- `tools/lcm_scratch_cleanup.py` 10.8.0, `tests/test_lcm_scratch_cleanup.py`, GoodNight 10.8.4 step 3b, Implementation 10.8.34, Requirements 10.8.19.
- Own decisions: age 7 days; kept db-backups, claude/bundled-skills, BC_Review while Beyond Compare runs; what goes with a removed item = temporary items and links only it used, and worktree entries of folders inside it (no general prune; operator 2026-12-24 00:00:00, option A). Inventory administration data is never deleted or changed. Link safety tested on throwaway folders (symlink, junction): target content survives. unittest 7 of 7.
- py_compile 0, flake8 0, parser 0, unittest 4 of 4. Nothing has been removed yet: the first removal is at the next GoodNight.

## Dry Run

The list of items is printed by `lcm_scratch_cleanup.py` (without `--apply`); it is not repeated here, because a name
in this document would itself protect the item.
