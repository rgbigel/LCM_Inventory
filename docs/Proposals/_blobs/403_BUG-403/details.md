---
CRP-ID: BUG-403
column_name: details
title: "Main documentation not updated at completion"
---
Operator 2026-12-12: at the end of every CRP or BUG - in fact at every commit - the main documentation (each repository's Architecture.md, Requirements.md, Implementation.md, App docs, README) MUST be updated to the code; the proposal bundle is not that documentation (it is history and is purged at push). This is not enforced: Complete-Review.ps1, Submit-ReviewResult.ps1 and Invoke-LCM_Push.ps1 contain no documentation step; RULE-DOC-011 / RULE-LCM-019 / RULE-LCM-025 state the duty without a gate. Evidence 2026-12-12: Implementation.md 3.4 still described the BUG-348 currency logic replaced by CRP-397; BUG-401 (pushed) is in no main document. The operator expects a large divergence between documentation and code from earlier CRPs/BUGs.
Target: (1) every completion commits code only together with the matching main-documentation change (or a recorded "no documentation impact" statement); (2) the existing divergence is measured and closed.
