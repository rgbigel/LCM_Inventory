---
CRP-ID: BUG-262
column_name: details
title: "[BUG] Prevent post-commit lifecycle synchronization failures"
---
CRP-261 Gate 2 completion created commit 10a894b before failing to synchronize the ledger when the proposal omitted cr_id and had not entered in_review. The fix safely matches optional identity fields and requires in_review before any commit.
