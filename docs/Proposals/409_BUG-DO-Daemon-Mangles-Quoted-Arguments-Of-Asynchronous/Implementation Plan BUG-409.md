# Implementation Plan: BUG-409 - BUG: DO Daemon Mangles Quoted Arguments Of Asynchronous cmd Dispatch

Module: docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Implementation Plan BUG-409.md  
Purpose: Concrete steps of BUG-409.  
Path: LCM_Inventory/docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Implementation Plan BUG-409.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 19:20:00

---

1. `src/do/daemon.go` (10.2.12): `executeAsynchronous` runs a first word that resolves to an `.exe` directly unless the command uses shell operators; both `exec.Command` sites set `SysProcAttr.CmdLine` raw for `cmd.exe /c|/k`.
2. `src/do/elevation.go`: `isCmdShell`; `buildCommandLine` passes the text after `/c|/k` raw (explorer-token start).
3. `src/do/cmdline_test.go`: raw `cmd.exe` command line, escaping of other programs, `isCmdShell` cases.
4. Build `DoT\do.exe` (`go build -o DoT\do.exe` in `src/do`); the running daemon keeps the old binary (renamed `do.exe.pre-bug409`) until the scheduled task `LCM_DesktopDaemon_<user>` restarts; after the restart the renamed old binary is deleted (it must not be committed).
5. Documentation: LCM_Inventory `docs/Implementation.md` section 3.7 (program resolution).
