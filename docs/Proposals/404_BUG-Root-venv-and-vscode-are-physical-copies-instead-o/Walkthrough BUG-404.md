# Walkthrough: BUG-404 - Root .venv and .vscode are physical copies instead of junctions into LCM_AI

Module: docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Walkthrough BUG-404.md
Purpose: Path taken and test evidence for BUG-404.
Path: LCM_Inventory/docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Walkthrough BUG-404.md
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-13 15:24:10

---

## 1. Path Taken

- 2026-12-13: operator report; analysis showed only the root `.vscode` is read by VS Code (single repository workspace folder), so the root content is authoritative and the LCM_AI-only task content was reconciled into it (Specification section 2).
- `.venv` was in use by the HA MCP server (`.venv\Scripts\python.exe`, started by the Claude session); the directory rename on the same volume succeeded anyway, the process kept running, and the junction restored the original path.
- Backup of the former root `.vscode` taken to the Claude session scratchpad before removal.
- Root index: `.vscode/settings.json` and `.vscode/tasks.json` removed with `git rm --cached` (no file deleted; content now tracked by LCM_AI).
- Gate 2 remark (operator): ".vscode in _inventory?? all of them only in LCM_AI". Everything search and the F: baseline show no `LCM_Inventory/.vscode`; the only further LCM copy was `LCM_Shared/.vscode` (removed, task merged, backup in the scratchpad).
- Second Gate 2 remark (operator): all LCM_AI dot-folders only as junctions elsewhere, unmanaged repositories included (onboarding). Inventory by direct listing of every repository; reconciled `.vscode` (5) and root `.github`; child `.github` held for Q2. Backups of every removed folder: Claude scratchpad `bug404-backup`.
- Operator: `.github` is per repository like `.git`; root `.github` reverted. `git restore --staged .github` triggered the BUG-395 post-checkout alarm "guard pattern missing: !/.venv/, !/.vscode/"; git commands stopped, operator informed.
- Observed, not changed: `agy.exe` is not installed in the venv (LCM_AI README/Implementation name it); the base interpreter is 3.14.10 while `pyvenv.cfg` records 3.14.7 (venv still works).

## 2. Test Evidence (2026-12-13 15:24:10)

| Check | Result |
|:---|:---|
| `.venv`, `.vscode` at root | Junction -> `LCM_AI\.venv`, `LCM_AI\.vscode` |
| `.venv\Scripts\python.exe` / `pip` through the junction | 3.14.10, `import google` OK; pip 26.2.1 |
| HA MCP server (PID 22524) after the move | still running |
| `tasks.json`, `settings.json` via root path | `ConvertFrom-Json` OK |
| Changed files | UTF-8 without BOM, LF |
| LCM_AI ignores `.venv/` | `check-ignore` OK |
| Task targets (`Initialize-AdminMode.ps1`, `Invoke-LcmDecisionGate.ps1`) | resolve under `\LCM_Inventory\tools` |
| `lcm_doc_check.py gate --repo LCM_AI --repo LCM_Inventory --items BUG-404` | exit 0 |
| Merged `tasks.json` (4 tasks) | `ConvertFrom-Json` OK; `LCM_Shared\tools\Test-RepoReadiness.ps1` exists |
| Q3 A `tasks.json`: 3 guarded commands parsed (`Parser::ParseInput`, 0 errors) and simulated with `${workspaceFolder}` = root and = `BootEntryManager` | root: LCM_Inventory tools, readiness in picked repo; child: `..\LCM_Inventory` tools, readiness in the child itself |
| "Initialize ADMINMODE" command run for real from the root | exit 0 |
| Physical LCM_AI dot-folders outside LCM_AI (all repositories and root) | only `.github` (repository-own by decision) |
| Root `.github` reverted: 4 files byte-identical to the backup, `agents` junction restored | OK |
| Doc gate (LCM_AI, LCM_Inventory, LCM_Shared) after amendment 2 | exit 0 |
| `.vscode` in LCM repositories (`es.exe`) | only `LCM_AI/.vscode` and `LCM_AI/templates/repo-scaffold/.vscode`; root = junction |