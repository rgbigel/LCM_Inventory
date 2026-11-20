# Walkthrough: CRP-371 - References Relative To The Git Root

Status: In Progress
Date: 2026-11-19 16:56:39

## Step 1 (2026-11-20 22:53:58, work order D-44)

- T3 built: `tools/Test-LcmGitRootPaths.py` (root resolved from its own location, scope five LCM repositories plus HaSSD06 / HaSSD06_Inventory, excluded data/, logs/, scratch/, docs/Proposals/; exit 1 on findings, `--warn`, `--list`, `--repo`); 3 s for the whole scope.
- Readiness gate (`Test-RepoReadiness.ps1`, Gate 3) runs it in warning mode until T2 is done.
- Count 2026-11-20: 319 files / 912 lines (HaSSD06 29, HaSSD06_Inventory 19, LCM_AI 81, LCM_Inventory 128, LCM_Shared 20, LCM_Supervision 16, LCM_Tools 26); 2026-11-19 count without the HaSSD06 repositories: 240 files.
- T1 (canonical rule text) moves into the rule change set (work order D-44 step 8: CRP-374, CDR/AR rename, CRP-339), decided by the AI to save a separate rule review cycle; the check works without it.
- Next: T2 repair sweep (D-44 step 4, after the CRP-358 proposals step); then the gate switches from warning to failing.
