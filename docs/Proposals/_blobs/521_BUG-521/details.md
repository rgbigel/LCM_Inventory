---
CRP-ID: BUG-521
column_name: details
title: "Completion record stays uncommitted for items of another repository"
---
Found 2026-12-31 (CRP-514, BUG-520): tools/lcm_closing.py writes the completion record and the Specification status after the review commits; the bookkeeping commit covers LCM_Inventory only, so a bundle in another repository stays modified.
