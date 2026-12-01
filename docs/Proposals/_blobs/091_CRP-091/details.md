---
CRP-ID: CRP-091
column_name: details
title: "Active Notification Count Template Sensor Default Value Fix"
---
Append default(0) and int(0) filter to eliminate invalid sensor state validation errors. (Re-instated as CRP-091 with verified final state 'pushed' from historical #31 / CR-2026-042).
