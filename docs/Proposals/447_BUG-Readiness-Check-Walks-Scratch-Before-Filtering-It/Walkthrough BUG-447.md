# Walkthrough: BUG-447 - Readiness Check Walks Scratch Before Filtering It

Date: 2026-12-24 16:33:52

Not written yet: records the path taken (deviations, decisions made without the operator, issues on the way) and the test evidence during implementation.

## Path Taken and Evidence (2026-12-24 00:00:00)

- Cause: the publish of CRP-430 took 293 s; `Test-GeneralReadiness.ps1` for LCM_Inventory took 159-174 s, of which gate 2 71 s and gate 3 76 s: each listed the whole repository (49,855 files, 44,984 of them in `scratch/claude/from-C-20261222`) and filtered afterwards.
- Old temp folder `LCM_Inventory/scratch/claude/from-C-20261222` deleted (operator 2026-12-24 00:00:00; no links inside).
- `tools/Test-GeneralReadiness.ps1` 10.8.6: one listing, excluded folders and links never entered; `docs/Implementation.md` 10.8.33.
- PowerShell parser 0 errors. All checked repositories pass before and after. After the folder deletion, old vs. new script: root 26.9 s -> 0.3 s, LCM_Inventory 13.0 s -> 5.6 s, LCM_AI 7.7 s -> 0.7 s, LCM_Tools 1.3 s -> 0.6 s.
- Behaviour change: the old listing followed links into LCM_AI (`.agents`, `.githooks`, and at the root `.claude`, `.copilot`, `.vscode`, `docs`, `.github/agents`); those files are no longer checked a second time there, only in LCM_AI. Counts: LCM_Inventory 287 -> 284 source files, LCM_Shared 13 -> 10, LCM_Tools 83 -> 80, root 21 -> 3.
