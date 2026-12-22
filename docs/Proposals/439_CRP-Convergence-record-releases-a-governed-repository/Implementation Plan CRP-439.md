# Implementation Plan: CRP-439 - No held repositories; readiness decides PUBLISH

Date: 2026-12-22 16:18:37

| File | Change |
|:--|:--|
| `modules/LCM_PushEligibility.psm1` 10.8.6 | `Get-LCM_UnconvergedPushRepositories` replaced by `Get-LCM_UngovernedPushRepositories`; plan parameter `-ExcludedRepositories` |
| `tools/Invoke-LCM_Push.ps1` 10.8.16 | no held list; not-governed repositories listed with onboarding steps and excluded; step 4a repair of gates 1 / 2 with checkpoint commit; dry-run announcement |
| `tools/Repair-LcmLineEndings.py` 10.8.7 | `--strip-bom` |
| `tests/LCM_PushEligibility.Tests.ps1` | held cases replaced by the not-governed / readiness cases |
| `docs/Implementation.md` 10.8.29, `docs/Requirements.md` 10.8.17 | 3.6; REQ-WINV-020 |
