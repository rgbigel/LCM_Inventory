---
CRP-ID: CRP-452
column_name: details
title: "DO Daemon Caller Authentication By Secret"
---
Operator 2026-12-26 (former workplan decision D-36): the DO daemon authenticates callers by a secret that a web page cannot obtain, never by a self-declared caller field. The CRP-309 tokens are inadequate; the BUG-347 guard (foreign origin 403, non-JSON 415) is only the first layer. The current daemon code has not been checked against this.
