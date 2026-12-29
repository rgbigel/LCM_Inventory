# Specification: BUG-404

Module: docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Specification BUG-404.md  
Purpose: Root .venv and .vscode are physical copies instead of junctions into LCM_AI  
Path: LCM_Inventory/docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Specification BUG-404.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-13 15:22:09

```yaml
CRP-ID: BUG-404
Title: Root .venv and .vscode are physical copies instead of junctions into LCM_AI
Scope: bug
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-13 15:22:09
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-13: workspace root .venv and .vscode are physical directories instead of junctions into LCM_AI (like .agents, .claude, .copilot, .githooks, docs). .vscode differs from LCM_AI/.vscode (root: settings.json + tasks.json, tracked by the root repo; LCM_AI: tasks.json only, never read by VS Code because only D:/Git_Repositories is a workspace folder). .venv exists only at the root. Target: physical home in LCM_AI, root junctions, one reconciled .vscode content.
- Review: this Specification; Plan and Walkthrough record the changes and evidence.

## 2. Gate 0 Contract
### Target State
- `LCM_AI/.venv` and `LCM_AI/.vscode` are the only physical copies; the workspace root `.venv` and `.vscode` are NTFS directory junctions to them (same pattern as `.agents`, `.claude`, `.copilot`, `.githooks`, `docs`).
- `.vscode` holds one reconciled content, tracked by LCM_AI only; the root repository ignores `/.vscode/` (as `/docs/`, BUG-395); LCM_AI ignores `.venv/`.

### Reconciliation (findings 2026-12-13 00:00:00)
- VS Code reads only the root copy: the workspace `Solution.code-workspace` has `D:/Git_Repositories` as its only repository folder, so `LCM_AI/.vscode/tasks.json` was never in effect.
- Root `settings.json` (8.1.1): taken over unchanged (meta path and version 8.1.2).
- Root `tasks.json`: taken over ("Initialize ADMINMODE" on folderOpen, "Flush VSCode Buffers").
- LCM_AI `tasks.json`: "Flush VSCode Buffers" is identical (kept once); "LCM: Run Decision Gate" kept with its path anchored at `${workspaceFolder}\LCM_Inventory\tools\` (the old relative `..\LCM_Inventory` only worked with LCM_AI as folder); "Governance Cycle" dropped: its scripts `LCM_AI/tools/Generate-Log.ps1` and `Advance-Governance.ps1` do not exist. Its `"version": "10.2.0"` was invalid for the VS Code tasks schema (must be `2.0.0`).
- Scope amendment (operator 2026-12-13 00:00:00, at Gate 2: "all of them only in LCM_AI"): no `.vscode` folder in the other governed repositories. Only `LCM_Shared/.vscode/tasks.json` existed (LCM_Inventory, LCM_Supervision, LCM_Tools have none, live or in the F: baseline); it was never in effect either. Its task "Test Repository Readiness" moved into `LCM_AI/.vscode/tasks.json` as "LCM_Shared: Test Repository Readiness" (cwd `${workspaceFolder}\LCM_Shared`), the folder removed.
- Scope amendment 2 (operator 2026-12-13 00:00:00, at Gate 2): "all '.'-folders in LCM_AI should only be in other repos as junctions" - governed or not, because every repository is to be onboarded. LCM_AI dot-folders: `.agents`, `.claude`, `.copilot`, `.githooks`, `.github`, `.venv`, `.vscode`. Physical copies found (2026-12-13 00:00:00): `.vscode` in BackgroundModifier, BGMSAMVInv, BootEntryManager, OutlookVBAConversion, VolumeInventory; `.github` at the root and in AuthorizeMasterUser, BackgroundModifier, BGMSAMVInv, BootEntryManager, LCM_Shared, SystemConfiguration, VolumeInventory. `.agents`, `.githooks` are junctions everywhere already.
  - `.vscode` (5 repositories): the identical "Test Repository Readiness" task (BackgroundModifier, BGMSAMVInv, BootEntryManager, VolumeInventory, earlier LCM_Shared) became one task "LCM: Test Repository Readiness" with a repository pick list; OutlookVBAConversion `settings.json` (Python 3.13 interpreter, black / pylint / mypy settings, Command Prompt terminal) dropped: never in effect, it contradicts the workspace settings (`.venv`, PowerShell 7), and `python.formatting.*` / `python.linting.*` are retired VS Code Python settings. Each folder is now a junction to `LCM_AI/.vscode`, removed from its repository index, excluded in `.git/info/exclude` (pattern of `.githooks`, BUG-395).
  - Root `.github`: `extensions/lcm-control-hub/` and `hooks/lcm-guardrails.json` moved into `LCM_AI/.github` (the former `agents` junction dropped), root `.github` is a junction, root ignores `/.github/`.
  - Open (Q2): the child `.github` folders hold repository-specific content, `agents/RepoAgentIndex.md` (7 repositories, each different) and `VolumeInventory/.github/workflows/ci.yml` (GitHub Actions reads workflows only from the repository's own committed `.github/workflows`); they cannot become junctions without a decision.
- Conflict found at Gate 2 (operator question: were the junction sources analyzed?): the shared tasks were root-oriented; a repository opened as its own folder (not the operator's practice, which always opens the Solution workspace) would fail "Initialize ADMINMODE" on folder open. Q3 A (operator 2026-12-13 00:00:00): every task finds its target from the folder it runs in (workspace root or one repository) and skips quietly when the target is absent. Root `.github` content checked: `extension.mjs` builds paths from the process working directory, `lcm-guardrails.json` runs with cwd `.`; both unaffected by the junction.
- Operator decision 2026-12-13 00:00:00 (replaces Q2): `.github`, like `.git`, belongs technically to its own repository and is never shared into LCM_AI. The root `.github` junction was reverted (`extensions/`, `hooks/` moved back, byte-identical to the backup; `agents` junction to `LCM_AI/.github/agents` as before; root `.gitignore` and index restored); the seven child `.github` folders stay physical. `RepoAgentIndex.md` controls nothing technically (onboarding-generated agent description, 2026-08). Exempt from the dot-folder rule: `.git`, `.github`.
- Q4 (operator 2026-12-13: apply): the BUG-395 junction guard alarmed at the next git command: the new junctions (`.venv`, `.vscode` at the root; `.vscode` in BackgroundModifier, BGMSAMVInv, BootEntryManager, OutlookVBAConversion, VolumeInventory) have no sparse-checkout guard pattern yet (`lcm_junction_guard.py --apply`); applied to all repositories, `--check` clean.
- Q1 (operator 2026-12-13: scaffold now): `LCM_AI/templates/repo-scaffold/` no longer holds `.vscode/` (`settings.json.template`, `tasks.json.template`) nor `.githooks/` (`pre-push`, superseded by the shared hook set, BUG-395); no code reads the scaffold yet (onboarding engine planned in CRP-298), so the change is templates plus documentation: `docs/LCM-Onboarding-Architecture.md` Phase 2 lists the dot-folder junctions and the rule, Phase 3 instantiates no LCM_AI dot-folder; `docs/Architecture.md` section 5 shows `.agents`, `.githooks`, `.vscode` as junctions and `.github` as repository-own.
- `.venv` existed only at the root: moved unchanged (rename on the same volume); launchers keep their absolute `D:\Git_Repositories\.venv\...` paths, which resolve through the junction.

### Invariants and Exit Criteria
- Interpreter `.venv\Scripts\python.exe` and `pip` run through the junction; running processes (HA MCP server) unaffected.
- Both JSON files parse; VS Code applies settings and runs "Initialize ADMINMODE" at workspace open (operator live test).
- Main documentation (LCM_AI and LCM_Inventory Implementation.md) names the physical home.

### Explicit Non-Goals
- No new junctions where a repository had no copy (dot-folders appear in other repositories only as junctions, never required).
- No change to the other repositories' own `.vscode` folders, to the settings' content, or to the absolute paths inside `settings.json`.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.