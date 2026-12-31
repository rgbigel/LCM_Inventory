---
CRP-ID: CRP-522
column_name: details
title: "Fix completion problems inside the running item instead of opening new items"
---
Operator 2026-12-31: while cleaning up errors, or when an item cannot be completed, new BUGs and CRPs must be avoided where possible; they inflate the CM work and scramble the design and changes needed to reach the item goal. RULE-LCM-010 already says a bug found in unfinished work joins the running or a recent item of the same goal, but nothing enforces it: decide how the tools support it (for example a reopen of a just completed item, or a required reason for a new item during a completion). Includes the fault recorded as BUG-521: the completion record stays uncommitted for items whose documents are in another repository (tools/lcm_closing.py writes after the review commits).
