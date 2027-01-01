# Specification: CRP-528

Module: docs/Proposals/528_CRP-Open-points-kept-from-CRP-524/Specification CRP-528.md  
Purpose: Open points kept from CRP-524  
Path: LCM_Inventory/docs/Proposals/528_CRP-Open-points-kept-from-CRP-524/Specification CRP-528.md  
Authors: Claude (Anthropic)  
Version: 11.0  
Status: Suggested  
Date: 2027-01-01 09:17:19

```yaml
CRP-ID: CRP-528
Title: Open points kept from CRP-524
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: Claude (Anthropic)
Date: 2027-01-01 09:17:19
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 2
App-ID: None
```

---

## 1. Executive Summary & Intent
Holding item for the entries carried from CRP-524 so that none lives only in a completed item. New item because: Operator accepted CRP-524 2027-01-01; its open entries need a live item.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.

## Carried From Continuity Files (CRP-527, 2027-01-01 08:42:39)

- **BCR for the root repository** (2026-10-20 00:00:00 item 3): still open. `Invoke-ProposalAction.ps1 bcr -ReviewObligationId` passes the obligation repository to `Invoke-MacriumBcrReview.ps1`, which joins it below the workspace root and throws for `Git_Repositories` (no `Git_Repositories\Git_Repositories\.git`); `proposals.db` holds 4 root obligations. Suggestion: treat the repository name `Git_Repositories` as the workspace root in that one join (BCR compares the whole workspace anyway; the name only selects the base commit). Ride with the next item that touches BCR.
- **Date-only doc headers** (2026-10-13 00:00:00): 31 governed `*.md` files in the five LCM repositories carry `Date: YYYY-MM-DD` without time (RULE-DOC-010 wants seconds), e.g. `LCM_AI/README.md`, `LCM_AI/docs/LCM_Subsystem_Architecture.md`. Suggestion: a one-time alignment that rides with the next documentation commit (version alignment class, no ticket, RULE-REV-007 (4)).
- **`LCM_AI/docs/LCM_Subsystem_Architecture.md`** (2026-10-13 00:00:00): operator 2026-12-15: still unfinished (planned architecture, `Status: Draft`), contradictions with the implementation removed (tool catalog, GoodNight checkpoint commits, whitelist closed as original design, section 7 = CRP-405 version model, proposals.db, section 9 obsolete plans). Open: the remaining planned parts until the operator accepts the document.
- **Operator checks** (2026-10-13 00:00:00), not decidable from disk: RULE-EFF-007 search dispatch review; does Copilot follow the `.agents` rules (root `AGENTS.md` exists, no `copilot-instructions.md`); ShowTools / ShowCM under Copilot and Antigravity (live test).
- **`LCM_Inventory/data` content** (2026-10-13 00:00:00): BCR filtering is settled (RULE-LCM-004: `data/` exempt, peek only). Sizes 2026-12-15: artifacts 36.1 MB (32 files, incl. `CM_CONTROL_HUB.html` 4.8 MB), archives 19.0 MB (161), proposals 4.6 MB, dependencies 4.5 MB, tools 2.9 MB, logs 1.4 MB (664), reviews 0.2 MB (316), tokens 128 files. Open: what in `archives/` and `artifacts/` can go.
- (2026-12-31 22:16:24) Not tried live: stepping with 'do <item>'; deactivating an agent; Copilot and Antigravity refusal. URL handlers bootnow / setdefault and two FileMenu SaveClipboard entries point to missing scripts; -h of Invoke-LcmProtocol and Remove-LcmShortName fails (CRP-524).
- (2026-12-30 20:31:36) Scheduled task DesktopBGInfo_AutoGenerate points to a missing script in D:\OneDrive\cmd (CRP-524). Each ext-label run paused about 3 minutes after attaching disk 2; e2fsck not run after the relabel test; -Repair never run. CRP-504, 495, 392, 387, 379, 374, 508, 524 and BUG-500 held.
- (2026-12-30 18:10:48) Disk 2 partition 2 (Ubuntu 26.04): operator reports the volume repaired and launched successfully; VolumeInventory lists it as ext4 (CRP-492).
- (2026-12-30 14:36:23) Merged from the first session (5827b884): CRP-498 (Claude advisor, sonnet with opus advisor) works in an isolated test from C:\Temp\advisor-test; strands-decider 2B installed there (venv, model in hf; operator: keep it), 1.7 s per answer on the CPU, not running after a reboot; BUG-500 (suggested): the System-1 client does not speak its format. Open idea: a local decider as second opinion beside the advisor; graphics card: used RTX 3090 (needs about 850 W, 600 W installed) or RTX 5060 Ti 16 GB.
- (2026-12-30 14:20:08) Not tested: UAC start of the standalone launcher (CRP-493). Operator 2026-12-30: does not like restarts.
- (2026-12-30) Operator: do not fix new problems outside LCM before the restart; no plan to change or test the OneDrive repair script (it works). Antigravity: the advisor question returns when the operator tries LCM there.
- (2026-12-27) Non-governed repositories stay non-governed; on an explicit "push all" they are pushed without any check.
- (2026-12-27) The test run rewrites data/tools/standard_displays.json and data/session_state/active_session.json.
- (2026-12-27) HaSSD06_Inventory and SystemConfiguration hold changes of CRP-458 that no completion commits.
- (2026-12-26) CRP-411 drill-down, Tables / Documents links, Refresh button and home numbers: not checked in a browser by Claude. 5 database backups remain in scratch/db-backups (completion purged none).
- (2026-12-26) CRP-451 not tested live: GoodNight recording the host, a host switch, Copilot and Antigravity with -AiHost; its Implementation Plan is a placeholder.
- (2026-12-25) BCR mounts the newest image on a further free drive and marks the former window STALE; drive S: is outside its candidates F..I. Operator: confusing, do not change anything; parked.
- (2026-12-25) BUG-391 went from Held to Suggested by a reopen dispatch logged 16:57-16:58, not sent by Claude; unexplained.
- (2026-12-24) LCM_AI link guard alarm at every push: sparse-checkout pattern !/.claude/rules/ missing (information only, RULE-REV-015); the link guard has no stated requirement.
- (2026-12-24) Scheduled task HaSSD06_BLE_Supervision points to HaSSD06\scratch\verify_ble_stability.py, which does not exist (last result 2); not changed.
- (2026-12-24) CRP-339 exit criterion 6 (Antigravity ignores paths:, loads path rules by globs:) has no recorded live test.
- (2026-12-24) The LCM Display Tabs extension policy for Zen is written; restart Zen once (not confirmed).
- (2026-12-24) The pre-push sync (Update-Gemini.ps1 in PUBLISH) commits the whole LCM_AI disk state: unreviewed rule text of CRP-445 was pushed in da59f08 before its AR. Not part of BUG-446 (operator: drift check only).
- (2026-12-22) COMPLETE commits the full disk state of every changed repository: unreviewed work of other items rides along (CRP-422 docs in CRP-434 7bc161a; BUG-438 / CRP-439 code in CRP-440 55e6dda). Complete items one at a time only when no other item has changes in the same repository.
- (2026-12-22) CRP-439: no held repositories; 11 repositories that are not governed (HaSSD06, HaSSD06_Inventory, InstallFonts, MacriumTemplateUpdater, MSG_file_conversion, NextBootTray, OneDriveMaintenance, OutlookVBAConversion, ReEnableRadeonRx580, RollingCalendar, TimeStamper) are no longer pushed; PUBLISH lists their onboarding steps. Each onboarding is an operator decision.
- (2026-12-22) npm of D:\tools\nodejs was a mixed tree; replaced from the verified Node 26.15.1 archive, old folder kept as node_modules\npm.broken-20261222 (deletable); RepairNodeNpm checks it.
- (2026-12-20) Completion skipped data paths: LCM_Supervision data/supervision_catalog.json + supervision_history.jsonl deletions and LCM_Supervision_Inventory/data/supervision.sql are uncommitted (next GoodNight / PUBLISH checkpoint commits them; BUG-395 says administrative data rides with every commit).
- (2026-12-20) The LCM core repository list is hard-coded in ten places of LCM_Inventory (CRP-416 added LCM_Supervision_Inventory to each); candidate for one shared source.
- (2026-12-20) Mount-MacriumLatestBaseline.ps1 -ConfirmMount -NoLaunchReview fails before doing anything ("A parameter cannot be found that matches parameter name WhatIf"); the BCR route (Invoke-MacriumBcrReview.ps1 -NoLaunch) mounts fine. Dismount-MacriumCurrentBaseline.ps1 through DO -elevated -sync answered a timeout although the dismount succeeded. The Beyond Compare review window still points to the dismounted F:.
- (2026-12-20) A bundle Affected-Repos line does not reach the completion: a repository outside the LCM core (here HaSSD06_Inventory) needs Register-LcmCrossRepositoryReviewObligation before COMPLETE.
- (2026-12-20) Update-ToolCatalog.ps1 writes LCM_Inventory/docs/README.md with CRLF (normalized by Repair-LcmLineEndings.py; same class as the CRLF-writing PowerShell tools, CRP-387). The scan registered lcm_doc_check.py and lcm_display_contract_check.py in tools.db.
- (2026-12-20) Operator "unpin and unmount": `bcr -Unpin` cleared the pin but also opened a new _LCM review window on F: (unpin should not launch a review). F: dismounted with -Force (only change on F: was logs/cm_activity.log). Without -Force, Dismount-MacriumCurrentBaseline.ps1 under DO crashes in PromptForChoice instead of failing closed cleanly. No baseline is mounted now; the G: pin from 2026-12-13 is gone.
- (2026-12-19) CRP-419 completed with -Force by operator choice: no live review run recorded (Live Test table in its Specification); the ShowLiveReview page has not recorded a real answer yet.
- (2026-12-19) tests/LcmStandardDisplay.Tests.ps1: 2 failures since CRP-410 (the module reads the page title `$page.Content`, the mocked web response has none); not part of CRP-382.
- (2026-12-19) Test-LcmGitRootPaths: one finding outside the items of the day, LCM_Inventory/docs/INVENTORY_DASHBOARD.md:13 (generated audit artifact, unchanged).
- (2026-12-19) Beyond Compare review window still open: the publishes skipped the BC_Review scratch cleanup.
- (2026-12-15) OutlookVBAConversion stays unpublished (operator decision): its 58 `scripts/*.py` are converted VBA and fail the publish readiness check (RULE-LCM-013 item 4) until they are real Python.
- (2026-12-14) Uncommitted leftovers: `MSG_file_conversion/.gitignore` (folder renamed from `MSG file conversion` 2026-12-15, operator; next GoodNight checkpoints it) (`apps.json` deletion committed by GoodNight a162a1e, checked 2026-12-15); administration data in LCM_Inventory and LCM_Supervision (rides with the next commit).
- (2026-12-14) Documented exceptions of the git-root check: LCM_AI/.claude/settings.json (hook commands) and LCM_AI/.agents/mcp_config.json (Antigravity); root .mcp.json now uses ${Git_Root} - verify the Home Assistant MCP server at the next Claude start.
- (2026-12-14) DO daemon: commands that are not a PATH .exe (e.g. .cmd trampolines) still run through cmd.exe /c (operator: trampolines stay for now).
- (2026-12-14) Tests failing without CRP-398 (found in the full run): ControlHubSafety `{{REPO_NAME}}` in the rendered hub comes from LCM_Shared/docs/Implementation.md (committed 2026-12-13); TrampolineBanner 2 (Cmd/ShowTools.cmd no longer exists); tests/LcmDisplayFreshness.test.cjs 10 of 11 fail; ControlHubLaunchFilters.test.cjs restore-state test fails (`document is not defined`).
- (2026-12-14) tests/AnalysisGovernance.Tests.ps1 writes the live data/session_state/active_session.json (Set-LcmOperatingMode), not isolated.
- (2026-12-13) BCR pin on G: stays until `bcr -Unpin`; the push skipped the BCR scratch cleanup because the review window was open.
- (2026-12-13) ShowFailureAnalysis test expects template v10.0.1 (failed before at v10.2.1, now v10.8.1): stale expectation like FailureModeAnalysis 2.
- (2026-12-13) The root repository tracks LCM_Tools/docs/{Architecture,Implementation,Requirements}.md and LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1 (changed in both repositories); Submit-ReviewResult.ps1 declares its version at line 61, outside the 30-line window of the version gate.
- (2026-12-12) ProposalCompletion test "commits only the remaining repositories of a completed item" (CRP-346 R1) fails, identically with the committed Complete-Review.ps1 (pre-existing; no requirement checked yet).
- (2026-12-12) `LCM_Tools/tools/Test-PowerShellHklmState.ps1` carries the header of `Set-MachineWideExecutionPolicy.ps1` (documented as found in LCM_Tools Implementation, not fixed).
- (2026-12-09) Deferred deep tests (Testing OFF during BUG-399 / CRP-400) did not show in the PUBLISH output; whether they ran is unconfirmed.
- (2026-12-09) lcm_rule_drift.py is not yet in tools.db (next Update-ToolCatalog.ps1 scan); same for tools/lcm_doc_check.py (2026-12-12).
- (2026-12-09) Link guard residual gap: a whole-tree restore from an old commit still writes through a link (carried into CRP-253).
- Known test failures, not caused by CRP-358: FailureModeAnalysis 2 (expects tool version 10.0.1), ControlHubSafety 1 (CRP-382).
- Push banner still reads the stale HKLM MRPushTimeStamp (registry write denied at push).
- -Pane flag unevaluated by the daemon (kept on operator decision 2026-11-19).
- 76 PowerShell tools still write CRLF in the working tree (Git stores LF); carried into CRP-387.
- Root commit d49cb27 carries the CRP-355 rollup under the CRP-346 message; BUG-360 visual review pending.
- Fix-Documentation.ps1 -h fails on its mandatory -CrpScope (help unusable), found 2026-12-01.
- Docs mix `Cmd/` and `DoT/`; LCM_AI Architecture names `AGENTS.md` and `LcmDesktopDaemon.ps1`.
- Elevation mechanism named three ways in docs (see also F-23).
- LCM_AI Requirements: `CR-yyyyMMdd_HHmmss.md` in `Docs/Methods/Proposals/` vs actual `CRP-nnn` bundles.
- Precedence (LCM-REQ-002) ranks repository-local executable behavior above the rules.
- CRP-326 bundle still on disk although `Status: Pushed` (RULE-LCM-020.3 purge).
- (2027-01-01) From CRP-524, not run: URL handlers bootnow / setdefault, task DesktopBGInfo_AutoGenerate, FileMenu commands 14 and 27, bcr on a root repository obligation, Mount-MacriumLatestBaseline.
- (2027-01-01) SystemConfiguration/tools/Open-InIdePreview.ps1 line 114 fails when the preview window holds its settings.json (seen while stepping after CRP-392).
- (2027-01-01) From CRP-504 via CRP-529: catalog build precedence over stored values; tools/Show-ToolIndex.ps1 calls the missing tools/Show-Tools.ps1; staged Tool Explorer edits live in one browser only.
- (2027-01-01) From CRP-529, not run: the actions from the page itself; a real rename, archive, cleanup, short-name deletion or added option; apply on a real table.
- (2027-01-01) From CRP-508: delete cmd\elsewhere.cmd after its Beyond Compare entry points elsewhere.
- (2027-01-01) src/do/winutil.go IsProcessElevated passes a process id as a handle and always answers false; route.go uses it for CallerElevated (found in CRP-535).
