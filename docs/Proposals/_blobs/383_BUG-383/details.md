---
CRP-ID: BUG-383
column_name: details
title: "Learned Advice Review Blocks Push Although Never Reviewed"
---
Operator 2026-11-20: learned advice is administrative data / an artifact and is never reviewed; the push gate in Invoke-LCM_Push.ps1 (RULE-CTX-005 "review candidates before publish") refused the GoodNight push because one candidate was pending. Target: candidates no longer block a push and need no operator review (accepted by the contributing host); RULE-CTX-005 and the gate changed accordingly (rule change: ADMINMODE, RULE-AUTH-002 sync).
