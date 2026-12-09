---
CRP-ID: BUG-399
column_name: details
title: "Commit routes after completion and junction guard for new repositories"
---
Found in CRP-396 (2026-12-09). (1) Submit-ReviewResult.ps1 -StagedOnly refuses once the item is completed, and Complete-Review.ps1 commits the whole worktree of each repo: no route commits only an item's own paths in its remaining repos (foreign WIP of CRP-358/397/398 in LCM_Inventory and LCM_AI would ride along). Workaround used: reinstate -Changes, then staged-only with -SkipLifecycleSynchronization, origin last. (2) The staged-only manifest rejects administrative paths (data/inventory.json, logs/cm_activity.log, docs/Proposals/_blobs/<item>/) although RULE-EFF-002 (BUG-395) requires administrative data to be committed with every commit; they stay uncommitted in LCM_Inventory. (3) A new repository gets no junction-guard patterns: the pre-push guard of Rename_ByContent reported missing /*, !/.agents/, !/.githooks/ (onboarding tool absent, CRP-298); the push itself succeeded.
