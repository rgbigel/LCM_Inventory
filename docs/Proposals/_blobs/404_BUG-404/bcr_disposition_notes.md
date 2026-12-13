---
CRP-ID: BUG-404
column_name: bcr_disposition_notes
title: "Root .venv and .vscode are physical copies instead of junctions into LCM_AI"
---
BUG-404: LCM_AI dot-folders reach other repositories only as junctions (.git and .github stay repository-own). Root .venv and .vscode are junctions into LCM_AI; .vscode reconciled into LCM_AI (folder-independent tasks, readiness task with repository pick list); .vscode junctions in BackgroundModifier, BGMSAMVInv, BootEntryManager, OutlookVBAConversion; LCM_Shared .vscode removed; scaffold without .vscode/.githooks templates; junction guard re-applied (operator Gate 2 acceptance 2026-12-13)
