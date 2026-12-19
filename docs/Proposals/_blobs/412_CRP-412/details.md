---
CRP-ID: CRP-412
column_name: details
title: "Rule files state the LCM version since which their rule text is unchanged"
---
Every rule file (LCM_AI/.agents/rules/*.md and the Claude adapter projections) carries a header line that states since which LCM version its rule text is unchanged (Content-Since), next to Version (current LCM version). First fill by script from file history (text without header compared); history not traceable before the CRP-246 move is stated as such, never guessed. Afterwards maintained automatically by the rule drift check on every LCM_AI commit touching rules (text changed -> current version; header-only change -> unchanged). Rule change: RULE-DOC-003 header field (ADMINMODE, AGENTS.md, cross-reference, host adapters). Optional: ShowRules column. Order: after CRP-410 and CRP-363 (operator 2026-12-19).
