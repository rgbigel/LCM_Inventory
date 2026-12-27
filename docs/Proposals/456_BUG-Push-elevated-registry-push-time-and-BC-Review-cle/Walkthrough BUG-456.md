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

Open:
- The registry write is not tested live; the DO daemon authorizes it by the calling script, so only a real publish exercises it.
- A push script run in-process by another script (`&`) would be refused and only warn. `LCMPush` and GoodNight start it as its own process.
