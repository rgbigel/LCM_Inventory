---
CRP-ID: CRP-355
column_name: reinstatement_changes
title: "Major Version Cleanup With In-Place Log And Proposal Ledger"
---
Found 2026-11-18 23:30 (CRP-357 regression run): compacted ledger rows lack origin_repo, bundle_id, author, progress_state, priority; ProposalManager reads origin_repo on every row and fails under StrictMode (cohort/repository resolution). Restore the fields from HEAD, keep details empty; compaction keeps the common row fields.
