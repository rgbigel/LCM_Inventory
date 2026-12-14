# Specification: BUG-409

Module: docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Specification BUG-409.md  
Purpose: BUG: DO Daemon Mangles Quoted Arguments Of Asynchronous cmd Dispatch  
Path: LCM_Inventory/docs/Proposals/409_BUG-DO-Daemon-Mangles-Quoted-Arguments-Of-Asynchronous/Specification BUG-409.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Review  
Date: 2026-12-14 19:20:00

```yaml
CRP-ID: BUG-409
Title: BUG: DO Daemon Mangles Quoted Arguments Of Asynchronous cmd Dispatch
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-14 19:20:00
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
Severity: Medium
Root-Cause: executeAsynchronous ran a first word without .exe suffix through cmd.exe /c and escaped the whole command as one argument
```

---

## 1. Defect
Found in the CRP-371 Gate 2 live test (operator 2026-12-14). ShowRules "Edit" sends `notepad++ "<file>"` to the DO daemon (`/api/action`, asynchronous). The DO log shows the correct command, but Notepad++ reported `"D:\Git_Repositories\LCM_AI\.agents\rules\CMDRules.md\" cannot be opened: Folder ... doesn't exist`; through the `.agents` link it offered to open 737937 files.

Cause (`src/do/daemon.go`, `executeAsynchronous`): only a first word ending in `.exe` was run directly; `notepad++` went to `cmd.exe /c <command>`, and the start (`buildCommandLine` / Go `exec`) escaped `<command>` as one argument: `cmd.exe /c "notepad++ \"<file>\""`. `cmd.exe` does not understand `\"`, so Notepad++ received `"<file>\"`. The defect is older than CRP-371 / BUG-407 (it exists since the explorer-token dispatch, CRP-343).

## 2. Gate 0 Contract
### Target State
A command whose first word resolves to an `.exe` runs that program directly with its arguments, also asynchronously; a `cmd.exe /c|/k` command line reaches `cmd.exe` unescaped, so quoted arguments arrive intact.

### Invariants and Exit Criteria
- Go unit tests for the command line (raw for `cmd.exe /c|/k`, escaped for every other program) pass; `go vet`, `gofmt` clean; existing Go tests pass.
- Live test: ShowRules "Edit" and the export Notepad++ buttons open exactly the file.

### Explicit Non-Goals
- No change of the route decision (`routeDecision`), the elevation policy or the ShowRules page.
