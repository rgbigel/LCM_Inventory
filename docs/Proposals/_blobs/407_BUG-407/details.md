---
CRP-ID: BUG-407
column_name: details
title: "BUG: Junctions In Git_Repositories Become Relative Symlinks"
---
Absolute junction targets (D:\Git_Repositories\LCM_AI\...) make every junction inside a mounted Macrium baseline resolve to the live workspace, so BCR compares live vs live on all junction paths. Replace all junctions under Git_Repositories by relative directory symlinks (Developer Mode: no elevation); same in the mounted baseline G:. Operator 2026-12-14: IMMEDIATELY, force all changes, no formal review, test only .agents first.
