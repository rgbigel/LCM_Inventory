---
CRP-ID: CRP-053
column_name: details
title: "Resolve processed State Inconsistency Between RULE-LCM-002 and RULE-LCM-007 Canonical State Enum"
---
RULE-LCM-002 references a processed state after do #n command execution, but RULE-LCM-007 defines the canonical state enum as: bug | suggested | approved | deferred | rejected | completed | pushed. The term processed does not appear in the canonical enum. Determine the authoritative state name and update rule files consistently. Operator position: canonical states must not change without explicit approval - this CRP resolves the documentation inconsistency only.
