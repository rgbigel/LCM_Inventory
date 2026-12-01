---
CRP-ID: BUG-311
column_name: details
title: "[BUG] Repair Macrium Daily Baseline Selection, BCompare Non-Interference, and Direct Intent Mapping"
---
Fix fast-path baseline selection to prioritize today completed backup images over yesterday stale mounts, eliminate premature BCompare process killing and single-window assertions, implement interim tool_intents.json direct goal mapping, and re-inforce execution governance rules.
