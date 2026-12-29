# Decisions: BUG-391 - the hand-written launchers in DoT

Date: 2026-12-29 18:40:00

Fill the Decision column; empty = the proposal is accepted. Codes: **K** keep (registered as a hand-written gateway), **A** replace by a launcher generated from the tool catalog under the same name, **D** delete.
"Used by" was searched in the tracked files of LCM_Inventory and LCM_AI (without proposal bundles); desktop shortcuts, scheduled tasks and other repositories were not searched.

| No | Launcher (`.cmd`) | What it starts | Same function also as | Used by | Proposed | Decision |
|---:|:---|:---|:---|:---|:---:|:---:|
| 1 | `do` | `do.exe` | - | macros, rules | K | |
| 2 | `run` | `Invoke-LcmAction.ps1` | `LcmAction` | macros, docs, a test | K | |
| 3 | `GoodNight` | `Invoke-LCM_GoodNight.ps1` | `LCMGoodNight` | macro | A | |
| 4 | `SaveAll` | `Invoke-LCM_GoodNight.ps1` | `LCMGoodNight` | macro | A | |
| 5 | `LCM_Push` | `LCMPush.cmd` | `LCMPush` | macro | A | |
| 6 | `ShowStrategies` | `Show-Strategies.ps1` | own catalog entry | macro | A | |
| 7 | `ShowLcmControl` | `Show-LcmControl.ps1` | `ShowCM` | named in that script | A | |
| 8 | `ShowCrpDates` | `Show-LcmControl.ps1 -Dates` | only this one passes `-Dates` | none found | K | |
| 9 | `RenameProposal` | `Invoke-ProposalAction.ps1 -Action rename` (two arguments) | only this one | none found | K | |
| 10 | `ArchiveClean` | `Archive-Clean.ps1` | own catalog entry | `Invoke-LcmMajorCleanup.ps1` | A | |
| 11 | `archive-Clean` | `Archive-Clean.ps1` | `ArchiveClean` | as row 10 (name differs by a hyphen) | D | |
| 12 | `ArchiveConversations` | `Archive-Conversations.ps1` | own catalog entry | none found | A | |
| 13 | `archive-Conversations` | `Archive-Conversations.ps1` | `ArchiveConversations` | none found | D | |
| 14 | `CreateLCM_Baseline` | `CreateLCMBaseline.cmd` | `CreateLCMBaseline` | none found | D | |
| 15 | `GetLCM_Repositories` | `GetLCMRepositories.cmd` | `GetLCMRepositories` | none found | D | |
| 16 | `LCM_Audit` | `LCMAudit.cmd` | `LCMAudit` | none found | D | |
| 17 | `LCM_Maintenance` | `LCMMaintenance.cmd` | `LCMMaintenance` | none found | D | |
| 18 | `PublishLCM_ProposalBundles` | `PublishLCMProposalBundles.cmd` | `PublishLCMProposalBundles` | none found | D | |
| 19 | `ShowLCM_InventoryApp` | `ShowLCMInventoryApp.cmd` | `ShowLCMInventoryApp` | none found | D | |
| 20 | `ShowLCM_Readiness` | `ShowLCMReadiness.cmd` | `ShowLCMReadiness` | none found | D | |
| 21 | `TestLCM_Drift` | `TestLCMDrift.cmd` | `TestLCMDrift` | none found | D | |
| 22 | `SystemPrivilegeXY` | `SystemPrivilege_XY.cmd`, which does not exist | `Enter-XYSystemPrivilege.cmd` in SystemConfiguration | none found | D | |
| 23 | `search certificate stores for private key container Guids` | the SystemConfiguration script (details below) | see below | none found | D | |

## Row 23: two different scripts with one name

| | SystemConfiguration\Source | General_Tools\tools |
|:---|:---|:---|
| Size | 2380 bytes | 634 bytes |
| State | version 1.1.0 (2026-08-21), header, strict mode | raw script, no header |
| Catalog short name | `SystemConfigurationsearch certificate stores for private key container Guids` | `search certificate stores for private key container Guids` |
| Started today by | the hand-written launcher of row 23 and the long generated one | nothing: the hand-written launcher occupies its name |

| No | Question | Proposed | Decision |
|---:|:---|:---|:---:|
| 23a | Which script stays? | SystemConfiguration (newer); retire the General_Tools copy | |
| 23b | Short name of the remaining one | `FindKeyContainers` | |
| 23c | Delete the spaced launcher? | yes, after 23b exists | |
