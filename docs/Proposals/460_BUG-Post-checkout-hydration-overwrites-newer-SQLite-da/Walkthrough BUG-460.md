# Walkthrough: BUG-460 - Post-checkout hydration overwrites newer SQLite databases

Date: 2026-12-27 11:43:33

- Reached `verified` by a Hub `proceed` before anything was built; reopened by the operator and then built.
- First fix rejected by the operator: it compared with the previous projection and rebuilt unasked.
- `tests/test_lcm_db_store_after_git.py`: 3 tests pass.
- Not run: a real pull, and the question on a real terminal.
