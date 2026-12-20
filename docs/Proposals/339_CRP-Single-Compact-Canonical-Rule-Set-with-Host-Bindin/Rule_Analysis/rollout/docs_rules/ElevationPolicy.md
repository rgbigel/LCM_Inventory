# Rationale: ElevationPolicy

Module: docs/Rules/ElevationPolicy.md  
Purpose: Rationale, history and examples of ElevationPolicy (non-normative; the normative text is `.agents/rules/ElevationPolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/ElevationPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/ElevationPolicy.md`, the rule file decides.

---

---
name: ElevationPolicy
description: Authoritative elevation governance enforcing least-privilege execution default, automated privilege-aware execution, runner delegation, and console persistence.
globs: "*"
---
# File: ElevationPolicy.md

Module: ElevationPolicy  
Purpose: Defines mandatory elevation, runner delegation, and privilege interception rules across all repositories.  
Path: .agents/rules/ElevationPolicy.md  
Authors: Rolf, LCM_AI Governance  
Version: 10.8.1  
Content-Since: 10.2.0  
Status: Authoritative Invariant Rule  
Date: 2026-12-19 20:30:54

---

## 1. Rule Overview & Core Invariants

Certain solution components (such as disk/volume inspectors, boot configuration tools, driver managers, and background service setters) require Windows Administrator privileges to access low-level operating system APIs (e.g. `bcdedit`, `fltmc`, `fsutil`, `Get-Partition`, `DiskPart`).

To maintain predictability, prevent hanging automated runners, and enforce documentation-to-code consistency across the workspace, the following rules are mandatory:

---

## 2. Normative Elevation Rules

### `RULE-ELEV-001` (Mandatory Elevation Metadata)
Repository-level elevation requirements are declared authoritatively via an `Elevation: Administrator` or `Elevation: User` line in the target repository's root `AGENTS.md` (or top-level manifest; absent defaults to `User`). The automated audit pipeline (`Invoke-LCM_Audit.ps1` / `Create-LCM_Baseline.ps1`) aggregates these declarations into `LCM_Inventory/data/inventory.json` (`ElevationRequired: true|false`). Tool-level elevation requirements are tracked authoritatively in the `tools.admin` column of `data/tools/tools.db` (`config/tool_catalog.json` serves strictly as a transitional fallback):
```json
{
  "ElevationRequired": true,
  "MinimumPrivilege": "Administrator",
  "ElevationReason": "Requires low-level access to bcdedit, fltmc volumes, and storage IOCTLs"
}
```
* If the repository does not require elevation, `ElevationRequired` `MUST` be `false`, `MinimumPrivilege` `"User"`, and `ElevationReason` `"Standard user execution"`.

### `RULE-ELEV-002` (Guarded Self-Elevation in Source Code)
Any script within `src/` or `Source/` that implements interactive self-elevation (`Start-Process pwsh -Verb RunAs`) `MUST` guard the elevation call with non-interactive detection:
1. `MUST` check whether the environment is interactive (`[Environment]::UserInteractive` and presence of console UI).
2. `MUST` support an explicit `-NoElevation` or `-ForceInProcess` switch to suppress UAC popups during automated test execution.
3. `MUST NOT` block headless CI/CD agents, IDE test adapters, or background runners on modal GUI UAC prompts.

### `RULE-ELEV-003` (Privileged Code Declaration & Anti-Drift)
Any code in `src/` or `Source/` utilizing privileged Windows commands (`bcdedit`, `fltmc`, `fsutil`, `Get-Partition`, `DiskPart`, `Add-BitLockerKeyProtector`, or `Verb RunAs`) `MUST` have `Elevation: Administrator` declared in its `AGENTS.md` (reflected in `inventory.json` as `ElevationRequired: true`, and in `data/tools/tools.db` as `tools.admin: 1` for individual tools).
* The quality gate `Assert-RepoElevationConsistency` validates source code against `AGENTS.md` and `MUST` fail if undeclared privileged code is detected in a repository lacking this declaration.

### `RULE-ELEV-004` (Automated Elevated Test Runner)
Every repository with `ElevationRequired: true` in `LCM_Inventory/data/inventory.json` `MUST` provide a standardized elevated test runner (`tools/Invoke-ElevatedTest.ps1`):
1. Automatically executes Pester tests in-process when the current session is already elevated.
2. When called from a standard user session, dispatches an elevated worker process (`Start-Process -Verb RunAs`), captures the test run, and writes structured JSON test evidence (`out/test_results.json`).
3. Quality gates `MUST` certify test passage based on the generated test evidence.

### `RULE-ELEV-005` (Elevated Console Non-Auto-Close Invariant)
When an interactive script or launcher delegates execution to an elevated console window (`Start-Process pwsh.exe ... -Verb RunAs` or `cmd.exe ... -Verb RunAs`), the spawned elevated window `MUST NOT` automatically close upon script completion.
1. The process invocation `MUST` include `-NoExit` (for `pwsh.exe`) or `/k` (for `cmd.exe`), or terminate with an explicit interactive completion prompt (`Read-Host "Press Enter to exit..."`).
2. This guarantees the operator can inspect output logs, execution summaries, and error diagnostics directly in the elevated terminal without premature window dismissal.
3. **Caller & Worker Notification Standard**:
   - The delegating caller (elevator) `MUST` explicitly display a structured pre-launch banner in the active terminal containing:
     - **Timestamp**: Current system timestamp (`yyyy-MM-dd HH:mm:ss`).
     - **Launch Method**: e.g. `Windows UAC Interactive Elevation (Start-Process -Verb RunAs)`.
     - **Target Script & Arguments**: Full executable/script path and parameters forwarded.
     - **Audit Log Path**: Destination log file where live execution telemetry is recorded.
     - **Window Mode Notice**: Clear indication that the elevated console will remain open upon completion per `RULE-ELEV-005`.
   - The elevated worker `MUST` output a clear completion notice upon finishing indicating that the window has been intentionally kept open for operator inspection.

### `RULE-ELEV-006` (Automated Privilege-Aware Tool Execution & Elevation Interception)
Ensure that any tool, script, or shorthand command requiring administrative privileges is never executed directly within a standard un-elevated user context. Instead, enforce automatic discovery and routing through the `do` Unified Tool Gateway (`LCM_Inventory\DoT\do.exe "<command>" [-elevated] [-sync]` or trampoline `do.cmd`), communicating with the background desktop daemon (`http://127.0.0.1:9876/execute`). Legacy runners (`Invoke-PrivilegedTool.ps1`, `Invoke-InteractiveDesktop.ps1`) are permanently retired.

Before executing any tool, script, or shorthand command, the AI agent or CLI launcher `MUST` perform the following validation sequence:
1. **Catalog & Schema Lookup**:
   - Query the authoritative tool catalog (`LCM_Inventory/data/tools/tools.db`, via discovery tools such as `Show-ToolIntents.ps1`; `config/tool_catalog.json` serves strictly as a transitional fallback) to resolve the target tool's metadata record.
   - Inspect whether the execution profile defines `"tools.admin": 1` (or `"Admin": true`).
2. **Context & Privilege Verification**:
   - Check whether the current runtime shell session holds elevated administrative rights (e.g. `([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)`).
3. **Execution Routing & Interception**:
   - **Standard Execution**: If the tool does **not** require admin rights (`tools.admin == 0` or unset), execute it directly in the current session.
   - **Elevated Interception & DO Gateway**: If `tools.admin == 1` and the current session is running under a standard un-elevated user context (or within an agent background shell), **do not** execute raw `pwsh` or `Start-Process -Verb RunAs` directly, as this causes silent non-interactive UAC deadlocks. Dispatched calls `MUST` route via the `do` Unified Tool Gateway:
     ```cmd
     LCM_Inventory\DoT\do.exe "<command>" -elevated -sync
     ```
   - **Automated Dispatch Pipeline**: `do.exe` and generated `.cmd` trampolines inspect the Session 1 Desktop Daemon on port 9876 and dispatch via `POST /execute` (`{ "command": "...", "elevated": true, "noExit": true }`), falling back to direct elevated process dispatch if the daemon is offline. Console windows launched via elevation `MUST` include `-NoExit` / `/k` per `RULE-ELEV-005`.

---

### `RULE-ELEV-007` (Caller Admin Dependency Disclosure & Anti-Staleness Invariant)
Whenever a tool, orchestrator, or workflow script (caller) invokes, relies upon, or delegates execution to an administrative tool (`"Admin": true`):
1. **Explicit Help Screen Disclosure**: The caller `MUST` declare this administrative dependency within its interactive `-h` / `-Help` usage reference screen (under a dedicated `PREREQUISITES:` or `ADMIN DEPENDENCIES:` section), notifying operators and agents that elevated execution or privileged worker delegation will be initiated.
2. **Header Documentation Alignment**: The caller `MUST` document the dependent admin tool in its script header block (`.DEPENDENCIES` in PowerShell, or header metadata in batch/Python scripts).
3. **Anti-Staleness Invariant (Vice Versa)**: When a caller is refactored, decoupled, or redesigned such that it no longer invokes or depends upon the administrative tool, the caller's `-h` / `-Help` output, `.DEPENDENCIES` comment block, and related documentation `MUST` immediately remove that administrative dependency reference to prevent false privilege assumptions and keep automation contracts accurate.

