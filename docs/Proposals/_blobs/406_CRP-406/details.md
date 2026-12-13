---
CRP-ID: CRP-406
column_name: details
title: "Governed commits take the disk state; the Git index is never a state of its own"
---
Operator 2026-12-13 (during CRP-405 COMPLETE): LCM looks only at the disk, never at Git internals; Git should consider everything on disk automatically as staged. Evidence: a failed COMPLETE left 103 paths staged in LCM_AI; the rerun refused ("no committable RHS worktree changes") until the index was reset by hand.
