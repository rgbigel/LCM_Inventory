---
CRP-ID: BUG-375
column_name: details
title: "Tests Write Intent Statistics Into The Live Store"
---
tests/ToolIntentMetrics.Tests.ps1 (and a second test) call Update-LcmToolIntentCall (modules/LcmToolCatalog.psm1:943), which writes call_count / last_called_at into the live config/tool_intents.json: every readiness gate run changes live statistics. Found by the CRP-358 parallel session 2026-11-19. Tests must use an isolated store.
