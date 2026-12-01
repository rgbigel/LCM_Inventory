---
CRP-ID: BUG-367
column_name: details
title: "BCR Preflight Rejects BC Profile Directory Handling"
---
Invoke-MacriumDailyBcrBaseline.ps1 throws when the _LCM Beyond Compare profile uses directory handling dirShowAll; operator 2026-11-19: the check is not required (option B), remove it.
