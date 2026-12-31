---
CRP-ID: CRP-516
column_name: details
title: "Clean up tools that no repository holds and nothing calls"
---
Operator 2026-12-31: there are very many tools which are neither part of a repository nor called anywhere in LCM; clean them up in the manner of the duplicate elimination (CRP-505, CRP-508): list first, operator decides, then act. Carried open points of CRP-515: decide whether tools/Test-RealRepoProposalCleanup.ps1 is still needed; compare the two Test-OneDriveSync.ps1 copies (SystemConfiguration, OneDriveMaintenance).
