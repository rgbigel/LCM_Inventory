# App: 2 - DO Gateway Requirements

Module: docs/App#2-DOGateway/Requirements.md  
Purpose: Binding contract of the DO gateway (do.exe client and daemon execution).  
Path: LCM_Inventory/docs/App#2-DOGateway/Requirements.md  
Authors: Rolf, Claude  
Version: 11.0.2  
Status: Authoritative  
Date: 2027-01-01 09:48:32

---

Callers rely on these statements. Each has a test (see Implementation).

## Calls

- **REQ-DO-001 (switches)**: `do <command> [-sync] [-elevated] [-noexit] [-timeout <sec>] [-daemon] [-explain]`, also
  `-s -e -k -t`; `do status`, `do log`, `do -h`, `do -v`. Every other argument is part of the command.
- **REQ-DO-002 (exit codes)**: with `-sync` the exit code is that of the command. An asynchronous dispatch exits 0 when the
  command was started. A refused `-elevated`, a missing command and a daemon that cannot be reached exit 1.
- **REQ-DO-003 (output)**: `-sync` returns the command's standard output and error; without it only a `[DISPATCHED]` line. Output of a captured PowerShell run is UTF-8 (CRP-511).

## Route and elevation

### REQ-WINV-016: DO Gateway Route: Local Or Daemon (CRP-361)

- `do.exe` MUST run a command locally, with the caller's own rights and desktop, whenever that is enough; it MUST
  route through the daemon on port 9876 when the request comes from a browser page, when `-daemon` or `-elevated`
  is given, when the command names an elevated atom (the daemon decides elevation), when an elevated caller starts
  non-elevated work (de-elevation), or when a caller without a desktop needs a window.
- `do -explain` MUST show the chosen route and its reason without executing.
- A request with `-elevated` MUST run elevated or be refused with its reason and exit code 1; it MUST NOT run
  non-elevated (BUG-421).
- A generated admin trampoline MUST dispatch its tool (the elevated atom), never itself, in a console that stays open
  (RULE-ELEV-005) and comes to the foreground, and MUST end with the exit code of that dispatch (BUG-421).

- **REQ-DO-004 (elevation)**: the daemon alone decides elevation: only for an elevated atom in the list of an eligible tool
  and an administrator user. Only the script the command really runs counts (a script file, `pwsh ... -File` or `cmd /c`); it is started directly, so no shell reads the command text again (CRP-511). A request it does not grant runs non-elevated, unless `-elevated` asked for it: then it is
  refused and nothing runs. A daemon that is not elevated grants nothing.
- **REQ-DO-012 (kept permission, CRP-511)**: for a catalogued script the operator MAY keep the permission; it MUST hold
  only while the file is unchanged (SHA-256), MUST be removable from the Tool Explorer, and is written only by an
  elevated process.
- **REQ-DO-013 (agents, CRP-511)**: a known agent program on the caller chain MUST be activated by the operator to open
  the elevation dialog or to use kept and catalogued permissions; several agents on one chain need the right in each.
  Programs that are not agents are not restricted.
- **REQ-DO-011 (elevation on request, CRP-511)**: before a refusal of `-elevated`, an administrator at the screen is
  offered an elevated run of a command that runs a script file: LCM dialog, then the Windows elevation prompt. Consent
  MUST come from an elevated process; nothing is stored unless the operator keeps it (REQ-DO-012); a refused command is not offered again for one minute; composite commands, the sandbox and runs with nobody at the screen are never offered.
- **REQ-DO-005 (who may ask)**: a request that changes state MUST carry the daemon key (`X-LCM-Key`, new at every daemon
  start), come from no foreign origin and send a body as `application/json`; otherwise it is refused and logged.

## Daemon and time

- **REQ-DO-014 (Tool Explorer actions, CRP-529)**: the daemon MUST run add option, delete short name, cleanup, archive
  and rename through the governed action tool; Rename and Archive MUST change nothing while something refers to the
  script, unless the caller proceeds explicitly.
- **REQ-DO-015 (confirmed page actions, CRP-532)**: accept, delete (withdraw, also a list of items with one question) and publish asked by a page MUST run only
  after the operator confirmed with the dialog and the Windows elevation prompt; the daemon runs the tool itself.
- **REQ-DO-016 (confirm for AI callers, CRP-535)**: `/review/confirm` MUST allow a caller without an AI agent on its chain
  and MUST ask the operator otherwise.
- **REQ-DO-017 (session ticket, CRP-540)**: a ticket MUST be granted only by the dialog and Windows prompt, last at most
  12 h of wall-clock time, end when the Windows session is locked, live only in daemon memory and cover no agent process but the one that asked.
- **REQ-DO-006 (daemon not running)**: before a call that needs the daemon, `do` MUST start it and send the call once. It
  MUST NOT run such a call locally instead.
- **REQ-DO-007 (timeout)**: `-timeout` (default 30 s) never ends a `-sync` command by itself. Each time it passes, the
  operator is asked on the desktop; no answer or No keeps waiting; Yes ends the command and every process it started.
  Without a desktop the process tree is ended at once. A synchronous request without a time limit of its own uses 60 s.

## Interfaces

- **REQ-DO-008 (`/execute` request)**: JSON with `command` and optionally `sync`, `elevated`, `noExit`, `windowStyle`,
  `timeoutMs`; the same switches are accepted in an `options` block.
- **REQ-DO-009 (`/execute` answer)**: `status` is `COMPLETED`, `ERROR`, `DISPATCHED` or `REFUSED`, with `exitCode`,
  `stdout`, `stderr`, `durationMs`, `command`, `elevated`, `noExit`, `windowStyle` and `elevationDecision`.
- **REQ-DO-010 (log)**: every call is one line in `data/logs/do/do_activity.log` (time, command, route, caller, status,
  exit code, duration, elevation, decision); the last call is also in `last_do.json`.
