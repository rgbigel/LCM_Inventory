# Walkthrough: BUG-409 - BUG: DO Daemon Mangles Quoted Arguments Of Asynchronous cmd Dispatch

Module: docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Walkthrough BUG-409.md  
Purpose: Path taken and evidence of BUG-409.  
Path: LCM_Inventory/docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Walkthrough BUG-409.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 19:20:00

---

## Path taken
- First suspicion (wrong): the relative directory symlink `.agents` (BUG-407) made Notepad++ see a folder; `Show-Rules.ps1` was changed to hand editors the real path. The retest with the real path (`notepad++ "D:\Git_Repositories\LCM_AI\.agents\rules\CMDRules.md"`, DO log 19:08:40) still failed, and Notepad++ named `"<file>\"`. The real-path change was withdrawn.
- Cause found in `executeAsynchronous` / `buildCommandLine` (see Specification). Registered as BUG (RULE-LCM-010), DOIT; the `BUG:` title now registers a BUG directly (BUG-407 fix).

## Evidence
- `gofmt -l`: no file; `go vet ./...`: clean; `go test ./...`: ok (incl. `TestBuildCommandLineCmdShellRaw`, `TestBuildCommandLineEscapesOtherPrograms`, `TestIsCmdShell`).
- `go build` -> `DoT\do.exe` (11136000 bytes); old binary renamed to `do.exe.pre-bug409` (the running daemon keeps it until its restart).
- Daemon version constant raised to 10.2.12; rebuilt; scheduled task `LCM_DesktopDaemon_rgbig` restarted (operator 2026-12-14); `/health`: ONLINE, version 10.2.12; old binary deleted.
- Operator 2026-12-14: the `cmd.exe` fallback stays for now (trampolines `.cmd` and shell operators).
- Live test (operator 2026-12-14 00:00:00): ShowRules "Edit" opens the file in Notepad++ - OK.
