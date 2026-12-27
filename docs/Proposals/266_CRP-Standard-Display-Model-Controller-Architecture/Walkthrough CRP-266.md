# Walkthrough: CRP-266

## Step 1: status module, read-only state and preview (2026-12-27, operator: controller in the data service, in steps)
- `tools/lcm_status_control.py` (availability with reasons, all-or-nothing cohorts, stale revision), data service views
  `control_state` and `control_preview`, `data/catalog/contracts.json`, `tests/test_lcm_status_control.py`.
- Evidence: 5 tests pass; both views answer through the DO daemon for CRP-465.

Next: step 2 execute; step 3 the Control Hub submits typed requests; step 4 flow-switch and FIX checks (workspace target).
