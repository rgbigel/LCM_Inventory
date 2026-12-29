# Walkthrough: BUG-456 - Push: elevated registry push time and BC_Review cleanup while Beyond Compare runs

Date: 2026-12-27 10:08:16

Path taken:
- Changed `Invoke-LCM_Push.ps1`, `Clear-BCReviewTemp.ps1`, `lcm_scratch_cleanup.py`, its test and `docs/Implementation.md`.
- Catalog: `Invoke-LCM_Push.ps1` set to eligible with `set-lcmmachineregistry`; elevation policy exported. Backup: `scratch/db-backups/tools-before-BUG-456.db`.
- Decision without the operator: `review-window.json` is in the always-kept list, because the age limit would otherwise remove it.

Evidence:
- 8 of 8 scratch cleanup tests pass.
- `Clear-BCReviewTemp.ps1 -All` while Beyond Compare ran: 8 folders removed, `review-window.json` kept.
- Policy check: 11 violations, none involving the push.

Live test (publish 2026-12-27 10:12:00):
- `Updated host telemetry` shown, no registry warning; the registry holds 2026-12-27 10:12:51.

After the live test the read-back of the value was replaced by the check of the DO answer (operator 2026-12-27 00:00:00); that form is not tested live.

Note: a push script run in-process by another script (`&`) would be refused and only warn. `LCMPush` and GoodNight start it as its own process.

Documentation impact: none (docs/Implementation.md already describes the change; committed in checkpoint 6873871, the later edit only replaces the read-back by the check of the DO answer).
