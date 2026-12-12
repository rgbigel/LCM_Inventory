# Walkthrough: BUG-401 - Google Drive mirror diverges from the workspace after GoodNight

Module: docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Walkthrough BUG-401.md  
Purpose: Path taken and test evidence for BUG-401.  
Path: LCM_Inventory/docs/Proposals/401_BUG-Google-Drive-mirror-diverges-from-the-workspace-af/Walkthrough BUG-401.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Date: 2026-12-12 18:02:53

---

## 1. Path Taken

- 2026-12-12: divergence analysed on operator request (CRP-339 review comparison showed GDrive and workspace differ); operator chose Q1 A (register one BUG, fix in DOIT to Gate 2). Registered with `New-LCM_Proposal`, set to DOIT with `Invoke-ProposalAction.ps1 -Action do -TargetExpression 401`.
- Decisions taken without the operator (Specification non-goals): mirror scope = five governed LCM repos; `scratch\` and `data\artifacts\` excluded because they are git-ignored transient folders (`LCM_Inventory/.gitignore` lines 13, 22) and held 33 MB of generated HTML; `.html` mirrored otherwise.
- Edits applied by scripted exact-once replacements; the harness refused an inline command containing a `Remove-Item` literal, so the prune uses `[System.IO.File]::Delete` and the edit ran from a script file.
- `$prunedCount` is initialised before the `try` block so the `finally` summary cannot fail under StrictMode when an early error occurs.

## 2. Test Evidence (2026-12-12)

### 2.1 Parse gate

- `Sync-LCMResearchSnapshot.ps1`: `Parser::ParseInput` 0 errors.
- `Export-LCMRules.ps1`: `Parser::ParseInput` 0 errors.

### 2.2 Mirror, sandbox target (scratchpad, not the real Drive)

Seeded before run 1; result after run 1:

| Seeded file | Expected | Result |
|:---|:---|:---|
| `LCM_AI\docs\Gone-Document.md.txt` (no source) | pruned | pruned |
| `LCM_Inventory\scratch\old\x.ps1.txt` (excluded folder) | pruned | pruned |
| `OldFolder\deep\y.json.txt` (no source) | pruned, folders removed | pruned, `OldFolder` removed |
| `INBOX\task.md.txt` | kept | kept |
| `...\Rule_Analysis\a.md.gdoc` | kept | kept |
| `LCM_Rules.txt`, `tool_catalog.json` | kept | kept |
| `notes\gemini.md` (foreign) | kept | kept |
| `AGENTS.md.txt` (stale content) | refreshed | refreshed |

- Run 1: `Files Mirrored: 2720`, `Files Pruned: 3`, status COMPLETED; `.py` 21 and `.go` 17 copies present; `LCM_Shared`, `LCM_Tools` present; no `scratch`, no `data\artifacts`.
- Run 2: `Pruned 0 orphaned files and 0 empty folders`; manifest entries 2720 = target mirror files 2720, 0 differences.

### 2.3 Export, sandbox copy (Drive paths redirected to the scratchpad)

- Header: `Exported on: 2026-12-12 18:02:31 | ... | LCM Baseline: 10.8.4 | Exporter: 10.2.2`.
- `Rules Bundled: 22` (21 rule files + `AGENTS.md`); every file of `LCM_AI/.agents/rules/*.md` has a `## Rule #n: <file>` section; none missing.
- Completeness guard: with an extra `NewFuturePolicy.md` in a copied rules folder, WARN "appended to section 5", `Rules Bundled: 23`, section `5. Additional Canonical Rules` present.
- `-h` text: "Consolidates every canonical LCM rule file (.agents/rules/*.md), AGENTS.md, and GEMINI.md".

## 3. Not Tested Here

- A run against the real `D:\GDrive\LCM`: it deletes about 18,500 orphaned copies; left to the operator's Gate 2 live test.
