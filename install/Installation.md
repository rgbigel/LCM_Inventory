# LCM_Inventory Operational Installation & Lifecycle Runbook

Module: install/Installation.md  
Purpose: Authoritative 7-phase operational installation, configuration, health verification, update, and rollback runbook for LCM_Inventory.  
Path: LCM_Inventory/install/Installation.md  
Authors: Rolf, LCM_AI Engine, Claude  
Version: 11.0.0  
Status: Authoritative Standard  
Date: 2026-12-31 14:05:33

---

## 1. Operational Overview

`LCM_Inventory` is the central configuration management, proposal ledger, tool catalog, and review dispatch engine of the Lifecycle Model (LCM) multi-repository architecture. This runbook establishes the normative 7-phase procedural lifecycle conforming to `RULE-DOC-004`.

```mermaid
graph TD
    P1["Phase 1: Prerequisites & Environmental Dependencies"] --> P2["Phase 2: Target Destination Layout & Directory Topology"]
    P2 --> P3["Phase 3: Preflight System Health Checks"]
    P3 --> P4["Phase 4: Step-by-Step Deployment & Configuration"]
    P4 --> P5["Phase 5: Post-Deployment Verification & Smoke Tests"]
    P5 --> P6["Phase 6: Ongoing Servicing & Version Parity Runbook"]
    P6 --> P7["Phase 7: Rollback & De-provisioning Procedures"]
```

---

## Phase 1: Prerequisites & Environmental Dependencies

Before deploying or initializing `LCM_Inventory`, verify the following host and runtime dependencies:

1. **Operating System**: Windows 11 (64-bit) or Windows Server 2022+.
2. **PowerShell Engine**: PowerShell 7+ (`pwsh.exe`) required. Windows PowerShell 5.1 is permitted only for backwards-compatible batch launcher shims (`Cmd/*.cmd`).
3. **Execution Privilege**: Normal non-elevated user session by default (`RULE-ELEV-001`). Administrative elevation is strictly delegated to designated elevation wrappers (`Invoke-ElevatedDaemon.ps1`, `Elevate-Runner.ps1`).
4. **Git Version Control**: `git.exe` 2.40+ registered in `$env:PATH`.
5. **Beyond Compare 5**: Beyond Compare 5 installed at `C:\Program Files\Beyond Compare 5\BCompare.exe` (required for BCR review gating).
6. **Network & Daemon Port**: Local loopback TCP port `9876` unblocked for the LCM Desktop REST Bridge Daemon.
7. **Optional Cloud Ingress**: Google Drive for Desktop mapped to `D:\GDrive` for external Gemini Cloud Inbox intake (`D:\GDrive\LCM\INBOX`).

### VS Code Insiders Extensions

| Extension | Needed for | Install |
|:---|:---|:---|
| `bierner.markdown-mermaid` | Mermaid diagrams in the Markdown preview of the operator's editor | `code-insiders --install-extension bierner.markdown-mermaid` |
| `anthropic.claude-code` | Claude Code, an AI host of LCM | `code-insiders --install-extension anthropic.claude-code` |
| `ms-vscode.powershell` | the PowerShell tools | `code-insiders --install-extension ms-vscode.powershell` |
| `ms-python.python`, `ms-python.vscode-pylance` | the Python tools (default language for new tools) | `code-insiders --install-extension ms-python.python` (and `.vscode-pylance`) |
| `golang.go` | the DO daemon (`src/do`) | `code-insiders --install-extension golang.go` |

The separate preview window (`OpenInIdePreview`) draws Mermaid without an extension of its own (seen 2027-01-01).

### External Tools (CRP-345)

Every external executable that LCM code invokes is listed here. `tools/Test-LcmExternalToolDocumentation.ps1` compares the executables named in LCM code (`LCM_*` repositories) and in `config/tool_intents.json` with the four tables below and reports every name that appears in none of them. Paths and versions were read on 2026-11-18 00:00:00.

Third-party and LCM tools:

| Executable | Path | Version | Purpose / used by |
|:---|:---|:---|:---|
| `AutoHotkey64.exe` (`AutoHotkey.exe`) | `D:\Tools\AutoHotkey\v2\AutoHotkey64.exe` | 2.0.26 | Registered AHK atoms only (`Invoke-LcmAhkAtom`): Macrium Browse Image dialog, Beyond Compare tab atom |
| `BCompare.exe` | `C:\Program Files\Beyond Compare 5\BCompare.exe` | 5.2 | BCR visual review (`_LCM` profile) |
| `Reflect.exe` | `C:\Program Files\Macrium\Reflect\Reflect.exe` | 10.0.8989 | Mounting the daily baseline image (elevated mount worker) |
| `Everything.exe` | `D:\Tools\Everything 1.5a\Everything.exe` | 1.5.0.1424b | File index for `es.exe` |
| `es.exe` | `D:\Tools\Everything 1.5a\es.exe` | 1.1.0.30 | File-name and content search (`Search-Everything.ps1`, RULE-EFF-007) |
| `notepad++.exe` | `C:\Program Files\Notepad++\notepad++.exe` | 8.9.8.1 | Document editing from the Control Hub (CRP-354) |
| `pwsh.exe` | `D:\Tools\PowerShell\7\pwsh.exe` | 7.7.0 | All PowerShell tools |
| `git.exe` | `D:\Tools\SCOOP\shims\git.exe` (Scoop shim) | 2.40+ | Version control |
| `python.exe` | `.venv\Scripts\python.exe` | 3.14 | Python tools (catalog and ledger sync) |
| `code.exe` (`code.cmd`) | `D:\Tools\Microsoft.VisualStudioCode\bin\code.cmd` | current | Editor launch (`/open_editor`) |
| `gh.exe` | `C:\Program Files\GitHub CLI\gh.exe` | current | GitHub CLI |
| `PsExec.exe` | `D:\WSCC4\SysInternals Suite\PsExec.exe` | 2.43 | Sysinternals |
| `accesschk.exe` | `D:\WSCC4\SysInternals Suite\accesschk.exe` | 6.15 | Sysinternals, ACL checks |
| `do.exe` | `LCM_Inventory\DoT\do.exe` | LCM build | DO gateway client and daemon (port 9876); the client runs a command locally or routes it to the daemon (CRP-361, `do -explain` shows the route) |

Windows components (part of Windows 11, no separate installation):

| Executable | Purpose |
|:---|:---|
| `cmd.exe` | Batch launchers |
| `powershell.exe` | Legacy launcher shims only |
| `explorer.exe` | Shell, non-elevated token source |
| `notepad.exe` | Legacy help display |
| `icacls.exe`, `takeown.exe` | ACL repair |
| `reg.exe`, `setx.exe` | Registry and environment |
| `runas.exe` | Elevation helper |
| `robocopy.exe` | File copy |
| `reagentc.exe`, `bcdedit.exe`, `diskpart.exe`, `powercfg.exe` | System configuration |
| `msiexec.exe`, `wmic.exe`, `schtasks.exe` | Installation, inventory, scheduled tasks |
| `wt.exe` | Windows Terminal |
| `msedge.exe` | Headless printing (RULE-DSP-007); headless DOM of the displays for `lcm_display_contract_check.py` (CRP-390) |

Referenced, not invoked (process names that code matches or reports, never starts):

| Executable | Reference |
|:---|:---|
| `ntoskrnl.exe` | Kernel image named in diagnostics |
| `vdsldr.exe` | Virtual Disk Service loader process |

Registered for documentation (named in LCM code; whether each is invoked or only referenced, and its path and version, are still to be recorded):

| Executable | Status |
|:---|:---|
| `onedrive.exe`, `setuphost.exe`, `windowsupdatebox.exe` | to classify |
| `foldertimeupdate.exe`, `rainmeter.exe`, `winaerotweaker.exe`, `nircmd.exe`, `powertoys.exe`, `xyplorer.exe`, `ntfslinksview.exe`, `lnkanalyser.exe`, `volumeid.exe` | to classify and document |
| `chrome.exe`, `firefox.exe`, `zen.exe`, `agy.exe`, `insiders.exe`, `ide.exe` | to classify |

### Browser Extension LCM Display Tabs (CRP-414)

Prerequisite for bringing an already open display tab to the front (without it a second open of a display opens a
new tab; nothing fails). GoodMorning reports a missing or inactive extension as an attention item. The browser is
the Windows default browser; LCM does not choose one.

| Default browser | Install route | Signing | Fallback |
|:---|:---|:---|:---|
| Zen, Firefox (Firefox-based, policy engine) | `LCM_Inventory\tools\lcm_browser_extension.py install --confirm` writes `distribution\policies.json` of the browser's install folder (force-installed from `LCM_Inventory\data\artifacts\extensions\lcm-display-tabs.xpi`), then restart the browser once | unsigned: the policy locks `xpinstall.signatures.required` to false (honoured where the build has `MOZ_REQUIRE_SIGNING` false, e.g. Zen 1.27b; release Firefox needs a signed file: `web-ext sign`, operator's Mozilla account) | new tab |
| Edge, Chrome (Chromium) | `lcm_browser_extension.py install --browser edge` builds the Chromium variant (Manifest V3) and prints the one-time steps: `edge://extensions`, developer mode on, "Load unpacked", folder `LCM_Inventory\data\artifacts\extensions\chromium\lcm-display-tabs` (off-store extensions install by policy only on managed machines) | not needed for "Load unpacked" | new tab |

Check: `lcm_browser_extension.py status` (installed and active in the default browser's profile; when Edge is the default browser or has an open window, also loaded and enabled in an Edge profile; connected to the daemon).
Remove: `lcm_browser_extension.py uninstall --confirm` (removes only the LCM entries of the policy file; the file
before the first change is kept as `policies.json.lcm-backup`), then restart the browser.

---

## Phase 2: Target Destination Layout & Directory Topology

`LCM_Inventory` enforces a clean separation between public entrypoints, internal execution modules, configuration manifests, and persistent data:

```
LCM_Inventory\
├── Cmd\                               # Public Windows Batch trampolines / launcher shims
│   ├── ShowCM.cmd                     # Launch LCM Control Hub
│   ├── ToolExplorer.cmd               # Launch Tool Explorer
│   └── SyncGeminiInbox.cmd            # Ingest external inbox items
├── tools\                             # Direct PowerShell operational scripts
│   ├── Show-LcmControl.ps1            # Control Hub launcher
│   ├── Show-ToolsExplorer.ps1         # Tool Explorer launcher
│   ├── Sync-LcmCatalogMacros.ps1      # Catalog-to-macro synchronizer (CRP-280)
│   ├── Process-LcmInbox.ps1           # Two-phase inbox intake processor (CRP-263)
│   └── Test-DocumentationCompleteness.ps1 # Doc auditor (CRP-267)
├── modules\                           # Reusable PowerShell modules
│   ├── ProposalManager.psm1           # Ledger and lifecycle governance
│   ├── InboxWatcher.psm1              # Two-phase inbox acknowledgement engine
│   ├── RepositoryIndexManager.psm1    # Multi-repo index manager
│   └── LcmDaemon\                     # REST Bridge Daemon module
├── config\                            # Configuration manifests
│   ├── tool_catalog.json              # Authoritative catalog of tools and macros
│   └── config.json                    # Workspace environment baseline settings
├── data\                              # Governed persistent evidence and stores
│   ├── proposals\proposals.db       # Canonical proposal ledger
│   ├── inbox_ack\                     # Two-phase inbox acknowledgement records
│   └── logs\lcm\                      # Audit execution logs
├── install\                           # Operational runbooks (RULE-DOC-004)
│   └── Installation.md                # This authoritative runbook
└── tests\                             # Automated Pester test suites
```

---

## Phase 3: Preflight System Health Checks

Run the preflight health checks to ensure environmental readiness prior to staging:

```powershell
# 1. Verify PowerShell 7+
if ($PSVersionTable.PSVersion.Major -lt 7) {
    throw "Preflight Failure: PowerShell 7+ (pwsh) is required. Current: $($PSVersionTable.PSVersion)"
}

# 2. Verify Git accessibility
git --version
if ($LASTEXITCODE -ne 0) { throw "Preflight Failure: git.exe is not accessible." }

# 3. Verify Beyond Compare 5 installation
$bcPath = "C:\Program Files\Beyond Compare 5\BCompare.exe"
if (-not (Test-Path -LiteralPath $bcPath)) {
    Write-Warning "Beyond Compare 5 not found at $bcPath. BCR review gating will fail closed until installed."
}

# 4. Verify Local REST Daemon Port 9876 is free
$portInUse = Get-NetTCPConnection -LocalPort 9876 -ErrorAction SilentlyContinue
if ($null -ne $portInUse) {
    Write-Host "Port 9876 currently occupied by PID: $($portInUse.OwningProcess)" -ForegroundColor Yellow
}
```

---

## Phase 4: Step-by-Step Deployment & Configuration

Follow these steps to deploy and configure `LCM_Inventory`:

1. **Clone or Verify Workspace Location**:
   Ensure `LCM_Inventory` is located at `LCM_Inventory`.
   ```powershell
   Set-Location 'LCM_Inventory'
   ```

2. **Verify Shared Rule Link**:
   Verify `.agents` is the relative directory symlink to the canonical hub (`..\LCM_AI\.agents`, RULE-REV-008 item 7) and the rules are reachable through it (`LCM_Inventory/tools/Repair-LCMRules.ps1 -All` creates missing links):
   ```powershell
   Test-Path '.agents/rules/InvariantRules.md'
   ```

3. **Validate Tool Catalog Manifest**:
   Audit the integrity of `config/tool_catalog.json`:
   ```powershell
   pwsh -File tools/Test-ToolCatalog.ps1
   ```

4. **Synchronize Show* Command Macros**:
   Ensure all active catalog Show* tools are reflected in `.agents/rules/macro-definitions.md`:
   ```powershell
   pwsh -File tools/Sync-LcmCatalogMacros.ps1
   ```

5. **Ensure Runtime Data Directories Exist**:
   ```powershell
   $dirs = @('data/proposals', 'data/inbox_ack', 'data/logs/lcm', 'scratch')
   foreach ($d in $dirs) {
       if (-not (Test-Path $d)) { New-Item -ItemType Directory -Path $d -Force | Out-Null }
   }
   ```

---

## Phase 5: Post-Deployment Verification & Smoke Tests

Verify system health and component integrity through standard test commands:

1. **Execute LCM Readiness Test**:
   ```powershell
   pwsh -File tools/Show-LCM_Readiness.ps1
   ```

2. **Run Automated Test Suite (Pester)**:
   ```powershell
   Invoke-Pester -Path tests/ -Output Detailed
   ```

3. **Verify Tool Catalog Synchronizer**:
   ```powershell
   pwsh -File tools/Sync-LcmCatalogMacros.ps1 -SubAction Validate
   ```

4. **Verify Documentation Completeness**:
   ```powershell
   pwsh -File tools/Test-DocumentationCompleteness.ps1 -Repositories LCM_Inventory
   ```

5. **Control Hub Smoke Test**:
   ```powershell
   pwsh -File tools/Show-LcmControl.ps1 -NoLaunch
   ```

---

## Phase 6: Ongoing Servicing & Update Runbook

When servicing `LCM_Inventory` or pulling updates:

1. **Working Tree Cleanliness**:
   Ensure no uncommitted changes exist prior to pulling:
   ```powershell
   git status --short
   ```

2. **Major Version Parity (`RULE-DOC-005`)**:
   When transitioning major versions ($M.Y.Z$), ensure version parity across headers, manifests, and DOX blocks:
   ```powershell
   # Check version alignment across modules and tools
   Get-ChildItem -Recurse -Filter '*.psm1' | Select-String -Pattern 'Version:\s*([0-9]+\.[0-9]+\.[0-9]+)'
   ```

3. **Tool Catalog Refresh**:
   Whenever adding new tools or updating parameter contracts:
   ```powershell
   pwsh -File tools/Update-ToolCatalog.ps1
   pwsh -File tools/Sync-LcmCatalogMacros.ps1
   ```

4. **Log Rotation & Pruning**:
   Audit logs in `data/logs/lcm/` older than 30 days may be compressed into archives. Never delete the current active session log.

---

## Phase 7: Rollback & De-provisioning Procedures

If deployment or updates encounter critical regressions:

1. **Stop Background Daemons & Watchers**:
   ```powershell
   Get-Process -Name pwsh | Where-Object { $_.CommandLine -like '*Show-LcmDaemon.ps1*' -or $_.CommandLine -like '*Sync-GeminiInbox.ps1*' } | Stop-Process -Force
   ```

2. **Clean Scratch State**:
   ```powershell
   if (Test-Path 'scratch') {
       Remove-Item -Path 'scratch/*' -Recurse -Force -ErrorAction SilentlyContinue
   }
   ```

3. **Revert Uncommitted File Changes**:
   ```powershell
   git restore .
   git clean -fd -e data/proposals/ -e data/inbox_ack/
   ```

4. **Preservation Invariant**:
   Never purge or wipe `data/proposals/proposals.db` or `data/inbox_ack/` during uninstallation or rollback; these contain permanent governance receipts and lifecycle state.
