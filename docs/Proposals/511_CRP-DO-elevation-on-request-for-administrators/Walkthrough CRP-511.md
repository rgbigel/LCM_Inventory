# Walkthrough: CRP-511

Module: docs/Proposals/511/Walkthrough CRP-511.md  
Purpose: DO elevation on request for administrators  
Authors: rgbig, Claude  
Version: 11.0  
Date: 2026-12-31 19:52:46

---

## Part 1 (2026-12-31 19:52:46)
- go vet, go test, gofmt clean; test_lcm_readiness_gate0.py passed.
- Deployed DO 11.0.3; live run 2026-12-31 19:57:26: Install-NextBootTray.ps1 through do -elevated, operator consent, elevated, exit 0, output returned (file version 8b3da865f4ee).
- Not tested live: refusal in the dialog, a standard (non-admin) user.
- Purpose text: the dialog shows observed context (command, caller, script, version); the catalog description is not shown yet (G6).

- **Found 2026-12-31 19:58:55 (dry run, nothing executed):** the daemon permits a command when a permitted script appears anywhere in it: `pwsh -File C:\Temp\not-permitted.ps1 <permitted script>` is judged elevate=true. Present before CRP-511 (CRP-427 decision). Open: operator decision to fix within this CRP.
- No test 2026-12-31 19:58:39: refused in the dialog, nothing ran, exit 1; repeat at 20:01:28 refused without a dialog. Operator: dialog hidden in the taskbar, refusal lasted too long; both changed (dialog to the front, refusal held one minute) and deployed; the dialog in front is not yet seen by the operator.
- 2026-12-31 20:05:38: elevation hole closed (operator: only the script being run). DO 11.0.4 deployed; 67 launchers and 58 atoms pass the new check. Open: programs are found through the daemon's PATH, which includes user-writable folders; permitted scripts and the policy file are writable without elevation.

## Parts 2 and 3 (2026-12-31 20:10:28)
- go vet, go test, gofmt clean; test_lcm_elevation.py passed; page script parses. Tables survive a catalog rebuild.
- Not run: the keep question, an elevated activation, the page button, a deployed daemon.

- Reopened 2026-12-31 20:52:52 (operator): Antigravity runs as agy.exe, registered before as antigravity.exe only, so it was not restricted. Now agy.exe, antigravity.exe and Antigravity IDE.exe; go test and python test pass; DO 11.1.3 deployed. Not run live from Antigravity.

## Closing
### Result
- Dialog, Windows prompt, elevated run with output: met (live test, part 1); refusal: met (live No test).
- Only an accepted Windows prompt grants; only the script being run is elevated: met (tests, dry runs).
- Kept permission bound to the file hash: met live (kept 20:18:31, reused 20:23:28). List and remove in the Tool Explorer: button seen on a screenshot; removal done by the operator.
- Agent activation: met live for Claude Code (activated by the operator; refused before). Deactivation and a changed-file refusal not run live.
- Open (limits accepted by the operator until hardening): permission file and permitted scripts writable without elevation; programs found through PATH; GitHub Copilot and Antigravity program names not verified in a live chain.
- Open: dialog purpose shows observed context, not the catalog description (G6).
- 2026-12-31 20:14:18: parts 2 and 3 deployed (DO 11.1.0) on operator instruction.
- 2026-12-31 20:14:50: the permission script itself can never be kept; DO 11.1.1 deployed.
- 2026-12-31 20:25:23: '??' in captured output fixed (operator): do utf8 starter, reproduced and verified; DO 11.1.2 deployed. Live: step 'keep a permission' passed at 20:18:31, repeat without prompt at 20:23:28.

### Completion record
Completed: 2026-12-31 20:32:20  
Accepted by: rgbig  
Commits: Git_Repositories afdfce9, LCM_AI 2d1a9fc, LCM_Inventory 533ac657
