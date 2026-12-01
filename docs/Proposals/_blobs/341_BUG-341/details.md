---
CRP-ID: BUG-341
column_name: details
title: "Cohort BCR Launches Per Member With Stale Remount"
---
Invoke-ProposalAction -Action bcr COH-331 (6 members) ran one BCR per member instead of one joint cohort BCR (RULE-LCM-002): 6 remounts of the same 07-07 image and 6 Beyond Compare windows within 6 min. Staleness check compares snapshotSaved 2026-11-14 22:37:12 instead of the mounted image date, so F: is always stale (RULE-REV-012). Members were not moved to in_review.
