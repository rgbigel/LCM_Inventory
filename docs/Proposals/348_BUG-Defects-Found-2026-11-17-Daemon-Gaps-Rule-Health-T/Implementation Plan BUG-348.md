# Implementation Plan: BUG-348 - Defects Found 2026-11-17 00:00:00 Daemon Gaps Rule Health Tests Tasks

Date: 2026-11-18 15:57:30

## Segment 1 changes
- `tools/Invoke-LCM_Push.ps1` (10.2.4 -> 10.2.5): with `-DryRun`, steps 1 (Update-Gemini + LCM_AI commit), 2 (tool catalog + root commit) and 3 (full maintenance) are skipped with one notice.
- `assets/CM_CONTROL_HUB.html` (template 10.2.5 -> 10.2.6): `runWorkspaceMaintenance` calls `tools/Invoke-LCM_Maintenance.ps1`.
- `tools/Test-LCMRuleHealth.ps1` (10.2.0 -> 10.2.1): `.agents` junction to `LCM_AI\.agents` counts as a valid link.
- `modules/ProposalManager.psm1` (10.2.6 -> 10.2.7): legacy progress for `held` is `blocked`.
- `tests/ProposalLifecycle.Tests.ps1`: the BCR-evidence case stubs `Update-LcmControlHubAfterCompletion`.

## Segment 2 (pending, Go daemon)
- Routes `/set_priority`, `/query_all_short_names`, `/print`, `/abort`; CORS for read-only routes; scheduled task action path; post-mount image identity check; gofmt; version string; rebuild and redeploy of `do.exe`.
## Open Items (operator decisions, 2026-11-19 00:00:00)

- Item 1, routes `/set_priority`, `/query_all_short_names`, `/print`, `/abort`: the legacy PowerShell daemon (`tools/LcmDesktopDaemon.ps1`) writes `proposals.json` directly for `/set_priority` and reads `tool_catalog.json` for `/query_all_short_names`; a 1:1 port into the Go daemon would cement the JSON stores that CRP-358 retires and bypass the governed ledger tools. Decide: route them through the governed tools / tables (with CRP-358), or port as they are. -> carried into CRP-358 (BUG-393, 2026-12-09 00:00:00)
- Item 2, CORS on read-only routes: removing `Access-Control-Allow-Origin: *` can break pages opened outside the daemon origin (file or webview); decide which origins must keep reading. DONE (BUG-393 2026-12-09: wildcard CORS removed, TestNoCORSWildcard (BUG-348 Walkthrough item 2))
- Item 5, task `\LCM_Daemon_InteractiveStarter`: action `\` with arguments `...\DoT\do.exe daemon\`, last run 2026-11-14 00:00:00 with result -2147024891 (access denied); the daemon runs from `\LCM_DesktopDaemon_rgbig`. Decide: delete the redundant task or repair it. DONE (BUG-393 2026-12-09: task deleted (BUG-348 Walkthrough item 5))
- Item 6, BCR post-mount image identity: needs a source that proves which image is mounted (the registry value is written from the requested image); decide the evidence before implementing. DONE (BUG-393 2026-12-09: Test-MountedBaselineCurrency (operator 2026-11-20 00:00:00, BUG-348 accepted))
- Live tests still open from segment 1: a full push dry run; the Control Hub Maintenance button. -> carried into CRP-358 (BUG-393, 2026-12-09 00:00:00)

## Operator Decisions (2026-11-19 19:24:11)

- Item 1 (missing routes `/set_priority`, `/query_all_short_names`): served through the governed tools and the tables, implemented together with CRP-358 (no new JSON dependency).
- Item 2 (CORS): the wildcard goes; only pages served by the daemon itself read the routes (same origin, no header needed); pages opened as a file or in a webview get no live data (operator, after the explanation).
- Item 5 (scheduled task `\LCM_Daemon_InteractiveStarter`): delete it (superseded by `\LCM_DesktopDaemon_rgbig`; operator 2026-11-19 19:29:23).
- Item 6 (BCR mount proof): the proof is already implemented and working in `modules/LcmMacriumAtoms.psm1`: `Find-MountedMacriumBaseline` (volume label, workspace container) and `Get-MountedBaselineEvidence` (`Saved:` of `LCM_AI/.agents/ACTIVE_CONTEXT.md` and the GoodNight entry of `LCM_Inventory/logs/cm_activity.log` on the mounted drive). To do: the BCR currency check uses this evidence instead of the registry comparison (`MRMImagePath`, telemetry only). The earlier operator question and the registry probe were unnecessary (existing functions not searched first).
