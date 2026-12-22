# Documentation Gap Audit: Completed Items From 200

Module: data/analysis/doc-gap-audit-20261221.md  
Purpose: Decision list of completed / pushed CRPs and BUGs (id >= 200) whose commits changed functional code in a repository without a main-document change in that repository (RULE-DOC-011 (5)).  
Path: LCM_Inventory/data/analysis/doc-gap-audit-20261221.md  
Authors: Rolf, Claude  
Version: 1.0.0  
Status: Analysis evidence (regenerable)  
Date: 2026-12-21 14:15:53

## Method And Limits

- Scope: ledger `proposals.db`, items with id >= 200 in state `completed` or `pushed` (161 items).
- Commits: `git log --no-merges --name-only` of the root and every repository with `.git` directly below it; a commit belongs to every item ID its subject names (a commit naming several items counts for each).
- Functional code: `*.ps1 *.psm1 *.psd1 *.py *.go *.js *.html *.css *.cmd *.bat *.ahk` or files below `tools/ modules/ src/ assets/ Source/ lib/`; not `DoT/ data/ logs/ scratch/ tests/ docs/ .agents/` (runtime, administration data, tests and bundles are no documentation subjects, RULE-DOC-011 (5)).
- Main documents: `README.md`, `Installation.md`, `docs/[App#*/]Architecture*|Requirements*|Implementation*|DataDesign*.md`.
- Gap = an item changed functional code in a repository and none of its commits changed a main document of that repository. Exempt marker: the bundle (still on disk) states `Documentation impact: none (...)`.
- Limits: (1) a document that was changed but is wrong or stale (the CRP-382 case) is not detected; (2) items whose commits do not name their ID in the subject are listed under "No commit found"; (3) pushed bundles are purged (RULE-LCM-020), so most exemption markers can no longer be read.

## Summary

- Items checked: 161; with a gap: 21 (of them bundle-exempt: 1); no commit found: 63.

## Items With A Gap

| Item | State | Title | Repository | Functional files (count, first 4) | Still on disk | Commits | Exempt | Decision |
|:---|:---|:---|:---|:---|:---|:---|:---|:---|
| BUG-200 | pushed | BCompare staging audit fails for single-line baseline files | LCM_Inventory | 2: `tools/Invoke-BeyondCompareReview.ps1`, `tools/Submit-ReviewResult.ps1` | 1/2 | dad009e |  | no gap: documented in DataDesign-Proposals.md; Invoke-BeyondCompareReview.ps1 retired |
| CRP-211 | pushed | RollingCalendar Locale Parameter and German Default | RollingCalendar | 1: `Invoke-RollingCalendar.ps1` | 1/1 | 99d2a27 f52937d |  | gap: -Culture (alias -Locale, default de-DE) missing in Implementation section 2 -> carried into CRP-382 |
| CRP-221 | pushed | Distinguish Cancelled vs Rejected & Preserve Baseline Scratchpad Timestamps | LCM_Inventory | 4: `modules/BCompareBaseline.psm1`, `modules/CompactBCompareReview.psm1`, `modules/ProposalManager.psm1`, `tools/Invoke-BeyondCompareReview.ps1` | 2/4 | f2b3b76 |  | no gap: BCompareBaseline.psm1 retired; CompactBCompareReview named in README |
| CRP-249 | pushed | Canonical LCM Tool Migration and Environment Reconciliation | LCM_Inventory | 54: `Cmd/InitializeAdminMode.cmd`, `Cmd/InitializeGitWorld.cmd`, `Cmd/LcmPathMigration.cmd`, `Cmd/MakeAdmin.cmd` ... | 42/54 | 8181d4e |  | no documentation impact (mechanical; operator 2026-12-21): tool migration, trampolines |
| CRP-261 | pushed | Proposal Lifecycle Status and Action Model | LCM_Inventory | 4: `assets/CM_CONTROL_HUB.html`, `modules/ProposalManager.psm1`, `tools/Invoke-ProposalAction.ps1`, `tools/Show-LcmControl.ps1` | 4/4 | d3f2e8a |  | gap: Architecture section 2 shows the old lifecycle -> carried into CRP-382 |
| CRP-273 | pushed | LCM Beta 10.0.0 Pass 1 Publication - LCM_Supervision | LCM_Supervision | 1: `tools/Test-RepoReadiness.ps1` | 1/1 | 095b0da |  | no documentation impact (mechanical; operator 2026-12-21): version publication |
| BUG-276 | pushed | [BUG] Review completion cannot resolve BCR exclusions | LCM_Inventory | 2: `tools/Invoke-BeyondCompareReview.ps1`, `tools/Submit-ReviewResult.ps1` | 1/2 | 03a2618 |  | no gap: Invoke-BeyondCompareReview.ps1 retired; Submit-ReviewResult row see BUG-351 |
| CRP-278 | pushed | GoodNIGHT Save-All Receipt and GoodMorning Recovery Gate | LCM_Inventory | 6: `assets/CM_CONTROL_HUB.html`, `modules/GoodNightReceipt.psm1`, `tools/Invoke-MacriumBcrReview.ps1`, `tools/Invoke-WorkspaceGoodMorning.ps1` ... | 3/6 | de142e7 |  | no gap: GoodNightReceipt.psm1 retired |
| BUG-288 | pushed | [BUG] Priority action advances held proposal lifecycle state | LCM_Inventory | 2: `modules/ProposalManager.psm1`, `tools/Invoke-ProposalAction.ps1` | 2/2 | 3a8a0f3 |  | no gap: covered by the flat state table (priority is no state action) |
| CRP-320 | pushed | CRP-320: Unified Tool Gateway and Simplified Execution Architecture | LCM_Inventory | 1: `src/do/daemon.go` | 1/1 | 30339bb |  | gap: POST /hub-refresh undocumented -> carried into CRP-382 |
| CRP-331 | pushed | Claude Re-ingestion Findings and Rule Harmonization (Baseline 2bebbaa) | LCM_Inventory | 37: `modules/LcmLineEndingAtoms.psm1`, `modules/ProposalManager.psm1`, `src/do/daemon.go`, `tools/@Repair_Diagnose-OneDriveSync.ps1` ... | 5/37 | 58ad671 |  | no gap: convergence WIP; the 5 surviving files are named in the main docs |
| CRP-331 | pushed | Claude Re-ingestion Findings and Rule Harmonization (Baseline 2bebbaa) | LCM_Tools | 6: `tools/AnalyzeReasoning 20261010.cmd`, `tools/Create-LCM-CRP.ps1`, `tools/KillLogitechUpdateFull.ps1`, `tools/ReasoningAnalysis.cmd` ... | 6/6 | 15a19a2 |  | no documentation impact (mechanical; operator 2026-12-21): convergence WIP publish |
| BUG-351 | pushed | Review Completion Flow And Proposal Registration Defects | LCM_Inventory | 2: `tools/Invoke-ProposalAction.ps1`, `tools/Submit-ReviewResult.ps1` | 2/2 | 4230e3b |  | gap: Implementation section 3 row Submit-ReviewResult shows retired parameters -> carried into CRP-382 |
| BUG-365 | pushed | Line Ending Convergence Across Workspace | LCM_AI | 2: `.claude/hooks/Invoke-ClaudeCrlfHook.ps1`, `.claude/hooks/invoke_claude_eol_hook.py` | 1/2 | a209685 |  | no documentation impact (mechanical; operator 2026-12-21): line endings |
| BUG-365 | pushed | Line Ending Convergence Across Workspace | OutlookVBAConversion | 90: `scripts/AllPublic.py`, `scripts/BugHelp.py`, `scripts/CompareOps.py`, `scripts/DupeDeleter.py` ... | 90/90 | 6c39024 |  | no documentation impact (mechanical; operator 2026-12-21): line endings |
| CRP-366 | pushed | Central Interpreter Registry In Tools Database | LCM_AI | 2: `.claude/hooks/Invoke-ClaudeCrlfHook.ps1`, `.claude/hooks/invoke_claude_eol_hook.py` | 1/2 | a209685 |  | no documentation impact (mechanical; operator 2026-12-21): shared line-ending hook commit a209685 |
| BUG-367 | pushed | BCR Preflight Rejects BC Profile Directory Handling | LCM_AI | 2: `.claude/hooks/Invoke-ClaudeCrlfHook.ps1`, `.claude/hooks/invoke_claude_eol_hook.py` | 1/2 | a209685 |  | no documentation impact (mechanical; operator 2026-12-21): shared line-ending hook commit a209685 |
| CRP-371 | pushed | References Relative To The Git Root | TimeStamper | 3: `Install/Installer.ps1`, `Install/Setup.ps1`, `Source/TimeStamper.ps1` | 3/3 | 58a8b53 | yes | no documentation impact (mechanical; operator 2026-12-21): git-root-relative paths (bundle states none) |
| BUG-393 | pushed | Open Items Left Behind In Completed Bundles | LCM_AI | 1: `.githooks/lcm-preflight.ps1` | 1/1 | 223a9a2 |  | no gap: documented later (Implementation, Requirements) |
| BUG-393 | pushed | Open Items Left Behind In Completed Bundles | LCM_Inventory | 4: `modules/ProposalManager.psm1`, `tools/Complete-Review.ps1`, `tools/lcm_junction_guard.py`, `tools/lcm_open_items.py` | 4/4 | 2461a98 fabb41a |  | no gap: documented later (Implementation, Requirements) |
| BUG-395 | pushed | Git Operations Write Through Junctions Into LCM_AI | LCM_AI | 1: `.githooks/lcm-preflight.ps1` | 1/1 | 128d55c 223a9a2 |  | no gap: documented later (Implementation) |
| BUG-395 | pushed | Git Operations Write Through Junctions Into LCM_AI | LCM_Inventory | 6: `modules/LcmReviewCompletionAtoms.psm1`, `modules/ProposalManager.psm1`, `tools/Complete-Review.ps1`, `tools/Test-ReviewCommitGate.ps1` ... | 6/6 | 01ff21c 0a8e724 0b3c501 15ccd71 |  | no gap: documented later (Implementation) |
| CRP-400 | pushed | Repository version and LCM baseline reference rule | LCM_Inventory | 2: `tools/Submit-ReviewResult.ps1`, `tools/lcm_rule_drift.py` | 2/2 | 79f5916 a723a59 |  | no gap: documented later (Implementation) |
| BUG-402 | pushed | BCR misses todays backup by reading Macrium reports instead of the disk | (root) | 1: `LCM_Tools/tools/Sync-LCMResearchSnapshot.ps1` | 1/1 | 3a57c76 |  | no gap: Sync-LCMResearchSnapshot named in LCM_Tools docs |
| BUG-402 | pushed | BCR misses todays backup by reading Macrium reports instead of the disk | LCM_Inventory | 4: `modules/LcmMacriumAtoms.psm1`, `tools/Export-LCMRules.ps1`, `tools/Invoke-MacriumDailyBcrBaseline.ps1`, `tools/Start-MacriumDailyBackup.ps1` | 4/4 | 72eb269 d9e2da4 |  | no gap: documented later (Implementation) |
| BUG-402 | pushed | BCR misses todays backup by reading Macrium reports instead of the disk | LCM_Tools | 1: `tools/Sync-LCMResearchSnapshot.ps1` | 1/1 | 02a2a29 |  | no gap: Sync-LCMResearchSnapshot named in LCM_Tools docs |
| BUG-407 | pushed | BUG: Junctions In Git_Repositories Become Relative Symlinks | TimeStamper | 3: `Install/Installer.ps1`, `Install/Setup.ps1`, `Source/TimeStamper.ps1` | 3/3 | 58a8b53 |  | no documentation impact (mechanical; operator 2026-12-21): relative symlink paths |

## Component Audit (lcm_doc_check.py audit, 2026-12-21 14:08:08)

- Governed repositories: UNDOCUMENTED 0; STALE 1: `LCM_Tools/tools/Test-RepoReadiness.ps1` (code after `docs/Requirements.md`).
- The audit checks that a component is named in a main document, not that the text is still true.

## No Commit Found

| Item | State | Title |
|:---|:---|:---|
| BUG-202 | pushed | BCompare opens command-line reference instead of review session |
| CRP-203 | pushed | Post-commit BCR proposal session cleanup |
| CRP-204 | pushed | LCM Query Index scenario adoption |
| BUG-205 | pushed | Control Hub numeric priority filter crash |
| BUG-207 | pushed | Stale review completion receipt |
| CRP-208 | pushed | LCM repository naming migration |
| CRP-209 | pushed | Unified Workspace UI Standards and Display Architecture |
| CRP-210 | pushed | Minimal Tests Single-Cycle Execution Switch and State Modifier |
| CRP-212 | pushed | JSON-Primary Governance Inventory and ShowTools Nomenclature Reconciliation |
| CRP-213 | pushed | LCM Index Integration for NTFS Queries via ES.exe and Action Atoms |
| CRP-214 | pushed | User-Reported BUG Intake Protocol and Inactive Suggested State Gating |
| CRP-217 | pushed | Control Hub Column Header Disambiguation and Compact Dropdown Layout |
| CRP-218 | pushed | Diagnostic Triage Protocol for UI-to-Daemon Execution and Architecture Mismatch Escalation |
| CRP-219 | pushed | Prohibition of Initial Held and Deferred States on Newly Registered Proposals |
| CRP-220 | pushed | Control Hub Execution Ledger Progress Milestone Synchronization and Action Step Labels |
| BUG-245 | pushed | BCR Foreground Console Window Hygiene and Premature Review Scratchpad Purge |
| CRP-252 | pushed | Multi-Stage System-1 Decision Cascade - Core PowerShell Pipeline and Graceful Fallback |
| CRP-259 | pushed | Exact CRP Review and Scope Amendments |
| CRP-260 | pushed | Cohort Conflict Analysis and Push Gate |
| BUG-262 | pushed | [BUG] Prevent post-commit lifecycle synchronization failures |
| BUG-264 | pushed | [BUG] Prohibition of POSIX Backslash Escaping in PowerShell and AST Gate Enforcement |
| CRP-266 | pushed | Standard Display Model Controller Architecture |
| CRP-270 | pushed | LCM Beta 10.0.0 Pass 1 Publication - LCM_AI |
| CRP-272 | pushed | LCM Beta 10.0.0 Pass 1 Publication - LCM_Shared |
| CRP-274 | pushed | LCM Beta 10.0.0 Pass 1 Publication - LCM_Inventory Replacement |
| CRP-275 | pushed | Tool Explorer Filter Pattern Matching |
| CRP-277 | pushed | Macrium Reflect-Backed BCR Review Workflow |
| CRP-279 | pushed | Lifecycle Status Failure Diagnostics and Escape Routes |
| CRP-281 | pushed | Primary Evidence-Based Workspace Readiness and Passive Legacy Checks |
| CRP-282 | pushed | GOAL-FIRST Mode Governance and Documentation Adaptation |
| CRP-284 | pushed | Macrium BCR Foreground, Review Catalog, and Lifecycle Traceability |
| BUG-286 | pushed | [BUG] Control Hub daemon outage capture and automatic recovery |
| CRP-290 | pushed | OneDriveMaintenance Repository Consolidation and Safe Client Maintenance Apps |
| BUG-291 | pushed | [BUG] Structural implementation can proceed without a proposal-first Gate 1 record |
| CRP-298 | pushed | Formalize LCM Repository and App Onboarding Modes |
| BUG-299 | pushed | [BUG] Macrium Browse Image dialog detection times out while the dialog is visible |
| CRP-300 | pushed | [CRP] Commit current LCM 10.0.0 version alignment in non-LCM repositories |
| CRP-301 | pushed | Relocate docs content into LCM_AI docs: correct folder references, shift versions to 10.0.0, update LCM_* refe |
| BUG-302 | pushed | [BUG] New-WorkspaceProposal damages the yaml code fences of generated Specification.md |
| CRP-303 | pushed | Unified session error catalog and lifecycle action diagnostics |
| CRP-304 | pushed | Atomized failure analysis report viewer |
| CRP-305 | pushed | Coordinated standard display freshness contract |
| CRP-306 | pushed | Normalize Legacy Workspace Tool and Launcher Naming to LCM_ Prefix |
| BUG-307 | pushed | Macrium BCR baseline drive candidate validation and registry timestamp tracking |
| CRP-308 | pushed | GoodMorning Baseline Visibility, Default BCR Preparation, and Macrium Automation Atoms |
| CRP-310 | pushed | Workspace-Wide Subsystem and Repository Alignment with LCM Port 9876 Architecture |
| CRP-317 | pushed | Eliminate Git_Root Escape Fallback Logic for Multi-Workspace and Sandbox Isolation |
| CRP-323 | pushed | Orthogonal Tool Taxonomy: SubSystem Unification, Role Absorption into Category, and Explorer Filter Presets |
| CRP-324 | pushed | Strategy Mapping Relational Engine, Referential Integrity Validation, and ShowStrategies UI |
| BUG-325 | pushed | [BUG] Tool Explorer Published Payload Malformed Error Due to Attribute Order in Tag Parser |
| BUG-327 | pushed | [BUG] BCR and Macrium Baseline Admin Flag Alignment and Headless Elevation Hang Remediation |
| CRP-328 | pushed | Macrium Reflect Baseline Image Filename Logging and Chat Telemetry |
| CRP-329 | pushed | Proposal Lifecycle Advance and Accept Harmonization, Switch Telemetry, and Daemon Action Alignment |
| CRP-330 | pushed | Tool Catalog Metadata Bleed Prevention and ExecutionPolicy Alignment |
| CRP-333 | pushed | Sync-LcmProposalsDb Help Switch Compliance |
| CRP-334 | pushed | New-LCM_Proposal Specification Template Currency |
| CRP-335 | pushed | CM Control Hub Refresh Shows Stale Page |
| BUG-336 | pushed | ProposalManager Tests Write Into Live Workspace |
| BUG-338 | pushed | Repository Agents Folders Not Junctioned |
| BUG-341 | pushed | Cohort BCR Launches Per Member With Stale Remount |
| BUG-342 | pushed | LCM_AI Package Docs Version Not Aligned To 10.7.4 |
| BUG-377 | pushed | Python Byte-Code Caches Left In Governed Repositories |
| BUG-388 | pushed | Trampolines Start pwsh With NoExit |

## Stale Content Found During The CRP-382 Revision (outside its agreed scope)

Documents that were changed at some point but now describe something that no longer exists (limit (1) of the method).

| Document | Section | Finding | Decision |
|:---|:---|:---|:---|
| `LCM_Inventory/docs/Implementation.md` | 2 Core Module Architecture | Describes `modules/WorkspaceCM.psm1` and its cmdlets (`Get-ProposalLedger` on `proposals.json` ...); the module does not exist; the ledger is `proposals.db` (`ProposalManager.psm1`). | |
| `LCM_Inventory/docs/Implementation.md` | 3.1 Control Hub Safe-Action Contract | States that the browser hub is read-only except BCR; the hub now offers Do / Open Review / Complete / Reinstate / Hold (`assets/CM_CONTROL_HUB.html`, RULE-LCM-026). | |
| `LCM_Inventory/docs/Implementation.md` | 4 Data Models | `Proposal Ledger Schema (retired document shape)` and the `inventory.json` schema: not checked. | |
| `LCM_Inventory/docs/Architecture.md` | 2 Proposal Lifecycle | State diagram and definitions (`approved`, `review_gated`, `accepted`, `Invoke-WorkspacePush`) predate the flat state table of ProposalReviewFlowPolicy (CRP-261). | |
| `LCM_Inventory/docs/Implementation of Security in LCM.md` | 3 to 7 | Scenarios, code mapping and use cases name the PowerShell daemon classes (`LcmSecurityGateway`, `DaemonActionController`), `tool_catalog.json`, `audit_security.jsonl` and an IDE hook `.agents/hooks.json` that does not exist. (Inside CRP-382 scope: "include the daemon text".) | in CRP-382 |