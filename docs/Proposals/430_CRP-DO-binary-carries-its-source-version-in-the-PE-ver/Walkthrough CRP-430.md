# Walkthrough: CRP-430 - DO binary carries its source version in the PE version resource

Date: 2026-12-22 13:44:21

Not written yet: records the path taken (deviations, decisions made without the operator, issues on the way) and the test evidence during implementation.

## Path Taken and Evidence (2026-12-24 00:00:00)

- Found: three versions - `/status` 10.2.21 (literal in daemon.go), `do -v` 10.2.10 (literal in client.go), PE resource empty; no resource compiler installed; the build of do.exe was not documented.
- Operator decisions: go-winres (option A); go-winres is a requisite entry -> `Get-LcmRuntime.py set go` / `set go-winres` (tools.db runtimes) and LCM_Inventory Requirements section 1 item 5.
- New `src/do/version.go` (10.2.22); daemon.go and client.go use it; new `tools/build_do.py` 10.8.0; `Show-LcmDaemon.ps1` 10.8.2 shows `Binary`; Implementation 10.8.32 (section 3.6 DO version and build), Requirements 10.8.18.
- Checks: py_compile 0, flake8 0, PowerShell parser 0 errors, gofmt clean, go vet clean, go test ok.
- `build_do.py --deploy`: FileVersion 10.2.22, ProductVersion 10.2.22; daemon restarted through its logon task, `/status` 10.2.22; `do -v`: LCM DO client/daemon v10.2.22; ShowDaemon: Version 10.2.22, Binary 10.2.22.
- Not in the tool catalog yet: `build_do.py` (next Update-ToolCatalog scan).

## Operator Live Test (Gate 2)

1. ShowDaemon: Version and Binary both show 10.2.22.
2. Explorer, `DoT\do.exe` Properties > Details: File version and Product version 10.2.22, Product name LCM DO.
