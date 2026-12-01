---
CRP-ID: BUG-336
column_name: details
title: "ProposalManager Tests Write Into Live Workspace"
---
ProposalManager.Tests.ps1 writes into the live ledger, DB, bundles, session registers and App catalog; isolate it.
