# Implementation Plan: BUG-421 - BUG: Admin trampolines loop because DO -elevated runs non-elevated

Date: 2026-12-21 13:52:51

| File | Change | Gate 0 clause |
|:---|:---|:---|
| `src/do/elevation.go` 10.2.12 | `elevationRefusal(askedElevated, verdict)`: pure; refusal with the verdict reason when `-elevated` was asked and the verdict is non-elevated | target 1 |
| `src/do/daemon.go` 10.2.19 | `/execute` refuses such a request before executing: status `REFUSED`, exit code 1, logged (`last_do.json`); an elevated asynchronous start uses `startDetached` | targets 1, 2 |
| `src/do/elevation.go` 10.2.12 | `startDetached`: `CreateProcess` with the own token and no redirected standard handles (elevated consoles stay open, RULE-ELEV-005) | target 2 |
| `src/do/winutil.go` 10.2.6, `src/do/elevation.go` | `activateProcessWindow` / `foregroundNewConsole`: a console the daemon starts comes to the foreground (operator live test 2) | target 2 |
| `src/do/client.go` 10.2.10 | status `REFUSED` prints the reason and exits 1 in both modes; `-h` text of `-elevated` corrected | target 1 |
| `src/do/auth_test.go` 10.2.5 | `TestElevationRefusal` (4 cases), `TestStartDetached` | exit criteria |
| `tools/Update-ToolCatalog.ps1` 10.8.17 | admin trampoline template: `net session` -> `goto :lcm_elevate`; label after the body dispatches the tool (quoted path) with `do.cmd -elevated -noexit -command`, `exit /b %errorlevel%` | target 2 |
| `DoT/*.cmd`, `DoT/do.exe`, `data/tools/elevation_policy.json` | regenerated (generator, `go build`, `Export-LcmElevationPolicy.py`) | targets 1, 2 |
| `docs/Implementation.md` 10.8.21, `docs/Requirements.md` 10.8.14, `docs/Implementation of Security in LCM.md` 10.8.2 | in-place updates (section 3.7, REQ-WINV-016, section 2.2) | exit criteria |

Open items: see Specification section 3.
