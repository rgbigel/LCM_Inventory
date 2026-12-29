# Specification: CRP-477

Module: docs/Proposals/477_CRP-Sandbox-follow-up-live-trials-and-unbuilt-items-of/Specification CRP-477.md  
Purpose: Sandbox follow-up: live trials and unbuilt items of CRP-253  
Path: LCM_Inventory/docs/Proposals/477_CRP-Sandbox-follow-up-live-trials-and-unbuilt-items-of/Specification CRP-477.md  
Authors: rgbig, Claude  
Version: 10.8  
Status: Completed  
Date: 2026-12-28 20:43:57  

```yaml
CRP-ID: CRP-477
Title: Sandbox follow-up: live trials and unbuilt items of CRP-253
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-28 18:00:55
Status: Completed
Plan-State: completed
Progress-State: completed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Carried from CRP-253 (accepted 2026-12-28 00:00:00) so that nothing stays only in its bundle.

Live trials on a real drive: relative links and git commit inside an image; the image commit hooks that start live D: tools during the first commit of init; new, init, relocate, transfer to J:, pull; the D: hook with the sandbox IDE; sandbox DO daemon on 8876/8877; exit criteria 1 and 2.

Not built: converting absolute links of older images; other live tools refusing a copied sandbox tree; a later GoodMorning in the sandbox reporting image date and memory; trampolines, tool catalog, macro-definitions, Architecture and Requirements; registering the CRP at pull; live-side enforcement that Sandbox_Root is not written.

Open points: Copilot and Antigravity memory; PATH and user-level Git settings pointing into D:; whether a dismounted image loses changes; ledger title of CRP-253; J:\Git_Repositories holds junctions into live D: (delete links as links first); junction guard gap on whole-tree restore (BUG-395); onboarding lcm_junction_guard.py --apply and --install-hooks (BUG-395); root authority for launchers on multi-boot and fresh machines (D-45).
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
A sandbox made from the next Macrium baseline is set up by `init` without hand work: system tools from D:, its own VS Code instance and profile, no live task started, a stopped run can be finished. (First step of this CRP, operator `do` 2026-12-28 00:00:00; the other items of section 1 stay open.)

### Invariants and Exit Criteria
`init` still refuses the live system; only the tree and the sandbox's own memory are written; no push or publish from a sandbox. Exit: unit tests pass; live trial on the next baseline.

### Explicit Non-Goals
The unbuilt items and open points of section 1; changing the existing G: sandbox.

## Found 2026-12-28 00:00:00 (after publish)

- `Start-MacriumDailyBackup.ps1 -Mount` creates the image and then fails: `Mount-MacriumLatestBaseline.ps1` has no `WhatIf` parameter; it also cannot persist `MRMTimeStamp` (`ValueName` parameter). `lcm_sandbox.py new` therefore fails after the backup. The `bcr -Image` route mounts correctly.

## Found 2026-12-28 00:00:00 (first `init` on a real image, G: = increment 23-23)

- `init` stopped at the `do.exe` rebuild: 7 `.go` files of the image's Go standard library (e.g. `src\bytes\bytes.go`, `src\bufio\bufio.go`) are listed but cannot be opened; same on the older image F:, readable on D:. Cause unknown.
- `init` cannot be resumed: the state file stays `initialising` without base commits and remotes, and a second run refuses.
- `sandbox-state.json` is committed in the root repository's base commit because it is written before that commit.
- Operator 2026-12-28: running a system component from the sandbox is apparently the problem, at least for Go and other non-portable software. That sort of error is accepted; the sandbox uses the system tools on D:.
- Follow-up from this decision: `init` / `relocate` build `do.exe` with the D: toolchain; recheck the `d:\Tools` -> sandbox drive rewrite (files, `tools.db`, `PATH`) for non-portable tools, and the sandbox AI hook, which refuses every `d:\` path. Carried to CRP-479.
- `init` on G: finished 2026-12-28 00:00:00 by a one-off script with the D: Go toolchain: state `active`, 25 repositories, 0 remotes.
- The image's Python is affected too: `import urllib.request` fails (`email.utils` not found).
- The sandbox GoodMorning starts the live logon task `LCM_DesktopDaemon_rgbig` when 127.0.0.1:8876 does not answer: a sandbox action on the live system. No DO daemon runs on 8876.
- The sandbox GoodMorning reports the live BCR pin (F:) and reports the blocked cloud path as a missing context path.
- `sandbox.cmd` with the live VS Code Insiders running starts no G: process: the request goes to the running D: instance (same user data folder), so the sandbox window has the live environment. A separate `--user-data-dir` in the launcher is the candidate fix.
- Sandbox VS Code (2026-12-28 00:00:00): the Python extension rejects `${workspaceFolder}\.venv` although the venv runs (its `pyvenv.cfg` points to D:\Tools, not rewritten by `init`). Workspace trust has to be set by the operator; the copied profile trusts D: folders.
- The D: guard exists for Claude Code only: Copilot in the sandbox (copied profile: Autopilot / Allow all) can act on D: without asking. A safeguard is needed.
- 2026-12-28: `sandbox.cmd` on G: changed by hand to use `--user-data-dir` (`LCM_Inventory\scratch\vscode-data`, a copy of the live profile without workspace storage, history and window state). Not in `write_launcher` yet. The copy holds sign-in data and `transfer` copies the whole tree including `scratch`: exclude it there.
- Live test 2026-12-28 20:33:00 (operator, sandbox Claude Code): listing D:\Git_Repositories was blocked by the sandbox guard hook; Python warned 'Failed to find real location'. Sandbox sync off and default approvals set by hand in the sandbox profile (not in init).
- Live test 2026-12-28: in the sandbox Claude Code, Sandbox_Root and the current location are G:\Git_Repositories and Git_Root is unset.
- Operator 2026-12-28: `transfer` / `pull` waits until 2026-12-29 00:00:00, after a new baseline; the G: sandbox stays mounted (hibernate).
- 2026-12-29: bcr does not work inside a sandbox: the _LCM Beyond Compare profile is shared with live (APPDATA) and names D: as right side, so the tool refuses; before that it may rewrite the profile's left path, which changes the live profile. Mounting also needs the DO daemon, which a sandbox lacks. A sandbox needs its own review route.
- 2026-12-29 00:00:00 (operator): `init` sets workspace trust. VS Code keeps the trust list in a store shared by all instances (`%USERPROFILE%\.vscode-insiders-shared`), independent of `--user-data-dir`; trust clicks in the G: sandbox were written there. `sandbox.cmd` now passes `--shared-data-dir` (`LCM_Inventory\scratch\vscode-shared`) with a copy that trusts the sandbox folders only. Not tried with VS Code yet.
- 2026-12-29 00:00:00, first sandbox GoodMorning in Claude Code on H: (session 77830370): (1) leak: the user setting CLAUDE_CODE_TMPDIR (C:\Users\...\.claude\settings.json) points to D:, so the sandbox session's scratch files are written into the live tree; (2) neither GoodMorning nor the skill says it is a sandbox, the AI had to guess; (3) Check 0 reports a mismatch for macro-definitions.md (live is OK), most likely from init's port rewrite of the rule text.
- 2026-12-29: deinit failed on a real tree (tried to delete the nested SystemConfiguration folder); fixed, pull too. new without -getBaseline would remount a pinned older image (Start-MacriumDailyBackup -Mount honours the BCR pin).
- 2026-12-29 14:06:00, F: sandbox session cf4f2d3b: scratch still created on D:; the project setting CLAUDE_CODE_TMPDIR does not override the user setting. Candidate: remove it from the user's settings.json (the user environment variable keeps live unchanged; sandbox.cmd sets the sandbox value).
- 2026-12-29 14:37:00, bcr run in the F: sandbox (operator trial): it remounted the pinned image 23-23 on G: through a UAC prompt (a real change to the machine), rewrote the left path of the shared _LCM profile from H: to G:, then refused because the right side is D:. F: itself was never compared.
- Operator 2026-12-29: sandbox review with its own sessions, both views: _Sandbox (state after init against the sandbox) and _Sandbox_Live (live against the sandbox); _LCM stays unchanged; the operator tries the importance settings. Built as the live-side command `lcm_sandbox.py review --root <sandbox>`.
- Operator 2026-12-29: several sandboxes may be mounted, only one is awake (commands awake / sleep); only the awake one runs the DO daemon on 8876, not elevated; a sandbox GoodMorning wakes its own. Ports chosen at run time instead of rewritten would be a later step.
- 2026-12-29 00:00:00 ShowCM on F: the hub was empty: the non-elevated sandbox daemon does not start the data service (likely: do.exe startUnelevated needs elevation). awake now starts it itself. Daemon /execute actions are probably affected the same way (not tried); a fix in src/do is open.
- 2026-12-29 00:00:00 open: (1) in a sandbox the do client withholds the daemon key because the listener path reads \Device\MimVolume..., so its requests are unauthenticated; (2) IsProcessElevated (src/do/winutil.go) passes a process id where a handle is needed, so the client's routing may misjudge elevation.
- Operator 2026-12-29: do.exe decides port from whether it runs in a sandbox or live (one binary for both). Built: sandbox-state.json in the tree of the binary selects 8876 / 8877, do-sandbox.key and its own root. init keeps building do.exe until the live do.exe holds this.
