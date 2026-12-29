# Walkthrough: BUG-421 - BUG: Admin trampolines loop because DO -elevated runs non-elevated

Date: 2026-12-21 13:53:35

## Path Taken

- Registered with the first hypothesis "the daemon runs non-elevated" (a handle-open test from a non-elevated shell).
  Retired the same turn: the daemon's parent is the Task Scheduler (task RunLevel Highest), and
  `/api/elevation/verify` showed the non-elevated verdicts come from the CRP-343 policy (`GoAdm.cmd` names no
  elevated atom; `pwsh -File LCM_Tools/tools/GoAdm.ps1` is granted on the fast path).
- First template draft: `exit /b %errorlevel%` inside the `if (...)` block. Rejected by test: the value is expanded
  when the block is parsed. A bare `exit /b` and `goto :eof` lose the exit code under `cmd /c` (scratch tests t1, t3:
  exit 0; t2 with the label and `exit /b %errorlevel%` outside a block: exit 1). Final template uses the label form.
- Second draft assumed tool paths without spaces; the dry run refused `Forced USO Unlock.cmd` and
  `Toggle Windows Search on off.cmd`. Paths are now quoted as `\"...\"` (do.exe argument parsing).
- `elevation_policy.json` was from 2026-11-20 00:00:00; regenerated with `Export-LcmElevationPolicy.py` before the dry run.
- Daemon rebuilt and restarted through its logon task (`Stop-` / `Start-ScheduledTask LCM_DesktopDaemon_rgbig`);
  the old binary deleted after the restart.

- Operator live test 1 (13:37, `GoAdm` from the browser page) failed: no visible window. DO had dispatched
  `GoAdm.ps1` elevated (log: fast path, elevated atom). Two causes: (1) the elevation branch dispatched without
  `-noexit`, and `GoAdm.ps1`, already elevated, only checks the profile and ends (it exists to leave an elevated
  console); RULE-ELEV-005 requires elevated consoles to stay open. (2) With `-noexit` the window still closed: the
  daemon started elevated asynchronous commands through `os/exec`, which gives the child the null device as stdin,
  so `pwsh -NoExit` read end-of-file and ended within a second (sampling: both elevated pwsh children gone after
  1 s; the same command on the non-elevated route, `CreateProcessWithTokenW` without handles, stayed open).
  `GoAdm.ps1 -t` run elevated and synchronously printed "Already elevated" ... "GoAdm.ps1 completed.", exit 0.
  Fixed in the template (`-noexit`) and in the daemon (`startDetached`).
- Operator live test 2: passed (window stays open), but the elevated console opened behind the launching
  terminal. The daemon is no foreground process, so Windows does not activate the console it creates. Fixed:
  `foregroundNewConsole` finds the new console window by the started pid (default console host is conhost,
  `HKCU\Console\%%Startup` DelegationConsole `{B23D10C0-...}`) and raises it with `activateWindow` (CRP-354).

## Test Evidence (2026-12-21 00:00:00)

| Check | Result |
|:---|:---|
| `gofmt -l .`, `go vet ./...` (`src/do`) | no output |
| `go test ./... -count=1` (incl. `TestElevationRefusal`) | `ok lcm/do` |
| `Update-ToolCatalog.ps1` parse (`Parser::ParseFile`) | 0 errors |
| Daemon status after restart | ONLINE, 10.2.19, Session 1 |
| `do -elevated -sync GoAdm.cmd` | `[DO] -elevated refused, nothing was run: ...`, exit 1 |
| `do -elevated GoAdm.cmd` (asynchronous) | same refusal, exit 1, nothing dispatched |
| `do -daemon -sync whoami` | `d5p0-ssd980-z\rgbig`, exit 0 (non-elevated path unchanged) |
| `Update-ToolCatalog.ps1` | COMPLETED, 350 tools, 366 launchers; 101 admin trampolines, 0 self-dispatching |
| Dry run of all 101 admin trampolines (`/api/elevation/verify`, scratch `bug421_verify.py`) | 100 granted, 1 refused (`TestExternalTools.cmd`, open item 1) |
| `cmd /d /c DoT\TestExternalTools.cmd` (non-elevated, refused case) | reason printed, exit 1, 0.3 s, process count unchanged (no window, no loop) |
| CMD structure check of all `DoT/*.cmd` (ASCII, CRLF only, `@echo off`) | 0 failures |
| After the `-noexit` / `startDetached` fix: `go vet`, `gofmt`, `go test` (incl. `TestStartDetached`) | green |
| `cmd /d /c DoT\GoAdm.cmd` (non-elevated), daemon children 8 s later | trampoline exit 0; dispatched `Elevated: true, NoExit: true`; pwsh child of the daemon alive (console open) |
| After the foreground fix: `go vet`, `gofmt`, `go test` | green |
| `cmd /d /c DoT\GoAdm.cmd`, foreground window owner 3 s later (`GetForegroundWindow`) | pid 19328 = newest pwsh child of the daemon (match: True) |

## Live Test (operator, Gate 2)

- Run `GoAdm` in a normal (non-elevated) command window: exactly one elevated window with GoAdm opens and stays open,
  no loop; the first window returns.
- Live test 1 (13:37): failed (no visible window), see Path Taken; fixed.
- Live test 2: passed (window stays open); console not in the foreground, see Path Taken; fixed.
- Live test 3 (operator, 2026-12-21 13:53:35): passed; one elevated GoAdm window opens in front and stays open, no loop.
