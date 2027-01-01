# Review Table CRP-516: LCM_Inventory tools that nothing calls

Date: 2027-01-01 11:17:49

No code, scheduled task, URL handler or FileMenu command names these. Documents and tests do not count;
you may run some of them yourself. X archives the script and its DoT launchers, after closing.

Dispositions: **K** keep - **X** archive - **C** look closer

| # | Tool | Launchers | Named in | What | File | Sugg. | Line | Decision |
| :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- | :-- |
| 1 | Absorb-LcmContextRemark.ps1 | AbsorbLcmContextRemark |  | Absorb-LcmContextRemark execution tool. | LCM_Inventory/tools/Absorb-LcmContextRemark.ps1 |  |  | done: archived |
| 2 | Archive-Conversations.ps1 | ArchiveConversations |  | Archive-Conversations execution tool. | LCM_Inventory/tools/Archive-Conversations.ps1 |  |  | done: kept |
| 3 | Complete-ToolDocumentation.ps1 | CompleteToolDocumentation |  | Complete-ToolDocumentation execution tool. | LCM_Inventory/tools/Complete-ToolDocumentation.ps1 |  |  | done: kept |
| 4 | ConvertTo-WorkspaceUtf8.ps1 | ConvertToWorkspaceUtf8 |  | ConvertTo-WorkspaceUtf8 execution tool. | LCM_Inventory/tools/ConvertTo-WorkspaceUtf8.ps1 |  |  | done: archived |
| 5 | Disable-WakeDevices.ps1 | DisableWakeDevices |  | Disable-WakeDevices execution tool. | LCM_Inventory/tools/Disable-WakeDevices.ps1 |  |  | done: kept |
| 6 | Export-LcmKnowledgeBase.ps1 | ExportLcmKnowledgeBase |  | Export-LcmKnowledgeBase execution tool. | LCM_Inventory/tools/Export-LcmKnowledgeBase.ps1 |  |  | done: archived |
| 7 | Find-ChangeRequest.ps1 | FindChangeRequest |  | Find-ChangeRequest execution tool. | LCM_Inventory/tools/Find-ChangeRequest.ps1 |  |  | done: archived |
| 8 | Fix-LocalizedNames.ps1 | FixLocalizedNames |  | Fix-LocalizedNames execution tool. | LCM_Inventory/tools/Fix-LocalizedNames.ps1 |  |  | done: kept |
| 9 | Format-LcmMarkdownDiagrams.ps1 | FormatLcmMarkdownDiagrams |  | Format-LcmMarkdownDiagrams execution tool. | LCM_Inventory/tools/Format-LcmMarkdownDiagrams.ps1 |  |  | done: archived |
| 10 | Get-GeminiInboxStatus.ps1 | GetGeminiInboxStatus |  | Get-GeminiInboxStatus execution tool. | LCM_Inventory/tools/Get-GeminiInboxStatus.ps1 |  |  | done: kept |
| 11 | Get-LcmTablePrintAtom.ps1 | GetLcmTablePrintAtom |  | Get-LcmTablePrintAtom execution tool. | LCM_Inventory/tools/Get-LcmTablePrintAtom.ps1 |  |  | done: kept |
| 12 | Get-OpenProposals.ps1 | GetOpenProposals |  | Get-OpenProposals execution tool. | LCM_Inventory/tools/Get-OpenProposals.ps1 | X |  | done: kept |
| 13 | Get-ReposUnderReview.ps1 | GetReposUnderReview |  | Get-ReposUnderReview execution tool. | LCM_Inventory/tools/Get-ReposUnderReview.ps1 | X |  | done: archived |
| 14 | Initialize-AdminMode.ps1 | InitializeAdminMode |  | Initialize-AdminMode execution tool. | LCM_Inventory/tools/Initialize-AdminMode.ps1 |  |  | done: kept |
| 15 | Initialize-GitWorld.ps1 | InitializeGitWorld |  | Initialize-GitWorld execution tool. | LCM_Inventory/tools/Initialize-GitWorld.ps1 |  |  | done: archived |
| 16 | Invoke-BcrDispatcher.ps1 | BcrDispatcher |  | Invoke-BcrDispatcher execution tool. | LCM_Inventory/tools/Invoke-BcrDispatcher.ps1 | X |  | done: archived |
| 17 | Invoke-CallerIntentReconciliation.ps1 | CallerIntentReconciliation |  | Invoke-CallerIntentReconciliation execution tool. | LCM_Inventory/tools/Invoke-CallerIntentReconciliation.ps1 |  |  | done: kept |
| 18 | Invoke-CompactBCompareReview.ps1 | CompactBCompareReview |  | Invoke-CompactBCompareReview execution tool. | LCM_Inventory/tools/Invoke-CompactBCompareReview.ps1 | X |  | done: archived |
| 19 | Invoke-LcmGiantReview.ps1 | LcmGiantReview |  | Invoke-LcmGiantReview execution tool. | LCM_Inventory/tools/Invoke-LcmGiantReview.ps1 | X |  | done: archived |
| 20 | Invoke-LcmMajorCleanup.ps1 | LcmMajorCleanup |  | Invoke-LcmMajorCleanup execution tool. | LCM_Inventory/tools/Invoke-LcmMajorCleanup.ps1 |  |  | done: kept |
| 21 | Invoke-LcmPushRequalification.ps1 | LcmPushRequalification |  | Invoke-LcmPushRequalification execution tool. | LCM_Inventory/tools/Invoke-LcmPushRequalification.ps1 | K |  | done: kept |
| 22 | Invoke-Level1AnalysisRefinement.ps1 | Level1AnalysisRefinement |  | Invoke-Level1AnalysisRefinement execution tool. | LCM_Inventory/tools/Invoke-Level1AnalysisRefinement.ps1 |  |  | done: archived |
| 23 | Link-LcmLearnedAdvice.ps1 | LinkLcmLearnedAdvice |  | Link-LcmLearnedAdvice execution tool. | LCM_Inventory/tools/Link-LcmLearnedAdvice.ps1 |  |  | done: kept |
| 24 | LoadAtoms.ps1 | LoadAtoms |  | LoadAtoms execution tool. | LCM_Inventory/tools/LoadAtoms.ps1 | X |  | done: archived |
| 25 | LoadMethods.ps1 | LoadMethods |  | LoadMethods execution tool. | LCM_Inventory/tools/LoadMethods.ps1 | X |  | done: archived |
| 26 | New-RepositoryDocumentation.ps1 | NewRepositoryDocumentation |  | New-RepositoryDocumentation execution tool. | LCM_Inventory/tools/New-RepositoryDocumentation.ps1 | K |  | done: kept |
| 27 | Process-LcmInbox.ps1 | ProcessLcmInbox |  | Process-LcmInbox execution tool. | LCM_Inventory/tools/Process-LcmInbox.ps1 | K |  | done: kept |
| 28 | Remove-LcmShortName.ps1 | RemoveLcmShortName |  | Remove-LcmShortName execution tool. | LCM_Inventory/tools/Remove-LcmShortName.ps1 | X |  | done: archived |
| 29 | Repair-VolumeAcl.ps1 | RepairVolumeAcl |  | Repair-VolumeAcl execution tool. | LCM_Inventory/tools/Repair-VolumeAcl.ps1 |  |  | done: kept |
| 30 | Safe-Copy.ps1 | SafeCopy |  | Safe-Copy execution tool. | LCM_Inventory/tools/Safe-Copy.ps1 |  |  | done: kept |
| 31 | Save-LCMRules.ps1 | SaveLCMRules |  | Save-LCMRules execution tool. | LCM_Inventory/tools/Save-LCMRules.ps1 | X |  | done: archived |
| 32 | Set-LcmActionProgress.ps1 | SetLcmActionProgress |  | Set-LcmActionProgress execution tool. | LCM_Inventory/tools/Set-LcmActionProgress.ps1 |  |  | done: kept |
| 33 | Set-LcmWindowZone.py | SetLcmWindowZone |  | Set-LcmWindowZone execution tool. | LCM_Inventory/tools/Set-LcmWindowZone.py | K |  | done: kept |
| 34 | Set-OneDriveGitExclusions.ps1 | SetOneDriveGitExclusions |  | Set-OneDriveGitExclusions execution tool. | LCM_Inventory/tools/Set-OneDriveGitExclusions.ps1 |  |  | done: archived |
| 35 | Show-LcmAnalysisViewer.ps1 | ShowLcmAnalysisViewer |  | Show-LcmAnalysisViewer execution tool. | LCM_Inventory/tools/Show-LcmAnalysisViewer.ps1 |  |  | done: kept |
| 36 | Show-Repos.ps1 | ShowRepos |  | Show-Repos execution tool. | LCM_Inventory/tools/Show-Repos.ps1 |  |  | done: kept |
| 37 | Start-RemoteBridge.ps1 | StartRemoteBridge |  | Start-RemoteBridge execution tool. | LCM_Inventory/tools/Start-RemoteBridge.ps1 |  |  | done: archived |
| 38 | Stop-StuckGitProcess.ps1 | StopStuckGitProcess |  | Stop-StuckGitProcess execution tool. | LCM_Inventory/tools/Stop-StuckGitProcess.ps1 |  |  | done: kept |
| 39 | Sync-LcmAppCatalog.ps1 | SyncLcmAppCatalog |  | Sync-LcmAppCatalog execution tool. | LCM_Inventory/tools/Sync-LcmAppCatalog.ps1 | K |  | done: archived |
| 40 | Sync-LcmCatalogMacros.ps1 | SyncLcmCatalogMacros |  | Sync-LcmCatalogMacros execution tool. | LCM_Inventory/tools/Sync-LcmCatalogMacros.ps1 |  |  | done: kept |
| 41 | Sync-LcmModuleVersions.ps1 | SyncLcmModuleVersions |  | Sync-LcmModuleVersions execution tool. | LCM_Inventory/tools/Sync-LcmModuleVersions.ps1 |  |  | done: kept |
| 42 | Sync-LcmToolCatalogDb.ps1 | SyncLcmToolCatalogDb |  | Sync-LcmToolCatalogDb execution tool. | LCM_Inventory/tools/Sync-LcmToolCatalogDb.ps1 | K |  | done: kept |
| 43 | Sync-ToolSymlinks.ps1 | SyncToolSymlinks |  | Sync-ToolSymlinks execution tool. | LCM_Inventory/tools/Sync-ToolSymlinks.ps1 |  |  | done: archived |
| 44 | Test-DocumentationCompleteness.ps1 | TestDocumentationCompleteness |  | Test-DocumentationCompleteness execution tool. | LCM_Inventory/tools/Test-DocumentationCompleteness.ps1 |  |  | done: kept |
| 45 | Test-LCM_Drift.ps1 | TestLCMDrift |  | Test-LCM_Drift execution tool. | LCM_Inventory/tools/Test-LCM_Drift.ps1 | K |  | done: kept |
| 46 | Test-LcmExternalToolDocumentation.ps1 | TestLcmExternalToolDocumentation |  | Test-LcmExternalToolDocumentation execution tool. | LCM_Inventory/tools/Test-LcmExternalToolDocumentation.ps1 | K |  | done: kept |
| 47 | Test-MacriumCurrentBaseline.ps1 | TestMacriumBaseline |  | Read-only plausibility and snapshot-evidence check for the current F:-I: Macrium | LCM_Inventory/tools/Test-MacriumCurrentBaseline.ps1 |  |  | done: kept |
| 48 | Test-WorkspaceAsciiCompliance.ps1 | TestWorkspaceAsciiCompliance |  | Test-WorkspaceAsciiCompliance execution tool. | LCM_Inventory/tools/Test-WorkspaceAsciiCompliance.ps1 |  |  | done: archived |
| 49 | Validate-CopilotProfile.ps1 | ValidateCopilotProfile |  | Validate-CopilotProfile execution tool. | LCM_Inventory/tools/Validate-CopilotProfile.ps1 | X |  | done: archived |
| 50 | ValidateRules.ps1 | ValidateRules |  | ValidateRules execution tool. | LCM_Inventory/tools/ValidateRules.ps1 | X |  | done: archived |
| 51 | convert_crp427_admin.py | convertcrp427admin |  | convert_crp427_admin execution tool. | LCM_Inventory/tools/convert_crp427_admin.py | X |  | done: archived |
| 52 | lcm_display_contract_check.py | lcmdisplaycontractcheck |  | lcm_display_contract_check execution tool. | LCM_Inventory/tools/lcm_display_contract_check.py | K |  | done: kept |
| 53 | lcm_junction_guard.py | lcmjunctionguard |  | lcm_junction_guard execution tool. | LCM_Inventory/tools/lcm_junction_guard.py |  |  | done: kept |
| 54 | Create-LCM_Baseline.ps1 | CreateLCMBaseline | rule or skill | Create-LCM_Baseline execution tool. | LCM_Inventory/tools/Create-LCM_Baseline.ps1 | K |  | done: kept |
| 55 | Fix-Documentation.ps1 | FixDocumentation | rule or skill | Fix-Documentation execution tool. | LCM_Inventory/tools/Fix-Documentation.ps1 | K |  | done: kept |
| 56 | Invoke-LcmDecisionGate.ps1 | LcmDecisionGate | rule or skill | Invoke-LcmDecisionGate execution tool. | LCM_Inventory/tools/Invoke-LcmDecisionGate.ps1 | K |  | done: kept |
| 57 | Invoke-LearnedAdviceReview.ps1 | LearnedAdviceReview | rule or skill | Invoke-LearnedAdviceReview execution tool. | LCM_Inventory/tools/Invoke-LearnedAdviceReview.ps1 | K |  | done: kept |

Closed by the operator: 2027-01-01 21:19:18
