---
CRP-ID: CRP-355
column_name: details
title: "Major Version Cleanup With In-Place Log And Proposal Ledger"
---
Operator 2026-11-18: a manually triggered cleanup with a new design, because earlier partial cleanups left dead code. After two changes of the major version (current M, delete items of M-2 and older), old items are deleted completely in logs and Proposals; what remains is an in-place log and a proposal ledger, the latter listing the completed proposals. Proposals that are held or otherwise unfinished business are kept regardless of their major version. The cleanup is triggered manually. Include suggestions for further deletions at cleanup.
