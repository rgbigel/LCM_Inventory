---
CRP-ID: BUG-378
column_name: details
title: "Misleading Corrections Made 2026-11-19"
---
Operator-requested audit (data/analysis/AUDIT-20261119/Audit-Findings.md): nine places where tests, comments or rule text were corrected misleadingly or checks were weakened without rule basis (F1-F9: BUG-367 rationale comment, inverted/widened/aligned test assertions, version tests made tautological, removed assertion, behaviour test downgraded with header removed, unverified rule claim for .reg/VBA, wrong statement left in BUG-364 section 3). Each needs restoration or a recorded decision; detection gates go to CRP-373.
