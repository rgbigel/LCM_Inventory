# Implementation Plan: BUG-471 - A second review cohort cannot be created: state inactive is refused by the database

Date: 2026-12-27 17:19:56

- `modules/ProposalManager.psm1`, `tools/lcm_status_control.py`: state `paused` for a cohort created while another is
  open; the oldest paused one opens when the open one is completed, closed or held (operator 2026-12-27 00:00:00).
- `tools/lcm_proposal_store.py`: state allowed, older table rebuilt (backup by the guarded schema setup).
- Fields `held_at` / `reopened_at` removed: the store refused them, so hold and reopen failed.
