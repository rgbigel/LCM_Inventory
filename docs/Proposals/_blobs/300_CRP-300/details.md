---
CRP-ID: CRP-300
column_name: details
title: "[CRP] Commit current LCM 10.0.0 version alignment in non-LCM repositories"
---
Complete and commit the already-reviewed current-version metadata alignment in exactly five repositories: AuthorizeMasterUser, BackgroundModifier, BGMSAMVInv, BootEntryManager, and VolumeInventory. The changes update only current item-version declarations below 10.0.0 to 10.0.0; historical changelog entries and terminal BUGs remain unchanged. No functional code changes are in scope. The operator accepted the full-workspace Beyond Compare review on 2026-10-20. This CRP establishes the formal review/commit scope and per-repository receipts; it does not authorize push.
