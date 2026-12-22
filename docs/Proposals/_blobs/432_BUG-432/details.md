---
CRP-ID: BUG-432
column_name: details
title: "BUG: BCR refreshes an open review window that compares an older baseline"
---
Operator 2026-12-22 (BUG-429 review): bcr_baselines.json names the newest baseline on G: (identity 2026-12-21 14:29:52), but BCR for BUG-429 refreshed the review window opened yesterday against F: (identity 2026-12-20 16:15:12), so the review compared the older baseline. RULE-REV-012: without a pin the newest completed image is the baseline; a refresh is only for the same review (same compare roots). Target: an open window whose baseline is not the one BCR resolves is not refreshed; BCR opens the review against the resolved baseline (the old window is left to the operator, never closed by the tool).
