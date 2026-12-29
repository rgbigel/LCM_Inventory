# Implementation Specification: Security & Atomic Elevation Architecture in LCM

Module: docs/Implementation of Security in LCM.md  
Purpose: Comprehensive technical specification of the Atomic Elevation Architecture, Security Gateway, privilege boundaries, and access controls in the Lifecycle Model (LCM).  
Path: LCM_Inventory/docs/Implementation of Security in LCM.md  
Authors: Rolf, Claude, LCM_AI Engine  
Version: 11.0.0
Status: Authoritative Implementation Specification  
Date: 2026-12-29 18:45:17  

---

## 1. Executive Summary & General Goals

The **Lifecycle Model (LCM)** governs multi-repository workspaces where developers, automated background processes, and AI coding assistants collaborate. Because certain operations require administrative operating system privileges (such as persisting machine-wide telemetry to `HKLM`, mounting virtual disk images, or reconfiguring system services), LCM enforces an **Atomic Elevation Architecture** that balances system security, developer velocity, and human transparency.

```mermaid
flowchart TD
  subgraph StandardUser ["Standard User Integrity Context (Session 1)"]
    CLI["CLI / Terminal (pwsh.exe)"]
    Tool["Invoke-MacriumDailyBcrBaseline.ps1"]
    BC["Beyond Compare 5 (BCompare.exe)"]
    Hub["Control Hub UI (Browser)"]
  end

  subgraph ElevatedDaemon ["Elevated DO daemon (127.0.0.1:9876)"]
    Daemon["DoT/do.exe daemon (logon task, RunLevel: Highest)"]
    Gateway["Caller key + elevation policy (auth.go, elevation.go)"]
    Atom["Elevated atom process (e.g. Set-LcmMachineRegistry.ps1)"]
  end

  subgraph DataTier ["Non-elevated data service (127.0.0.1:9877)"]
    DataSvc["lcm_data_service.py (read-only views)"]
  end

  subgraph MachineOS ["Machine State & Protected Resources"]
    HKLM["HKLM:\SOFTWARE\LCM\*"]
    VHDX["Mounted Macrium Baseline (F:-I:)"]
  end

  CLI --> Tool
  Tool -->|"1. Fast-Path Inspection (Read-Only)"| HKLM
  Tool -->|"2. POST /execute (elevated atom)"| Daemon
  Daemon --> Gateway
  Gateway -->|"Elevated atom of an admin tool"| Atom
  Atom -->|"3. Atomic Write"| HKLM
  Atom -->|"Mount image"| VHDX
  Tool -->|"4. Launch Un-Elevated Review"| BC
  Hub -->|"/data/<view>"| Daemon
  Daemon -->|"X-LCM-Key, explorer token"| DataSvc
```

### Core Security Invariants

1. **Principle of Least Privilege (`RULE-ELEV-001`)**:
   - Normal workspace interactions—including Git operations, proposal lifecycle management, script execution, and test runs—must execute in a standard, un-elevated user context.
2. **Anti-GUI Poisoning Invariant**:
   - Graphical User Interface (GUI) applications—specifically diff tools like Beyond Compare (`BCompare.exe`), code editors (Notepad++, VS Code), and web browsers—must **never** run under an elevated administrator token.
   - *Rationale*: Running GUIs elevated triggers Windows User Interface Privilege Isolation (UIPI), breaking drag-and-drop from Windows Explorer. Furthermore, files created or edited by an elevated GUI inherit `Administrators` ownership and restricted ACLs, poisoning normal developer git workflows.
3. **Atomic Elevation Principle (`RULE-ELEV-007`)**:
   - When a composite orchestration script (such as `Invoke-MacriumDailyBcrBaseline.ps1`) requires a privileged action, elevation must **never** be widened to the parent process.
   - Elevation is strictly confined to the specific **atomic operation** (e.g., writing one machine registry key or mounting an image). The parent orchestration script and all spawned review GUIs remain 100% un-elevated.
4. **Single-Hive Machine Registry Authority**:
   - Machine telemetry resides exclusively in `HKLM:\SOFTWARE\LCM\*` (or machine environment variables under `HKLM\SYSTEM\CurrentControlSet\Control\Session Manager\Environment`).
   - Ad-hoc redirection or fallback to `HKCU` is strictly prohibited. If machine registry access is denied, the operation must fail transparently or report a gap rather than silently writing to user hives.
5. **Prohibition of Opaque UAC Prompts (`RULE-ELEV-005`)**:
   - The human operator must **never** be presented with an obscure `-EncodedCommand <base64>` in a Windows UAC elevation consent dialog.
   - All elevated invocations must target named, human-readable script files with transparent, visible arguments (e.g. `pwsh.exe -File tools/Set-LcmMachineRegistry.ps1 -KeyPath ...`).

---

## 2. Privilege Architecture & Integrity Tiers

LCM divides workspace execution into three distinct privilege tiers:

| Tier | Component | Process Token | Primary Responsibilities |
| :--- | :--- | :--- | :--- |
| **Tier 1: Standard User Space** | CLI scripts, Antigravity IDE, `BCompare.exe`, Git, Browser Control Hub | Standard User (`rgbig`) | Daily development, diff reviews, proposal transitions, read-only baseline checks. |
| **Tier 2: Elevated DO Daemon** | `DoT/do.exe daemon` (Go, `src/do/`) | Elevated User (`rgbig` with `RunLevel: Highest`) | Listens on `http://127.0.0.1:9876`; authenticates callers by the per-boot key; runs a command elevated only when it names an elevated atom of an admin tool (`elevation_policy.json`, CRP-343), everything else with the explorer token; refuses an `-elevated` request it does not grant (BUG-421); starts the data service non-elevated (section 2.3). |
| **Tier 3: Standalone Elevated Atoms** | `Set-LcmMachineRegistry.ps1`, `LcmMacriumAtoms.psm1` | Elevated Child Process (`Start-Process -Verb RunAs`) | Fallback execution when daemon is offline or explicit out-of-band administration is required. Spawns with pre-launch banner and transparent CLI arguments. |

### 2.1 Daemon Lifecycle: Automated Logon Startup & Elevation Boundedness

To eliminate repetitive daily elevation confirmations while preserving least-privilege invariants:

1. **Automatic Logon Startup (`AtLogOn` Trigger)**:
   - The daemon is registered as a single-owner Windows Scheduled Task (`LCM_DesktopDaemon_$env:USERNAME`) configured with `RunLevel: Highest` and `LogonType: Interactive`.
   - When the operator logs into Windows, Task Scheduler launches `DoT\do.exe daemon -port 9876` (the PowerShell daemon `pwsh.exe -File tools/LcmDesktopDaemon.ps1 -Port 9876` only when `do.exe` is missing) under the user's administrative token **without triggering any interactive UAC consent prompts**.
   - This provides an immediately available, elevated local REST worker on `127.0.0.1:9876` from the moment the desktop session begins.
2. **Maintenance & Mid-Session Restarts**:
   - If the daemon is terminated for code updates, killed, or stopped via `POST /stop`, all orchestration tools continue functioning via:
     - **On-Demand Task Restart**: Standard user scripts can restart the elevated daemon at any time by invoking `Start-ScheduledTask -TaskName "LCM_DesktopDaemon_$env:USERNAME"` (which requires zero elevation prompts because the task definition is already approved).
     - **Direct Atom Fallback**: If the daemon port remains offline, scripts seamlessly fall back to Tier 3 standalone atom execution (`tools/Set-LcmMachineRegistry.ps1`), surfacing a single transparent UAC prompt.
3. **Bounded Recovery**:
   - The task definition includes bounded restart settings (3 retries with 1-minute intervals) to recover from transient crashes without spawning unconstrained runaway processes.

### 2.2 Universal Command Gateway (`lcm do`), Pure Trampolines & In-Script Self-Governance

To eliminate fragile, ad-hoc elevation boilerplate across hundreds of scripts:

1. **Pure Trampoline Architecture (`*.cmd`)**:
   - A trampoline (`LCM_Inventory/DoT/*.cmd`, generated by `Update-ToolCatalog.ps1`) holds no logic beyond launching
     its tool with all arguments (`%*`).
   - The trampoline of a tool with admin level 3 checks its token with `net session`; when not elevated it dispatches
     the tool itself (the elevated atom, never the trampoline) through `do.exe -elevated -noexit` (the elevated console
     stays open, RULE-ELEV-005) and ends with that exit code
     (BUG-421: a trampoline that dispatched itself ran non-elevated and dispatched itself again without end).
2. **Universal Parameter Serialization**:
   - `do.exe` (client) sends the command line as JSON (`command`, `elevated`, `sync`, `noExit`, `timeoutMs`) by HTTP POST to `/execute` on port 9876 with the daemon key (`X-LCM-Key`); PowerShell tools use `modules/LcmDoClient.psm1` (`Invoke-LcmDaemonCommand`). `Invoke-LcmAction.ps1` remains the target of the `run` trampoline.
   - The Go DO daemon decides elevation from `data/tools/elevation_policy.json` (exported from `tools.db` by `Export-LcmElevationPolicy.py`, CRP-343): a command that names an elevated atom of an admin tool runs elevated in Session 1, everything else with the explorer token; a request with `-elevated` that does not qualify is refused with its reason and exit code 1, never run non-elevated (BUG-421).
3. **Self-Sufficient In-Script Elevation Interception**:
   - When a PowerShell script (e.g. `Dismount-MacriumCurrentBaseline.ps1`) is executed directly via `pwsh.exe` without going through a trampoline, the script must not assume elevation or stall on unhandled UAC prompts.
   - The script body checks its current security token (`Test-IsAdmin`). If running un-elevated, it intercepts execution and automatically delegates itself to `lcm do <ToolName> @PSBoundParameters`, returning the exact exit code and streaming output transparently.

### 2.3 Loopback Data Service Boundary (:9876 -> :9877, CRP-382)

The live displays read their data from a second loopback listener with its own privilege and authentication model:

1. **Non-elevated start**: the elevated DO daemon starts `tools/lcm_data_service.py` through `DoT/lcmdataservice.cmd`
   with the operator's explorer token (medium integrity), on `127.0.0.1:9877` (override `LCM_DATA_SERVICE_PORT`;
   `serve --port <port> --daemon-port <daemon port>`). The service never holds the daemon's elevated token.
2. **Key-only access**: every request must carry the daemon's per-boot key in `X-LCM-Key`
   (`%LOCALAPPDATA%\LCM\do.key`, re-read when the file changes); requests with `Origin` or `Sec-Fetch-*` headers are
   refused with HTTP 403, so a web page cannot query the service. Pages read same-origin through the daemon's
   `/data/<view>` route, and the daemon presents its own key.
3. **Read-only**: only registered views are served (no SQL from the network); every query opens a short `mode=ro`
   connection.
4. **Lifecycle**: the daemon checks the service every 15 s and stops it on `/stop`; the service ends by itself when the
   daemon stops answering (3 checks, 20 s apart) or its code changes.

---

## 3. Detailed Control Flow & Code Mapping

### 3.1 Scenario A: Atomic Delegation via Elevated Desktop Daemon (Happy Path)

When an un-elevated tool needs to write machine telemetry, it delegates exclusively that atom to the elevated daemon.

```mermaid
sequenceDiagram
  autonumber
  actor User as Operator / Shell
  participant Tool as Invoke-MacriumDailyBcrBaseline
  participant Daemon as DO daemon :9876 (Elevated)
  participant Atom as Set-LcmMachineRegistry.ps1 (Elevated Atom)
  participant Reg as HKLM:\SOFTWARE\LCM
  participant BC as Beyond Compare 5

  User->>Tool: Execute (Un-elevated)
  Tool->>Reg: Get-LcmRegistryValue (Inspect ActMTimeStamp)
  Note over Tool,Reg: Value changed: write required
  Tool->>Tool: Verify 'Set-LcmRegistryValue' in $script:ElevatedOperations
  Tool->>Daemon: POST /execute { command: "pwsh -File Set-LcmMachineRegistry.ps1 -KeyPath ...", elevated: true, sync: true } (Invoke-LcmDaemonCommand, X-LCM-Key)
  Daemon->>Daemon: Key check; elevation policy: elevated atom of an admin tool
  Daemon->>Atom: Start elevated (own token)
  Atom->>Reg: Namespace check, Set-ItemProperty
  Daemon-->>Tool: HTTP 200 { status: 'COMPLETED', exitCode: 0 }
  Tool->>BC: Start-Process BCompare.exe /solo _LCM (Un-elevated)
  BC-->>User: Visual Diff Review Ready (0 UAC Prompts, Full Drag-Drop)
```

### 3.2 Scenario B: Daemon Offline / Direct Standalone Fallback

If the desktop daemon is unreachable, the tool delegates to the standalone transparent atom script.

```mermaid
sequenceDiagram
  autonumber
  actor User as Operator
  participant Tool as Orchestration Tool (Un-elevated)
  participant Atom as Set-LcmMachineRegistry.ps1
  participant UAC as Windows UAC Consent Dialog
  participant Reg as HKLM:\SOFTWARE\LCM

  Tool->>Tool: Detect Daemon Offline
  Tool->>Atom: Invoke-Item / Start-Process Set-LcmMachineRegistry.ps1 -KeyPath ...
  Atom->>Atom: Check ([WindowsPrincipal]::GetCurrent()).IsInRole(Administrator)
  Note over Atom: Process is Un-elevated
  Atom->>User: Output Pre-Launch Elevation Banner (RULE-ELEV-005)
  Atom->>UAC: Start-Process pwsh.exe -File "Set-LcmMachineRegistry.ps1" ... -Verb RunAs
  UAC-->>User: Displays Transparent Path: "tools/Set-LcmMachineRegistry.ps1"
  User->>UAC: Approve Elevation
  UAC->>Reg: Execute Set-ItemProperty in Elevated Atom Process
  Reg-->>Atom: Success
  Atom-->>Tool: Return Exit Code 0
```

---

## 4. Code Implementation Mapping

| Security Function | Implementation File | Architectural Role & Governing Rule |
| :--- | :--- | :--- |
| **Immutable Allowlist Declaration** | [`tools/Invoke-MacriumDailyBcrBaseline.ps1`](../tools/Invoke-MacriumDailyBcrBaseline.ps1#L26-L35) | Declares `$script:ElevatedOperations` with `-Option ReadOnly -Scope Script`. Prevents runtime tampering (`RULE-ELEV-007`). |
| **Namespace Legitimacy Gate** | [`tools/Invoke-MacriumDailyBcrBaseline.ps1`](../tools/Invoke-MacriumDailyBcrBaseline.ps1#L110-L125) | Validates `HKLM:\SOFTWARE\LCM\*` regex pattern; rejects any external target hive. |
| **Redundant Write Elision** | [`tools/Invoke-MacriumDailyBcrBaseline.ps1`](../tools/Invoke-MacriumDailyBcrBaseline.ps1#L126-L132) | Compares current registry value against desired value; skips elevation entirely if identical. |
| **Caller Authentication** | [`src/do/auth.go`](../src/do/auth.go), [`src/do/guard.go`](../src/do/guard.go) | Per-boot key `%LOCALAPPDATA%\LCM\do.key` in `X-LCM-Key` on state-changing routes; foreign browser origins and non-JSON bodies refused (CRP-343, BUG-347); no state-changing request is accepted without the key (CRP-452). |
| **Elevation Decision** | [`src/do/elevation.go`](../src/do/elevation.go) | `data/tools/elevation_policy.json` (exported from `tools.db`): elevated only for a command naming an elevated atom of an admin tool; an `-elevated` request it does not grant is refused (BUG-421); dry run `GET /api/elevation/verify`. |
| **Elevated Atom Execution** | [`tools/Set-LcmMachineRegistry.ps1`](../tools/Set-LcmMachineRegistry.ps1) (started by the daemon) | Runs elevated as its own process with transparent `-File` arguments; the daemon writes nothing in-process (`RULE-ELEV-005`). |
| **Data Service Boundary** | [`src/do/dataservice.go`](../src/do/dataservice.go), [`tools/lcm_data_service.py`](../tools/lcm_data_service.py) | Non-elevated start, key-only access, browser requests refused (section 2.3). |
| **Standalone Atomic Registry Atom** | [`tools/Set-LcmMachineRegistry.ps1`](../tools/Set-LcmMachineRegistry.ps1) | Self-contained, elevated worker script with structured CLI parameters, namespace validation, and pre-launch notification banner. |
| **Elevated Daemon Task Registration** | [`tools/Register-LcmDesktopDaemon.ps1`](../tools/Register-LcmDesktopDaemon.ps1#L168-L230) | Registers the `LCM_DesktopDaemon_<user>` Scheduled Task (`-RunLevel Highest`, action `DoT\do.exe daemon -port 9876`), elevating transparently if needed. |
| **Quality Gate Verification (Gate 6/6)** | [`tools/Test-GeneralReadiness.ps1`](../tools/Test-GeneralReadiness.ps1#L180-L245) | Static AST analysis certifying immutability (`-Option ReadOnly`), `.NOTES` documentation, anti-GUI poisoning, and catalog synchronization. |

---

## 5. Use Cases Covered and Verified

### UC-1: Un-Elevated Fast-Path Daily Baseline Verification
- **Scenario**: Operator executes daily morning routine (`Invoke-LCM_GoodMorning.ps1` or `Invoke-MacriumDailyBcrBaseline.ps1`).
- **Behavior**:
  - The tool checks mounted drive `H:` and queries `HKLM:\SOFTWARE\LCM\MacriumBaseline`.
  - Because it runs un-elevated, execution completes in **<300ms**.
  - Beyond Compare 5 opens instantly in standard user space.
  - Explorer drag-and-drop works seamlessly.

### UC-2: Transparent Machine Registry Persistence
- **Scenario**: A new Macrium baseline is generated or drive mapping changes, requiring machine telemetry update.
- **Behavior**:
  - `Invoke-MacriumDailyBcrBaseline.ps1` verifies the target key path is in `HKLM:\SOFTWARE\LCM\*`.
  - It checks `$script:ElevatedOperations` to confirm `Set-LcmRegistryValue` is authorized.
  - It sends `pwsh -File Set-LcmMachineRegistry.ps1 -KeyPath ...` to `http://127.0.0.1:9876/execute` (`Invoke-LcmDaemonCommand -Elevated -Sync`).
  - The daemon runs the elevated atom `Set-LcmMachineRegistry.ps1`, which writes `HKLM:\SOFTWARE\LCM\MacriumBaseline`.
  - Zero UAC prompts appear; the daemon logs the call to `data/logs/do/do_activity.log`.

### UC-3: Rejection of Unauthorized Registry Targets
- **Scenario**: A misconfigured script or malicious payload requests a write to `HKLM:\SAM` or `HKLM:\SYSTEM\CurrentControlSet\Services\...`.
- **Behavior**:
  - `Set-LcmMachineRegistry.ps1` evaluates the key path against the authorized patterns:
    `^(?i)HKLM:\\SOFTWARE\\LCM(?:\\[^\\]+)*$` and the machine environment key `HKLM:\SYSTEM\CurrentControlSet\Control\Session Manager\Environment`.
  - Any other path stops with `Security Exception: Registry path ... is outside legitimate LCM namespaces`; nothing is written.
  - A program outside the catalog (for example `reg.exe`) is never elevated by the daemon: an `-elevated` request for it is refused (BUG-421).

### UC-4: Eradication of Opaque `-EncodedCommand` UAC Dialogs
- **Scenario**: A tool or operator triggers out-of-band elevation via the daemon or CLI.
- **Behavior**:
  - The daemon elevates only a command that names an elevated atom (a script file of an admin tool); an `-EncodedCommand` names no atom, so it never runs elevated, and with `-elevated` it is refused with its reason (BUG-421).
  - Where an atom elevates itself (daemon offline, section 3.2), Windows UAC shows the transparent path of the script file rather than an encoded string.

### UC-5: Quality Gate Enforcement at AR Review
- **Scenario**: A developer introduces a new elevated script or attempts to make `$ElevatedOperations` mutable.
- **Behavior**:
  - `Test-GeneralReadiness.ps1` Gate 6 scans the repository.
  - If `$ElevatedOperations` is declared without `-Option ReadOnly` or `Constant`, the gate **FAILS**.
  - If the operation is not documented in `.NOTES` or the tool store (`tools.db`) lacks the matching `ElevatedOperations`, the gate **FAILS**.
  - No commit or review acceptance is permitted until parity is restored.

---

## 6. Limitations, Boundaries & Environmental Constraints

> [!WARNING]
> **Windows Task Scheduler Elevation Requirement**:
> An un-elevated user token cannot register a Scheduled Task with `RunLevel: Highest`. Executing `Register-LcmDesktopDaemon.ps1 -Install` will trigger a single transparent UAC prompt to allow Windows to register the task with administrative privileges. Once registered, the task starts automatically at logon with zero subsequent prompts.

> [!NOTE]
> **Headless & CI Environment Boundaries**:
> The Session 1 Desktop Daemon requires an interactive Windows desktop session. In headless CI pipelines or containerized testing environments:
> 1. Tests must execute in-process with mock registry providers, OR
> 2. The test runner must execute in an already-elevated runner container where `Set-LcmRegistryValue` executes directly in-process.

> [!IMPORTANT]
> **UAC Secure Desktop Boundary**:
> When a fallback elevation occurs via `Start-Process -Verb RunAs`, Windows transitions to the Secure Desktop. Automated AI agents cannot click or answer UAC prompts by Windows operating system security design. Therefore, the daemon architecture exists specifically to ensure daily routine operations never require interactive UAC prompts.

---

## 7. Deep Insights & Architectural Rationale

### Why Not Just Run the Tool Elevated?
A naive approach to resolving `Access is denied` on `HKLM` is to mark `Invoke-MacriumDailyBcrBaseline.ps1` with `"Admin": true`. However, this introduces catastrophic side-effects:
1. **Beyond Compare Poisoning**: When the parent script runs elevated, any child process spawned via `Start-Process` inherits the elevated administrator token. Beyond Compare 5 will run elevated. This breaks drag-and-drop between Windows Explorer and BCompare, alters file ownership of edited files to `BUILTIN\Administrators`, and triggers permission conflicts in normal git commits.
2. **UAC Fatigue & Delay**: Running the parent script elevated requires a UAC prompt every single time the morning routine or baseline check is run, slowing down fast-path validation from 200ms to several seconds of modal human intervention.
3. **Exploit Surface Expansion**: Running an entire orchestration script elevated grants administrative rights to every sub-module and parsing routine it invokes. Scoping privilege to an atomic worker isolates system risk to precisely the code that touches the registry.

### Why Immutability Matters (`New-Variable -Option ReadOnly`)
Declaring `$ElevatedOperations` as a normal array (`$ElevatedOperations = @(...)`) leaves the allowlist vulnerable to runtime modification:
- Malicious or buggy script logic could append arbitrary commands (`$ElevatedOperations += 'FormatDisk'`).
- Using PowerShell's engine-level `New-Variable -Name ElevatedOperations -Value (...) -Option ReadOnly -Scope Script -Force` enforces that any assignment attempt at runtime throws a non-catchable parser exception, guaranteeing that the approved set of operations cannot be manipulated after script initialization.

### 7.3 Routing Policy: External Tools vs. Internal Atoms
To maintain strict determinism across the boundary between external binaries and LCM atoms:

1. **External Third-Party Executables (`Reflect.exe`, `es.exe`, `BCompare.exe`, `PsExec.exe`)**:
   - The tool store `tools.db` catalogs external tools alongside scripts.
   - An external tool that needs administrative elevation (e.g. `Reflect.exe -u`) runs inside an elevated atom of an admin tool dispatched through the port 9876 daemon; the daemon never elevates an external program named directly (BUG-421).
   - Interactive GUI applications (`BCompare.exe`) dispatched by the daemon spawn in Session 1 desktop mode without inheriting elevated credentials unless explicitly authorized.
2. **Internal Module Atoms (Functions exported by `*.psm1`)**:
   - Pure, stateless PowerShell functions (such as `ConvertTo-LcmCandidateDrives`, `Get-MacriumBaselineState`, `Get-LcmMachineGitRoot`) remain in-process module atoms.
   - Callers import them directly via `Import-Module -Name ...` for instant execution without the latency of inter-process HTTP calls.
   - Standalone executable scripts (`*.ps1` files in `LCM_Inventory/tools/`) are the units routed through `lcm do`.

### 7.4 IDE PreToolUse Harness Architecture
Declarative prompt rules tell AI agents what they *should* do, but cannot physically block an unprompted file modification.
No IDE hook validates agent edits against the ledger today: `.agents/hooks.json` does not exist, and the Claude Code
hooks (`LCM_AI/.claude/settings.json`: `SessionStart`, `PostToolUse`) do not consult proposals. Unreviewed changes are
stopped at the review and commit gates instead (`Test-ReviewCommitGate.ps1`, `Complete-Review.ps1`, RULE-REV-001).


