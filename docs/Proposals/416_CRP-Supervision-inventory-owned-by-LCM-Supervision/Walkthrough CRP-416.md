# Walkthrough: CRP-416 - Supervision inventory owned by LCM_Supervision

Date: 2026-12-20 15:24:42

## Path Taken

- Impact report (Specification section 3), operator decisions 2026-12-20: C (new repository), LCM core 10.8.x; content
  as drafted (tasks and runs).
- Onboarding per the learned-advice checklist: `git init -b main`, relative symlink `.agents`, root `.gitignore`,
  `lcm_junction_guard.py --install-hooks` and `--apply`, `Invoke-LCM_Audit.ps1` (inventory.json: governed,
  10.8). First commit by the completion (no hand commit).
- Data model: tasks + runs; last run / status / counters / next run derived from the newest run (no duplicate state);
  archive instead of delete. Decision without the operator.
- Issue on the way: run times came with mixed offsets (`Z`, `+02:00`) and sorted wrong as text; the store keeps
  UTC `...Z` (test added) and the import was repeated.
- Finding: the hub's buttons changed only the page's own copy (nothing saved). With live data that contradicts
  RULE-DSP-017, so every action now runs `Manage-SupervisionTask.ps1` through DO and reloads the data. Decision
  without the operator, inside T3.
- Finding: the core repository list is hard-coded in ten places of LCM_Inventory; each got the new name (no shared
  source introduced: RULE-LCM-027).
- The JSON catalog and history were deleted after the import (retired tables; history in Git).
- `SupervisionEngine.Tests.ps1`: PSScriptAnalyzer flagged the Pester `BeforeAll` variables (known false
  positive, visible because the incremental gate checks changed files); script scope used.

## Test Evidence (2026-12-20 15:24:42)

- `python -I -m unittest discover -s LCM_Supervision_Inventory/tests`: 6/6 (derived state, UTC order, refused
  definitions, archive, deterministic projection + rebuild, legacy import); flake8 gate set clean.
- Import: 2 tasks, 9 runs (= 9 history lines).
- `Manage-SupervisionTask.ps1`: Get, Pause / Resume (store state checked), unknown task warning.
- `LCM_Supervision/tests/SupervisionEngine.Tests.ps1`: 6/6 (incl. a real BLE run recorded as run 10).
- `LCM_Supervision/tools/Test-RepoReadiness.ps1 -MinimalTests`: 5/5 gates passed.
- Data service 10.8.3 restarted by the daemon; view `supervision` 4.4 KB; display `supervision` renders with source
  `supervision.db`; headless browser: 2 tasks, 9 runs; Pause and Resume from the hub wrote through DO and the data
  reloaded (status Paused, then Active).
- `lcm_rule_drift.py --update-hashes`: no drift; `Test-LCMRuleHealth.ps1`: exit 0;
  `test_lcm_display_registry`: OK.

## Operator Live Test (2026-12-20 15:27:42)

- Operator: "all checks for 414 and 416 ok" (BCR review and the live test list of the chat 2026-12-20 00:00:00).
