# Specification: BUG-421

Module: docs/Proposals/421_BUG-Admin-trampolines-loop-because-DO-elevated-runs-no/Specification BUG-421.md  
Purpose: BUG: Admin trampolines loop because DO -elevated runs non-elevated  
Path: LCM_Inventory/docs/Proposals/421_BUG-Admin-trampolines-loop-because-DO-elevated-runs-no/Specification BUG-421.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-21 13:34:13

```yaml
CRP-ID: BUG-421
Title: BUG: Admin trampolines loop because DO -elevated runs non-elevated
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-21 13:25:12
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
Severity: High
Root-Cause: an admin trampoline dispatched itself (no elevated atom) with -elevated; the daemon ran it non-elevated by policy, so it dispatched itself again without end
```

---

## 1. Executive Summary & Intent

Operator 2026-12-21: `GoAdm` typed in a command window opened new terminal windows in an endless loop; register the
BUG and fix both causes immediately.

Root cause (verified after registration; it replaces the first hypothesis "the daemon runs non-elevated", which was
retired: the daemon is started by the logon task `LCM_DesktopDaemon_rgbig` with RunLevel Highest, and the
non-elevated verdicts came from the elevation policy, not from the daemon token):

1. **Silent downgrade.** `do.exe -elevated` grants nothing by itself (CRP-343). The daemon elevates only a command that
   names an elevated atom of an admin tool; every other request ran non-elevated without notice, although `do -h`
   said "Dispatches with Administrator elevation" (DO log: `reg add` 13:09:56 and `GoAdm.cmd` 13:16:07, both
   `Elevated: false`).
2. **Self-dispatch.** The generated trampoline of every admin tool (101 files in `LCM_Inventory/DoT`) checked
   `net session` and, when not elevated, dispatched itself (`do.cmd -Command "%~nx0 %*" -Elevated`). The trampoline
   is no elevated atom, so the daemon ran it non-elevated, `net session` failed again, and the trampoline dispatched
   itself again: an endless chain of new windows. The elevated atom is the tool script (`GoAdm.ps1`), which the
   daemon does elevate (`/api/elevation/verify`: fast path, elevated atom `lcm_tools/tools/goadm.ps1`).

## 2. Gate 0 Contract

### Target State

- A request with `-elevated` runs elevated or is refused with its reason and exit code 1; it never runs
  non-elevated (daemon and client, both execution modes).
- An admin trampoline dispatches its tool (the elevated atom), never itself, and ends with the exit code of that
  dispatch; no trampoline can start a chain of windows.

### Invariants and Exit Criteria

- CRP-343 elevation policy unchanged: elevation is still decided only from the policy (no client-side grant).
- Non-elevated DO calls unchanged (`do -daemon -sync whoami` still runs).
- `go vet`, `gofmt`, `go test` green; `Update-ToolCatalog.ps1` parses; every `DoT/*.cmd` passes the CMD structure
  check (ASCII, CRLF, `@echo off`).
- Dry run of every admin trampoline against `/api/elevation/verify`: each dispatch is granted or refused, none loops.
- Live: a refused trampoline started non-elevated prints the reason, exits 1 and opens no window.
- Main documentation updated in place (Implementation section 3.7, Requirements REQ-WINV-016, security document
  section 2.2).

### Explicit Non-Goals

- No change to the elevation policy rules of CRP-343 or to tool admin levels in the catalog.
- No elevation route for programs outside the catalog (for example `reg.exe`).
- No further correction of the stale sections of the security document beyond the trampoline and daemon items of
  section 2.2 (registered with the documentation correction of CRP-382).
- The Caps Lock Scancode Map, the operator task that surfaced this BUG, stays an operator task outside LCM.
- The Caps Lock `Scancode Map`, the operator task that surfaced this BUG, stays an operator task outside LCM.

## 3. Open Items

1. `TestExternalTools.cmd`: admin level 3 in the catalog, but `Test-ExternalTools.ps1` has no elevated intent, so its
   elevated dispatch is refused (now with a clear error instead of a loop). Catalog decision needed: lower the
   level or mark the intent elevated. -> carried into CRP-373 (BUG-421, 2026-12-21 00:00:00)
2. `Export-LcmElevationPolicy.py` reports pre-existing catalog violations
   (`non-admin-tool-invokes-elevated-atom`: `Show-Actions.ps1`, `Show-LastLog.ps1` -> `Invoke-InteractiveDesktop.ps1`;
   `Show-LcmDaemon.ps1` -> `LcmDesktopDaemon.ps1`); not caused by this BUG. -> carried into CRP-373 (BUG-421, 2026-12-21 00:00:00)
3. The refusal message repeated the verdict suffix `: runs non-elevated` after `refused, nothing was run`. DONE
   (BUG-421, 2026-12-21 00:00:00): `elevationRefusal` drops the suffix.
