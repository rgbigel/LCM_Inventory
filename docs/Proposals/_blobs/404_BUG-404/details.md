---
CRP-ID: BUG-404
column_name: details
title: "Root .venv and .vscode are physical copies instead of junctions into LCM_AI"
---
Operator 2026-12-13: workspace root .venv and .vscode are physical directories instead of junctions into LCM_AI (like .agents, .claude, .copilot, .githooks, docs). .vscode differs from LCM_AI/.vscode (root: settings.json + tasks.json, tracked by the root repo; LCM_AI: tasks.json only, never read by VS Code because only D:/Git_Repositories is a workspace folder). .venv exists only at the root. Target: physical home in LCM_AI, root junctions, one reconciled .vscode content.
