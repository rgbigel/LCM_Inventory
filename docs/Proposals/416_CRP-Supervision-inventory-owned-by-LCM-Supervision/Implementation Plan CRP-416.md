# Implementation Plan: CRP-416 - Supervision inventory owned by LCM_Supervision

Date: 2026-12-20 15:24:42

Segments (RULE-LCM-018): S1 repository and store, S2 tools, S3 live hub, S4 rules and core lists.

| File | Change | Gate 0 clause |
|:---|:---|:---|
| `LCM_Supervision_Inventory/` (new: README, AGENTS.md `Elevation: User`, docs incl. `DataDesign-Supervision.md`, `tools/lcm_supervision_store.py`, `tests/test_lcm_supervision_store.py`, `data/supervision.sql`, `.gitignore`, `.gitattributes`, links `.agents` / `.githooks`) | new repository with store, migration, tests | T1, T2, T4 |
| `LCM_Supervision/tools/Invoke-SupervisionRunner.ps1`, `Manage-SupervisionTask.ps1`, `Show-Supervision.ps1`, `Test-RepoReadiness.ps1`, `tests/SupervisionEngine.Tests.ps1` | store instead of JSON files; `-TaskJsonBase64` | T3 |
| `LCM_Supervision/assets/SUPERVISION_HUB.html` | live data (`LcmDisplayApply`), real actions through DO | T3 |
| `LCM_Supervision/data/supervision_catalog.json`, `supervision_history.jsonl` | deleted (retired) | T2 |
| `LCM_Inventory/tools/lcm_data_service.py`, `lcm_display_registry.py` | view `supervision`, live hub | T3 |
| `LCM_Inventory` core lists (10 files), `LcmToolScanLocations.psm1` | new repository in the core | T4, T5 |
| `LCM_AI/.agents/rules` (RULE-REV-007, RULE-LCM-034, RULE-SUB-008, RULE-DOC-013), Claude adapters, `translation/CANONICAL_HASHES.md`, `LCM_AI/docs` | governed list | T5 |
| root `.gitignore` | `/LCM_Supervision_Inventory/` | T4 |