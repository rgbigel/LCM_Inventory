# Walkthrough: CRP-266

## Step 1: status module, read-only state and preview (2026-12-27 00:00:00, operator: controller in the data service, in steps)
- `tools/lcm_status_control.py` (availability with reasons, all-or-nothing cohorts, stale revision), data service views
  `control_state` and `control_preview`, `data/catalog/contracts.json`, `tests/test_lcm_status_control.py`.
- Evidence: 5 tests pass; both views answer through the DO daemon for CRP-465.

## Step 2: execute (2026-12-27 00:00:00)
- `execute` requires the revision, runs nothing when refused, runs the lifecycle script with separate arguments and
  compares the new states with the preview. Command line only: the HTTP route comes with step 3.
- Evidence: 7 tests pass (the script call is replaced in the tests); a stale request on CRP-266 was refused live.
  No real transition has been executed through it yet.

## Step 3: typed requests from the Control Hub (2026-12-27 00:00:00)
- Contract file moved to `config/contracts.json` (operator): review commits skip `data/`.
- DO route `POST /control/execute`, service route of the same name, Hub `controlRequest` for single item or cohort
  actions. Command strings remain for multi-item, override, obligation, cohort membership, priority, switches.
- Live 2026-12-27: DO 10.2.23 deployed (tools/build_do.py --deploy); preview, a stale execute and a request without key answer as expected through DO. No Hub button or real transition tried yet.

## Step 4: workspace switches and FIX actions (2026-12-27 00:00:00)
- Target `workspace` (six switches, operating mode) and the FIX actions force and retire in Status Control; the Hub
  switches and FIX dialog send typed requests.

## Step 5: remaining lifecycle and cohort requests (2026-12-27 00:00:00)
- Item lists, proceed, priority, cohort membership, review obligations and override switches go through Status Control;
  the Hub builds no command string for them.
- Corrected from steps 1-3: completion was refused without a recorded review disposition (the scripts record it on
  completion; only open review obligations block), and a cohort gate refused members already in the gate state.
- Still command strings (no Status Control actions): maintenance, BCR cohort preview, review temp purge, push, and the
  legacy bulk commit / delete / defer.

## Verification (2026-12-27 00:00:00, operator: mark CRP-266 verified)
- Status Control 11, data service 12, Hub safety 11, launch filter 9 tests pass; previews answer through DO.
- Not tried: a Hub button or a real state change through the controller.
