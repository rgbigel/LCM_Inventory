# Specification: CRP-485

Module: docs/Proposals/485_CRP-One-set-of-logging-tools-for-all-tools-under-LCM/Specification CRP-485.md  
Purpose: One set of logging tools for all tools under LCM  
Path: LCM_Inventory/docs/Proposals/485_CRP-One-set-of-logging-tools-for-all-tools-under-LCM/Specification CRP-485.md  
Authors: rgbig, Claude  
Version: 11.0  
Status: In Review  
Date: 2026-12-30 08:48:01

```yaml
CRP-ID: CRP-485
Title: One set of logging tools for all tools under LCM
Scope: LCM_Inventory
Baseline-Version: 11.0
Author: rgbig, Claude
Date: 2026-12-30 08:48:01
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-30: all tools under LCM log through one set of tools in LCM_Shared, with its contracts and documentation amended there.
- Review: this Specification only (Plan and Walkthrough not written yet).

## 2. Gate 0 Contract
### Target State
Define the observable completed state this proposal will achieve.

### Invariants and Exit Criteria
Define the evidence that proves the target state while preserving applicable governance safeguards.

### Explicit Non-Goals
Define work intentionally excluded from this proposal. When this is ordinary,
evidently scoped work, the default Non-Goal applies: Cause no havoc; ask rather
than invent or infer, and avoid unnecessary complexity.

## Gate 0 draft (2026-12-30 08:48:04)

### Target State
Every tool under LCM logs through `LCM_Shared/Modules/Logging.psm1`; the module's contract and documentation in
LCM_Shared describe what it does, in the log format of RULE-PS-009.

### Steps
1. Restore Write-LogHeader, Write-TraceLog, Write-LogFinalStatus and Close-LogContext (present in d05f283, gone since
   2f72277, still listed by docs/LoggingUpgrade.md), aligned with RULE-PS-009, with tests.
2. Amend the contracts and documentation of LCM_Shared.
3. Move VolumeInventory to it first (it has no logging today), then the other tools group by group. About 90 local log
   function definitions exist, 53 of them Write-ToolLog.

### Invariants and Exit Criteria
Existing Write-Log callers keep working; no tool loses log content; tests of the shared module pass.

### Explicit Non-Goals
No change of what the tools do apart from how they log. Python, Go and script logs outside PowerShell are not decided.

### Earlier proposals
LCM_Shared/docs/LoggingConvergence-proposal.md (SM-20260813, pending review) and LoggingUpgrade.md are absorbed here.

## Analysis 2026-12-30 08:51:02

- Correction: five functions are gone since 2f72277 (Write-LogHeader, Write-TraceLog, Write-LogFinalStatus, Invoke-InteractiveLogOffer, Close-LogContext); Format-SessionLogFileName was added.
- Callers: only TimeStamper (Source/TimeStamper.ps1, Install/Installer.ps1, Install/Setup.ps1), which looks for the old folder SharedModules and fails at start. No caller of Invoke-InteractiveLogOffer. VolumeInventory calls none; the Write-TraceLog of DiskAssignmentStatus is its own.

## TimeStamper first (operator 2026-12-30 08:53:36)

- TimeStamper (repository and installed copy) fails at start today. Restoring the functions alone is not enough: the old calls pass -Context to Write-LogMessage and use the levels TRACE, OK, FINAL; the current function takes -LogFile and INFO, WARN, ERROR, DEBUG. The module must accept both forms.
- Onboarding gaps: folder name SharedModules in three scripts and two documents; self-elevation with powershell.exe in the installer, not needed for its targets; no AGENTS.md, no three documents, no version line.
- Log location (operator 2026-12-30 08:56:30): no logs in the user profile; C:\Temp is acceptable. Today Initialize-LogContext defaults to %TEMP% (in the profile); change its default to the TempRoot of PrivatePaths (C:\Temp).

## Carried on 2026-12-30 09:18:10

- The other tools (step 3 after VolumeInventory) and the question of logs outside PowerShell: carried to CRP-487.
