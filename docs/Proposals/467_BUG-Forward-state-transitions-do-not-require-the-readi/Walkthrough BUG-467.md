# Walkthrough: BUG-467 - Forward state transitions must require the readiness checks

Date: 2026-12-27 16:38:48

- Interpretation: Plan and Walkthrough cannot exist at `do`, so they are required from `verified` on.
- The documentation gate and the rule checks cover every governed repository with uncommitted changes, so unrelated
  pending code can block an item.
- `verify` of this item was refused while its documents were empty.
- Evidence: `tests/test_lcm_readiness.py` 2 pass; Test-RepoReadiness 4/4 gates, 409 tests.
