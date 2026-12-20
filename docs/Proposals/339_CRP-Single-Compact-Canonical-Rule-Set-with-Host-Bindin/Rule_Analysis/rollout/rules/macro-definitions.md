---
name: macro-definitions
description: Authoritative macro definitions, syntax conventions, and execution routing for operator and agent CLI commands.
globs: "*"
---
# File: macro-definitions.md

Module: .agents/rules/macro-definitions.md  
Purpose: Compact canonical rules of macro-definitions (CRP-339); rationale: docs/Rules/macro-definitions.md.  
Path: LCM_AI/.agents/rules/macro-definitions.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.9  
Content-Since: 10.8.9  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
## Convention

- Bare words are the primary syntax; `@` is a backward-compatible alias.
- Precedence: in `technical` mode, ASCII tags `[GOODNIGHT]` / `[GOODMORNING]` replace the protocol emojis of RULE-LCM-030.

## Macros

| Macro (aliases) | Primary target / meaning | Key rules |
|:---|:---|:---|
| `technical` | output mode | no prose, decoration, emojis, unicode; explicit structures |
| `user` | output mode | brief explanations, minimal formatting, concise |
| `S` | system-aligned mode | follow workspace rules, copilot profile, durable memory |
| `profile status` | report | durable memory, test suite, version alignment |
| `GoodMorning` | `LCM_Inventory/tools/Invoke-LCM_GoodMorning.ps1 -Force` | operator, or an AI host on operator instruction (RULE-CTX-006); AI's first reply references the GoodNight timestamp; report attention items; changes only per RULE-LCM-030 (5) |
| `GoodNight [-Push]` (`goodnight`, `SaveAll`) | `LCM_Inventory/tools/Invoke-LCM_GoodNight.ps1 [-Push]` | operator, or an AI host on operator instruction; ends Quiescent (RULE-LCM-030 (6)) |
| `learn <text>` (`/learn`) | `Save-AllSessionMemory.ps1 -Learn "<text>" -Author <AI>` | nothing else; review before push |
| `ToolExplorer` (`tools`, `ToolsExplorer`, `ShowTools`) | `LCM_Inventory/tools/Show-ToolsExplorer.ps1` | served only via `http://127.0.0.1:9876`; params `-Audience -Group -Subsystem -HaSSD06 -Role -Tool -Env -Filter -NoBrowser -NoLaunch -h` |
| `AnalyzeFailures` | `LCM_Inventory/tools/Invoke-FailureModeAnalysis.ps1` | missing anchor is an error; viewer via port 9876 |
| `ShowFailureAnalysis` | `LCM_Inventory/tools/Show-FailureAnalysis.ps1` | opens retained report, no rerun; port 9876 only |
| `set-tool-audience` | ToolExplorer / `Update-ToolCatalog.ps1` | metadata maintained interactively |
| `log` (`logs`, `lastlog`) | `tools/Show-LastLog.ps1 [-ToolName]` | |
| `BCR` (`bcr`) | BCR dispatcher for CRP/BUG, repo, `COH-<prime>` | omitted scope (primary form) resolves the one open cohort, else the implied cohort of `verified` / `in_review` items without confirmation, `in_progress` items named (do / WIP / hold) (CRP-346); only `verified` -> `in_review` after handoff; dispatcher runs `BCR.cmd` (`Invoke-MacriumBcrReview.ps1`); exempt paths peek-only; BCR at any time, item optional, bare number accepted, no state refusal; `-Drive <X:>` / `-Image <file|date>` pin until `-Unpin`, `-ListBaselines`, never dismounts (CRP-397) |
| `cohort <create\|add\|remove\|hold\|reopen\|close>` | cohort management | one open cohort; prime member cannot be removed |
| `continue` (`CONTINUE`, `reopen`, `ReOpen`, `resume`) | restore held CRP/BUG/cohort to active flow | restores `resume_state`, clears `held`; `cohort reopen` only when no cohort is open |
| `COMPLETE` (`complete`, `completed`) | review completion + local commit | exact scope or `all`; shows unreviewed live paths; closes BC window; never pushes |
| `FixDocumentation` | `LCM_Inventory/tools/Fix-Documentation.ps1 <scope> [-Apply]` | dry run default; explicit payloads only; BCompare review before commit |
| `PUBLISH` (`publish`, `push`, `PUSH`) | `LCM_Inventory/tools/Invoke-LCM_Push.ps1 [-Repositories <repo>] [-OverwriteRemote]` | every repository ahead (held ones stay local); item pushed only when all its repositories are on the remote, narrower list widens; missing remote created private; `-OverwriteRemote` only for named repositories outside the LCM core (CRP-406) |
| Managed `Show*` macros (CRP-280, synced from `config/tool_catalog.json`) | e.g. `ShowCM` -> `Show-LcmControl.ps1`, `ShowDaemon`, `ShowLastLog`, `ShowActions`, `ShowRules`, `ShowRepos`, `ShowToolIntents`, `ShowAtoms` (CRP-363), `ShowHome` (home page of all standard displays, CRP-410), `ShowLiveReview` (guided live review page, CRP-419), `ShowStrategies`, `ShowSupervision`, `ShowPathPS`, ... | IDE-hosted display when supported; external browser only on explicit operator action |
| `ar` (`AR`, `AnalyzeReasoning`) | reasoning/trace analysis | needs a host transcript provider |
| `tsr` | permanently retired workspace-wide | superseded by INV timestamp rules and RULE-DOC-010 |
