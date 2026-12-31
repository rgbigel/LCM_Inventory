---
CRP-ID: BUG-519
column_name: details
title: "Items of another repository get two bundle folders and the written one is not the recorded one"
---
Found 2026-12-31 (CRP-510, CRP-514): the ledger bundle_dir of an item with an origin repository outside LCM points into that repository (placeholder documents), while the documents were written and the closing section added in LCM_Inventory/docs/Proposals (tools/lcm_closing.py takes the first match). Fix: one bundle per item, the closing tool and writers use the recorded one; merge the duplicates of CRP-510 and CRP-514.
