# Walkthrough: BUG-415 - Show-Supervision writes a scratch copy of the Supervision Hub inside LCM_Supervision

Date: 2026-12-19 15:15:33

## Evidence (2026-12-19 00:00:00, DOIT)

- Cause: `Show-Supervision.ps1` created `scratch/` and wrote a second copy of the hub there (lines 45-48, 95); the
  publish of CRP-363 / CRP-410 (2026-12-19 00:00:00) refused LCM_Supervision at Gate 7. Workaround then: the generated copy
  (git-ignored, read by nothing) was deleted so the publish could pass.
- Change: scratch folder creation and the second write removed; `.NOTES` with Implementation Choices (BUG-415);
  `$scriptVersion` 10.0.0 -> 10.8.1 (alignment to the LCM version plus this change, RULE-REV-007 item 4).
  `LCM_Supervision/docs/Implementation.md` section 3 names the single output (10.8.4).
- Checks: Parser 0 errors; `Show-Supervision.ps1 -NoLaunch` wrote `data/artifacts/SUPERVISION_HUB.html`
  (15:14:34), no `scratch/` afterwards; `Test-GeneralReadiness.ps1 -RepositoryPath LCM_Supervision` all 7 gates
  passed (Gate 7: zero rogue Proposals/DoT/scratch); UTF-8 without BOM, LF.
- Live test (operator): open ShowSupervision; the hub shows as before.