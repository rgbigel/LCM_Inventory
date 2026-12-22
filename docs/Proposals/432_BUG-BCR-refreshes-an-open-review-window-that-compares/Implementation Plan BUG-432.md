# Implementation Plan: BUG-432 - BCR refreshes an open review window that compares an older baseline

Date: 2026-12-22 17:18:48

| File | Change |
|:--|:--|
| `tools/Invoke-MacriumDailyBcrBaseline.ps1` 10.8.17 | no adoption of foreign windows when a record exists; stale marker on the former window |
| `tests/BcrReviewWindowRecord.Tests.ps1` 10.8.6 | three reuse cases |
| `docs/Implementation.md` 10.8.30 | 3.4 review window reuse |
