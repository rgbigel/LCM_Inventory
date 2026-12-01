---
CRP-ID: CRP-357
column_name: details
title: "Single Complete-Review Tool With Review Completion Atoms"
---
Analysis 2026-11-18 (topic B): Submit-ReviewResult.ps1, Complete-ReviewCohort.ps1 and the complete/accept/proceed branches of Invoke-ProposalAction.ps1 overlap (staging, commit, receipts, lifecycle; auto-transition written four times). Target: one Complete-Review.ps1 (resolve target item or cohort, read-only plan over all changed governed repositories and open obligations, commit per repository, lifecycle once), pure parts in LcmReviewCompletionAtoms.psm1; old scripts become one-release forwarding shims, then retired with launchers and catalog rows; records aligned with RULE-REV-005/007 (receipt name, change_requests.json, version in log line).
