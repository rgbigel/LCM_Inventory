# Walkthrough: CRP-454 - IMMEDIATELY And FORCE As One Operator Instruction

Date: 2026-12-26 15:03:19

Not written yet: records the path taken (deviations, decisions made without the operator, issues on the way) and the test evidence during implementation.

## Path Taken

- Switches aliased, BUG reclassification removed, Control Hub reduced to one Force / Immediately action.
- -Force no longer skips the open-items, documentation and lifecycle checks.
- Fixed on the way: cohort creation failed (missing closed_at); stale Control Hub test from CRP-450.
- Not tested live: a single cohort member under IMMEDIATELY; the Control Hub button.
