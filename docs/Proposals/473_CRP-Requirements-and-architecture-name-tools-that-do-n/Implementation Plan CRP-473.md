# Implementation Plan: CRP-473 - Requirements and architecture name tools that do not exist

Date: 2026-12-29 14:28:22

Documents only (operator 2026-12-29: "Change documents only"), so "build" was not an option: each name is renamed to
the existing tool, marked planned, or dropped with its text kept (RULE-DOC-008).

| Name in the documents | Decision |
|:---|:---|
| `Test-WorkspaceReadiness.ps1` | renamed: `Test-GeneralReadiness.ps1` (`Test-RepoReadiness.ps1` for right-side edits) |
| `Invoke-BeyondCompareReview.ps1` | renamed: `Invoke-MacriumBcrReview.ps1` |
| `RR.ps1` | alias removed; `Submit-ReviewResult.ps1` stays |
| `Invoke-WorkspaceAudit.ps1` | renamed: `Invoke-LCM_Audit.ps1` |
| `Create-WorkspaceBaseline.ps1` | renamed: `Create-LCM_Baseline.ps1` |
| `Test-WorkspaceDrift.ps1` | renamed: `Test-LCM_Drift.ps1` |
| `WorkspaceCM.psm1` | renamed: `LCM_CM.psm1` with its function names |
| `LcmDesktopDaemon.ps1` | renamed: DO daemon (`DoT/do.exe`, `src/do`) |
| `Show-Tools.ps1` | renamed: `Show-ToolsExplorer.ps1` |
| `Show-Atoms.ps1` | renamed: `Show-Atoms.py` |
| `LCM_Inventory/Cmd/` | renamed: `LCM_Inventory/DoT/` |
| `TablePrintAtom.js`, `StrictDOXHeaderParser.ps1`, `DaemonActionController` | diagram examples named by function |
| `Invoke-LCMOnboardRepo.ps1`, `LCMOnboarding.psm1` | kept, marked not present: planned under CRP-298 (RULE-CTX-002) |
| `Invoke-LCMUpdate.ps1` | **dropped**, with the second sentence of LCM-REQ-011 and Architecture section 6 |
| `Show-Contracts.ps1`, `Show-Interfaces.ps1`, `Show-Modules.ps1` | **dropped**: REQ-WINV-007/008, REQ-TOOL-001..003 |
| `Sync-IgnoredRepositories.ps1`, `LcmDaemonCore.psm1` | **dropped** (implementation table rows) |

Files: `docs/Architecture.md`, `Requirements.md`, `Implementation.md` of LCM_AI; `docs/Requirements.md` of
LCM_Inventory and of LCM_Shared.
