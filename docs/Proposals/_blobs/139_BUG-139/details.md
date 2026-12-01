---
CRP-ID: BUG-139
column_name: details
title: "Pushed Proposal Immutability, Sequence Integrity, and Origin Traceability"
---
Enforce strict immutability of already-pushed and completed proposals in Configuration Management. Prevent sequence ID collisions or overwrites of past proposals. Mandate that all follow-up bugs and regression fixes receive fresh monotonic sequence numbers and explicitly cross-link to their originating parent proposals.
