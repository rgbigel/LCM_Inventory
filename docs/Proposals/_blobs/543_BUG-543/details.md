---
CRP-ID: BUG-543
column_name: details
title: "Major cleanup: faults that block its next use"
---
Faults in LCM_Inventory/tools/Invoke-LcmMajorCleanup.ps1 (CRP-355) that stand in the way of its next use. Found by reading the code on 2027-01-01; its 5 tests pass and no run was made on the workspace.
1. The release register in Major_Version_Milestone_Rollup.md has no row for 11.0.0 and nothing adds one: at major 12 -Report stops.
2. The "no release above major" message is never shown: under StrictMode the empty array index fails first.
3. The reconciliation step calls Sync-LcmProposalsDb.ps1 -Action Verify, which reports retired for the live store.
4. The further deletion candidates are a fixed list of 10.x one-off files, partly in the removed Cmd folder.
5. -Apply checks that an entry stays in the workspace on the unnormalized path, so a path with .. passes.
6. The ledger file gets a fixed header version 10.7.4, and the log block is written with CRLF.
7. Scope: scratch and Deletions folders (RULE-DOC-006) are never selected. New item because: Self-found faults in a permanent tool (RULE-LCM-010); no open item covers the major cleanup (2027-01-01).
