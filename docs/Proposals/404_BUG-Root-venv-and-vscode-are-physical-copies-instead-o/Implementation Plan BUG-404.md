# Implementation Plan: BUG-404 - Root .venv and .vscode are physical copies instead of junctions into LCM_AI

Module: docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Implementation Plan BUG-404.md
Purpose: Concrete changes per file for BUG-404.
Path: LCM_Inventory/docs/Proposals/404_BUG-Root-venv-and-vscode-are-physical-copies-instead-o/Implementation Plan BUG-404.md
Authors: Rolf, Claude
Version: 10.8.4
Date: 2026-12-13 15:23:12

---

| Repository | Path | Change |
|:---|:---|:---|
| (filesystem) | `.venv` | moved to `LCM_AI/.venv`; root junction `.venv` -> `LCM_AI\.venv` |
| (filesystem) | `.vscode` | root folder removed; root junction `.vscode` -> `LCM_AI\.vscode` |
| LCM_AI | `.vscode/settings.json` | new (root content, meta path, 8.1.2) |
| LCM_AI | `.vscode/tasks.json` | reconciled (Specification section 2) |
| LCM_AI | `.gitignore` | `.venv/` |
| LCM_AI | `docs/Implementation.md` | section 3: physical home and junctions |
| Git_Repositories (root) | `.gitignore` | `/.vscode/`, `/.vscode` |
| Git_Repositories (root) | `.vscode/settings.json`, `.vscode/tasks.json` | removed from the root index (`git rm --cached`) |
| BackgroundModifier, BGMSAMVInv, BootEntryManager, OutlookVBAConversion, VolumeInventory | `.vscode/` | physical folder -> junction to `LCM_AI\.vscode`; tracked files removed from the index; `/.vscode/` in `.git/info/exclude` |
| LCM_AI | `templates/repo-scaffold/.vscode/`, `templates/repo-scaffold/.githooks/` | removed (Q1) |
| LCM_AI | `docs/LCM-Onboarding-Architecture.md`, `docs/Architecture.md` section 5 | dot-folder junction rule, layout |
| (local git configuration) | `.git/info/sparse-checkout` of every repository | junction guard re-applied (Q4) |
| LCM_Shared | `.vscode/tasks.json` | removed (task moved into `LCM_AI/.vscode/tasks.json`) |
| LCM_Inventory | `docs/Implementation.md` | ADMINMODE task row names the physical path |