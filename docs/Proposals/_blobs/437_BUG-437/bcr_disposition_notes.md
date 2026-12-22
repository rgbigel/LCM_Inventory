---
CRP-ID: BUG-437
column_name: bcr_disposition_notes
title: "BUG: PUBLISH lockstep preflight refuses a core repository whose remote the push would create"
---
BUG-437: the PUBLISH lockstep preflight accepts a core repository without a remote when the push creates it (NeedsRemote, CRP-406 revision 3; operator rule: a missing remote is created first, then pushed); LCM_PushEligibility 10.8.5, Pester 25/25, Implementation 10.8.27. Operator COMPLETE 437 (2026-12-22).
