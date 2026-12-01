---
CRP-ID: BUG-349
column_name: bcr_disposition_notes
title: "Push Bundle Check Ignores LCM Inventory Bundle Home"
---
Operator 2026-11-17: complete 349. Push bundle check uses LCM_Inventory for governed LCM_* bundles and only warns; push commits SQL ledger projections before pushing; RULE-EFF-001/002 amended (bookkeeping never aborts).
