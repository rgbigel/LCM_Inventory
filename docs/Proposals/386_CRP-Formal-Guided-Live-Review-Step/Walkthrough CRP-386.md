# Walkthrough: CRP-386 - Formal Guided Live Review Step

Date: 2026-12-01 19:33:14

## Path taken and evidence (2026-11-20 22:48:44)

- Option A (operator 2026-11-20 00:00:00): the AI guides in the chat, the atom `tools/lcm_live_review.py` records (`start`, `record`, `dispose`, `status`, `render`, `check`); tables `live_review_runs` / `live_review_steps` in `proposals.db` (created through the automatic restructuring backup, which fired for real on the first start); the publish projection `proposals.sql` carries them (`dump_extra_tables`); `Complete-Review.ps1` refuses an item whose live review is incomplete (`-Force` continues with a warning).
- Unit run on a test bundle: check open / failed / dispositioned, finding written into the Specification, render replaces its section, dump carries the rows.
- Exit criterion met: CRP-358 reviewed end to end (run 1, 3 steps). Step 2 failed (ShowTools: launcher timeout 5 s against a 9 s synchronous refresh); the finding landed in the CRP-358 Specification; fix B (the tools display renders from tools.db without regenerating the catalog, `Invoke-LcmDisplayRender.ps1` 10.2.2, refresh 1.6 s); retry passed; step 3 passed (content not checked by the operator). Walkthrough section generated, `check` passes.
- Not part of this CRP: a display page (option B); carried as an open item in CRP-382 (operator 2026-12-01 00:00:00), because it needs the CRP-382 data service.