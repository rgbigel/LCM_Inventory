---
CRP-ID: BUG-467
column_name: details
title: "Forward state transitions must require the readiness checks"
---
verify / proceed moved items with nothing built (BUG-460, Hub test) and without documentation; only completion checked. Operator 2026-12-27: all forward state transitions (accept, doit, complete) require the rules checked, including documentation.
