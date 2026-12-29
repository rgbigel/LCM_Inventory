# Specification: CRP-371

Module: docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Specification CRP-371.md  
Purpose: References Relative To The Git Root  
Path: LCM_Inventory/docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Specification CRP-371.md  
Authors: Rolf  
Version: 10.7.4  
Status: Pushed  
Date: 2026-12-14 18:33:24

```yaml
CRP-ID: CRP-371
Title: References Relative To The Git Root
Scope: LCM_Inventory
Baseline-Version: 10.7.4
Author: Rolf
Date: 2026-12-14 18:33:24
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-11-19 00:00:00 (global comment, Gate 2 review): absolute paths into the git root are "very bad", because CRP-253
needs the freedom of the drive letter and the path when LCM is used for sandboxing. All references inside the git root
must be relative to it ("Git_Repositories"). References outside the root (machine-installed tools) are not affected by
sandboxing and may stay absolute; there is no second root variable; a sandbox adjusts individual entries inside the
root (e.g. the runtimes table).

## 2. Gate 0 Contract

### Target State

T1 Canonical rule: references inside the git root are relative to it; code resolves the root at run time from its own
location or an explicit root parameter; docs write `LCM_Inventory/...` style paths. Outside the root, absolute paths
are allowed. Synced per RULE-AUTH-002.

T2 The stock is repaired: 240 files in LCM_AI (77), LCM_Inventory (126), LCM_Shared (11), LCM_Supervision (7) and
LCM_Tools (19) contain an absolute git-root path (outside data, logs, scratch and bundles; count of 2026-11-19 00:00:00).

T3 A check (readiness gate) reports new absolute in-root paths.

### Invariants and Exit Criteria

- Behaviour unchanged on the current machine; every changed script passes its syntax gate and tests.
- Exit: the count of T2 is 0 except documented exceptions (e.g. Windows scheduled task definitions outside the tree).

### Explicit Non-Goals

- Paths to machine tools outside the git root.
- Generated data under data/, logs and bundles (they are regenerated or historical).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Relation

- CRP-253 (sandboxing) depends on it; done in this session already: do.exe GetGitRoot, runtimes registry (CRP-361 review
  corrections). Planned with the JSON elimination and CRP-369 where the same files are touched.

## Operator Decisions (2026-11-19 17:32:57)

- Scope includes HaSSD06 and HaSSD06_Inventory (they live under the git root), besides the five LCM repositories.

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- DONE (documented exception of Test-LcmGitRootPaths.py, 2026-12-14 00:00:00): hook command in LCM_AI/.claude/settings.json names the hook script by an absolute in-root path (from BUG-370) [source: BUG-370 Implementation Plan BUG-370.md]

## Operator Remark 2026-12-13 00:00:00 (recorded by Claude during CRP-406 review)

- "crp 371 and preliminary ideas for a sandbox must be considered. when we chose to have a macrium mount as sandbox, i want to minimize the number of places that require changes to altering junctions and as few textual references."
- Findings 2026-12-13: 56 top-level junctions (root 8; `.agents` 23, `.githooks` 23, `.vscode` 6 incl. root), all with absolute `D:\Git_Repositories\LCM_AI\...` targets - NTFS junctions cannot be relative, so on a Macrium mount (e.g. `F:\Git_Repositories`) every one of them still points into the live `D:` tree. Relative directory symbolic links (`mklink /D .vscode LCM_AI\.vscode`) would resolve inside the mount without change (untested on a mounted image; needs the symlink privilege; Git and BC5 FollowSymLinks behaviour to be checked).
- Textual references: `LCM_AI/.vscode/settings.json` holds 5 absolute in-root paths (interpreter `D:\Git_Repositories\.venv\...`, 4 `python.analysis.extraPaths`, one of them to the non-existent `SharedModules`); `tasks.json` is already root-relative (``) but names `LCM_Inventory` 6 times. The `.venv` launchers embed the absolute interpreter path by design (regenerated, not repaired).

## Status Check 2026-12-14 00:00:00 (after BUG-407)

- Links: done by BUG-407 - every workspace link is a relative directory symlink (RULE-REV-008 item 7); a mounted image resolves them inside the image, so the junction part of the 2026-12-13 00:00:00 operator remark needs no sandbox adjustment any more.
- T1 (canonical rule text "references inside the git root are relative"): still open; RULE-REV-008 item 7 covers links only.
- T2: `Test-LcmGitRootPaths.py --warn`: 257 files / 714 lines (HaSSD06 20, HaSSD06_Inventory 10, LCM_AI 74, LCM_Inventory 118, LCM_Shared 11, LCM_Supervision 7, LCM_Tools 17). By kind: docs text/examples 178, docs `file:///D:/Git_Repositories/...` links 114, code default values/assignments 138, other code logic 128, JSON config values 34 (incl. `LCM_AI/.claude/settings.json` hook commands = BUG-393 item, `.agents/mcp_config.json`, `.copilot/Config.json`), code comments/headers 13, help texts 8.
- Outside the check scope (non-LCM repositories, own versions): AuthorizeMasterUser 18, BackgroundModifier 25, BGMSAMVInv 11, BootEntryManager 13, InstallFonts 9, MacriumTemplateUpdater 10, MSG file conversion 9, NextBootTray 9, OneDriveMaintenance 21, OutlookVBAConversion 9, ReEnableRadeonRx580 9, Rename_ByContent 9, RollingCalendar 10, SystemConfiguration 45, TimeStamper 13, VolumeInventory 15 files; root container 6 files (`.gitignore`, `.mcp.json`, `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `testResults.xml`).
- T3: check exists (Gate 3 of `Test-RepoReadiness.ps1`, warning mode); switch to failing after T2.

## Final Scope And Decisions (operator 2026-12-14 00:00:00)

- Scope: every repository below the git root plus the files of the root container (operator: "close 371 to a final state", "replace all possible references"); historical and generated data stays (`data/`, `logs/`, `scratch/`, `out/`, proposal bundles, `.copilot/History/`, `testResults.xml`).
- Code: LCM core and HaSSD06 / HaSSD06_Inventory derive the root from their own location (`$PSScriptRoot`, `__file__`, `%~dp0`); the other repositories install payloads outside the tree and use the existing machine variable `Git_Root` (no second root variable). DO commands are root-relative (daemon working folder = root). Claude Code `.mcp.json` uses `${Git_Root}`.
- Documentation: root-relative paths; `file:///` links became links relative to the document, computed between real (link-resolved) locations so they work through the `.agents` / `.claude` links.
- Documented exceptions (no reliable root variable in the host program): `LCM_AI/.claude/settings.json` (Claude Code hook commands; the project folder is not always the git root), `LCM_AI/.agents/mcp_config.json` (Antigravity).
- T1: RULE-ENV-003 (MethodEfficiencyPolicy) states the rule; adapter, quick reference and cross-reference synced.
- T3: `Test-LcmGitRootPaths.py` covers the whole root and fails on findings; `Test-RepoReadiness.ps1` gate 3 fails with it.
- Operator 2026-12-14 00:00:00 (same review): the word "junction" becomes "link" in prose everywhere below the root (docs, comments, help and message texts, Mermaid, JSON sentence values); names stay (`ReplaceByJunction.ps1`, `lcm_junction_guard.py`, `RelocateJunctions`, `Copy-JunctionsOnly`, `Update-CRJunctions`, identifiers, data values); "junction" stays where the specific kind is meant (`LinkType 'Junction'`, `is_junction()`, `mklink /J`, the symlink-versus-junction statements of RULE-REV-008 item 7 and BUG-407).

## Open Items

- DONE: T1, T2, T3 (see Walkthrough evidence); BUG-393 item (hook command in `.claude/settings.json`) closed as documented exception.
- Passed on to CRP-408: rename of the column `JunctionState` to `LinkState` (operator 2026-12-14 00:00:00).