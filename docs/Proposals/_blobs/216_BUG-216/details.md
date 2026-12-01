---
CRP-ID: BUG-216
column_name: details
title: "ShowCM Action Dispatch and Daemon Communication Failure for Proposals"
---
Fix ShowCM action dispatching nonexistent scripts (tools/Do-Proposal.ps1, etc.), correct silent error swallowing in executeDaemonCommand, and enshrine held and deferred validation in ProposalManager.psm1 and Invoke-ProposalAction.ps1.
