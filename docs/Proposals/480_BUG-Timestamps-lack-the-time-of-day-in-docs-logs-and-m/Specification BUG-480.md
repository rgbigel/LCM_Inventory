# Specification: BUG-480 - Timestamps lack the time of day


```yaml
CRP-ID: BUG-480
Title: BUG: Timestamps lack the time of day in docs, logs and messages
Scope: bug
Baseline-Version: 10.8
Author: rgbig, Claude
Date: 2026-12-29 16:57:12
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 6
App-ID: None
```

Date: 2026-12-29 16:58:14

Operator 2026-12-29: timestamp precision must be higher in all docs, logs and messages: include hh:mm:ss everywhere. Logs of older releases stay unchanged; old items without a time get 00:00:00. IMMEDIATELY, accepted in advance, governance off for the change, no tests, no version changes.

Exit: header and record dates carry hh:mm:ss; date writers emit it; rules RULE-INV-010, -020, -021 and RULE-GO-001 say so.
