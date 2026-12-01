---
CRP-ID: CRP-199
column_name: details
title: "BCR -- Live junction naming simplification and post-commit CRP dir purge"
---
Remove redundant _CRP-nnn suffix from Live junction name (CRP already in parent dir). Add post-commit purge of entire BC_Review\CRP-nnn\ dir in Submit-ReviewResult. Fix stale-junction cleanup pattern in BCR.
