---
CRP-ID: BUG-415
column_name: details
title: "Show-Supervision writes a scratch copy of the Supervision Hub inside LCM_Supervision"
---
LCM_Supervision/tools/Show-Supervision.ps1 (lines 45-48, 95) creates LCM_Supervision/scratch/ and writes SUPERVISION_HUB.html there besides data/artifacts/SUPERVISION_HUB.html. RULE-LCM-034 / RULE-SUB-008 forbid scratch/ in child LCM_* repositories; the publish readiness check (Gate 7, LCM Inventory exclusivity) refused LCM_Supervision on 2026-12-19 (publish of CRP-363 / CRP-410). Workaround on 2026-12-19: the generated copy was deleted so the publish could finish; the next render recreates it. Fix: drop the scratch copy.
