# Walkthrough: BUG-471 - A second review cohort cannot be created: state inactive is refused by the database

Date: 2026-12-27 17:19:56

- First version stored the waiting cohort as `held`; the operator asked for `paused` with automatic release.
- Hold failed against the real store (probe on a copy of the ledger); reopen added a field of the same kind.
- Not run: a cohort action on the live ledger.
- Not changed: reopening while a cohort is open is still refused, against REQ cohort text; closing the open cohort
  would be permanent.
- Tests: see readiness.
