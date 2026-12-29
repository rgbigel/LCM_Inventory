# Walkthrough: CRP-454 - IMMEDIATELY And FORCE As One Operator Instruction

Date: 2026-12-26 16:01:11

## Path Taken

- Rule wording first, then tools and Control Hub as `IMMEDIATELY DOIT COH-453`.
- Lifetime as proposed by Claude (named target, ends at `completed`, not inherited, no relief at push); written into RULE-REV-001 and not objected to.
- Found before the change: `-Force` also skipped the open-items, documentation and lifecycle checks.
- Fixed on the way: cohort creation always failed (`closed_at` missing); a Control Hub test was stale since CRP-450.
- Defect found after completion: the cohort path of `Invoke-ProposalAction.ps1` dropped `-Force`; fixed.
- Deviation: Claude removed the item action Force / Immediately after misreading "the Force button is gone"; restored the same day (commits `6925146`, `bea0f25`).
- Gap found by the operator: both items were completed with Plan and Walkthrough unwritten; written afterwards. Completion now refuses placeholder documents (operator decision).

## Test Evidence

- PowerShell parse of the changed scripts: 0 errors.
- `lcm_rule_drift.py` and `lcm_lifecycle_tables.py --action check`: OK.
- ProposalLifecycle, ProposalCompletion, ControlHubSafety and ProposalManager tests: 89 passed, 0 failed.

## Not Verified / Left

- DROPPED (operator 2026-12-26 00:00:00): live run of `IMMEDIATELY` on a single cohort member; `complete COH-<prime> -Immediately` through `Invoke-ProposalAction.ps1`; the item action Force / Immediately.
