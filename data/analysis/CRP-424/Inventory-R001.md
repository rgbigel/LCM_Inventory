# CRP-424 Inventory R001: Displays And Services

Module: data/analysis/CRP-424/Inventory-R001.md
Purpose: Inventory of units against the documents (CRP-422 method).
Path: LCM_Inventory/data/analysis/CRP-424/Inventory-R001.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Evidence (run R001)
Date: 2026-12-27

---

Method: code files (ps1, psm1, py, go, js) outside tests, data, docs, logs, scratch and DoT; missing = not named in
Implementation.md; contradicting = a document names a file that exists nowhere in the workspace. Behaviour described
in prose was not compared line by line.

Units: 247. Missing before: modules/FailureModeAnalysis.psm1, modules/InboxWatcher.psm1, modules/RepositoryIndexManager.psm1, src/do/types.go, tools/APPLY.ps1, tools/Absorb-LcmContextRemark.ps1, tools/Advance-Governance.ps1, tools/Archive-Clean.ps1, tools/Archive-Conversations.ps1, tools/Archive-LcmDaemonLogs.ps1, tools/AuthorizeMasterUser.ps1, tools/Disable-WakeDevices.ps1, tools/Export-LcmKnowledgeBase.ps1, tools/Find-ChangeRequest.ps1, tools/Format-LcmMarkdownDiagrams.ps1, tools/Generate-Log.ps1, tools/Get-GeminiInboxStatus.ps1, tools/Get-LCM_Repositories.ps1, tools/Get-LcmTablePrintAtom.ps1, tools/Get-RealRepoActionPlan.ps1, tools/Get-RealRepoTargetProfile.ps1, tools/Get-RealRepoTestPlan.ps1, tools/Get-SystemPortInventory.ps1, tools/Initialize-RealRepoMethodInstance.ps1, tools/Invoke-CallerIntentReconciliation.ps1, tools/Invoke-ElevatedTest.ps1, tools/Invoke-FailureModeAnalysis.ps1, tools/Invoke-LcmDecisionGate.ps1, tools/Invoke-LcmPathMigration.ps1, tools/Invoke-LcmProtocol.ps1, tools/Invoke-LcmStageTwoFallback.ps1, tools/Invoke-LcmSystemOneClient.ps1, tools/Invoke-RealRepoDryRun.ps1, tools/Invoke-ReasoningAnalysis.ps1, tools/Link-LcmLearnedAdvice.ps1, tools/LoadAtoms.ps1, tools/LoadFixes.ps1, tools/LoadMethods.ps1, tools/LoadRules.ps1, tools/New-RepositoryDocumentation.ps1, tools/Process-LcmInbox.ps1, tools/Register-LcmDesktopDaemon.ps1, tools/Remove-LcmShortName.ps1, tools/Repair-VolumeAcl.ps1, tools/Restore-SystemSettings.ps1, tools/Safe-Copy.ps1, tools/Save-AllSessionMemory.ps1, tools/Save-LCMRules.ps1, tools/Search-Everything.ps1, tools/Set-LcmActionProgress.ps1, tools/Set-LcmReliefMode.ps1, tools/Set-LcmWindowZone.py, tools/Set-RealRepoTestPlan.ps1, tools/Show-Actions.ps1, tools/Show-FailureAnalysis.ps1, tools/Show-HaInventory.ps1, tools/Show-LCM_InventoryApp.ps1, tools/Show-LastLog.ps1, tools/Show-LcmFailureDiagnostic.ps1, tools/Show-Repos.ps1, tools/Show-SuperController.ps1, tools/Start-RemoteBridge.ps1, tools/Sync-GeminiInbox.ps1, tools/Test-LCM_Drift.ps1, tools/Test-LcmStrategyConsistency.ps1, tools/Validate-CopilotProfile.ps1, tools/ValidateRules.ps1, tools/build_offline_docs.py.
Added: unit table, DO routes and data views. Gap list of CRP-382: /hub-refresh is in the route table; the CRP-211
gap belongs to RollingCalendar (outside the scope). Follow-up: CRP-473.
