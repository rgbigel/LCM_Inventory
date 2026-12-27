# Implementation Plan: BUG-460 - Post-checkout hydration overwrites newer SQLite databases

Date: 2026-12-27 11:43:33

- `tools/lcm_db_store.py`: action `after-git [--ask]` compares the database with the current projection; on a
  difference it asks (rebuild, show, keep) or, without a terminal, keeps and prints the choices.
- `LCM_AI/.githooks`: `lcm_hydrate` skips file checkouts and passes `--ask` when there is a terminal.
