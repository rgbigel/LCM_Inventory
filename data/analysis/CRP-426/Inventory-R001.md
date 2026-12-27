# CRP-426 Inventory R001: Shared, Supervision, Tools

Module: data/analysis/CRP-426/Inventory-R001.md
Purpose: Inventory of units against the documents (CRP-422 method).
Path: LCM_Inventory/data/analysis/CRP-426/Inventory-R001.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Evidence (run R001)
Date: 2026-12-27

---

Method: code files (ps1, psm1, py, go, js) outside tests, data, docs, logs, scratch and DoT; missing = not named in
Implementation.md; contradicting = a document names a file that exists nowhere in the workspace. Behaviour described
in prose was not compared line by line.

- LCM_Shared: 8 units; missing before: none
- LCM_Supervision: 6 units; missing before: tasks/bluetooth/BleSupervisionTask.py, tasks/system/MouseFlickerSupervision.ps1
- LCM_Supervision_Inventory: 1 units; missing before: none
- LCM_Tools: 78 units; missing before: tools/Test-RepoReadiness.ps1

LCM_Tools name hits were file names with spaces (no defect). Follow-up: CRP-473.
