---
CRP-ID: CRP-221
column_name: details
title: "Distinguish Cancelled vs Rejected & Preserve Baseline Scratchpad Timestamps"
---
Codify distinction between Cancelled (administrative withdrawal at Gate 1 without code reverts) and Rejected (implementation rejection at Gate 2 with active rollback to pre-CRP baseline) in RULE-LCM-002/007, preserve historical file timestamps on review scratchpads (BCompareBaseline/CompactBCompareReview), and enforce single-tab idempotency in BCR.
