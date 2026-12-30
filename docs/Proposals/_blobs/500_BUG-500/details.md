---
CRP-ID: BUG-500
column_name: details
title: "System-1 client does not speak the strands-decider request and response format"
---
Found 2026-12-30 (CRP-498 test): Invoke-LcmSystemOneClient.ps1 posts proposal_id/context/intent/timestamp to /v1/systemone; strands-decider 0.5.0 requires state and questions and answers 422. The client also reads choice/decision/confidence at the top level, the server returns them below answers.<name>. Not fixed; LEV stays out of rule checking.
