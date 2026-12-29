# Walkthrough: CRP-371 - References Relative To The Git Root

Module: docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Walkthrough CRP-371.md  
Purpose: Path taken and evidence of CRP-371.  
Path: LCM_Inventory/docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Walkthrough CRP-371.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 18:33:24

## Step 1 (2026-11-20 22:53:58, work order D-44)

- T3 built: `tools/Test-LcmGitRootPaths.py` (root resolved from its own location, scope five LCM repositories plus HaSSD06 / HaSSD06_Inventory, excluded data/, logs/, scratch/, docs/Proposals/; exit 1 on findings, `--warn`, `--list`, `--repo`); 3 s for the whole scope.
- Readiness gate (`Test-RepoReadiness.ps1`, Gate 3) runs it in warning mode until T2 is done.
- Count 2026-11-20: 319 files / 912 lines (HaSSD06 29, HaSSD06_Inventory 19, LCM_AI 81, LCM_Inventory 128, LCM_Shared 20, LCM_Supervision 16, LCM_Tools 26); 2026-11-19 00:00:00 count without the HaSSD06 repositories: 240 files.
- T1 (canonical rule text) moves into the rule change set (work order D-44 step 8: CRP-374, CDR/AR rename, CRP-339), decided by the AI to save a separate rule review cycle; the check works without it.
- Next: T2 repair sweep (D-44 step 4, after the CRP-358 proposals step); then the gate switches from warning to failing.

## Step 2 (2026-12-14 00:00:00, operator: close CRP-371 to a final state)

Start: CRP-398 and BUG-407 committed first (clean tree). Widened check: 348 files / 843 lines below the whole root.

### Decisions and deviations

- Root expression per repository kind (see Specification "Final Scope And Decisions"): `$PSScriptRoot` in the LCM core and HaSSD06 repositories, `$env:Git_Root` in the other repositories (their payloads, e.g. BootEntryManager, TimeStamper, SystemConfiguration, fall back to the repository when installed elsewhere).
- Two converter defects found and corrected during the run: (1) a Markdown backtick directly before the inserted `$(...)` escaped it (one spot, `LCM_CM.psm1`); (2) a bare root followed by a separator became empty text in 48 document lines; documents were reconverted from HEAD where the current text was exactly the first conversion, 6 others fixed by hand.
- Links in rule files: relative links are computed between real locations, so a link from `.agents/rules/` to `.agents/ACTIVE_CONTEXT.md` reads `../ACTIVE_CONTEXT.md` and works in every view of the `.agents` link.
- `Test-ExternalTools.ps1` read `includeFolderMustCover`; the value is now `.` and resolved against the tool's git root (the Pester run showed the check failing after the first conversion).
- A `py_compile` run rewrote the tracked `HaSSD06_Inventory/tools/__pycache__/extract_ha_central_registry.cpython-314.pyc`; restored from HEAD; later syntax checks use `ast.parse`.
- `D:\Git_Repositories.Backup` (Invoke-LcmRepositoryNamingMigrationStaged help) is a folder outside the root and stays.
- Prose "junction" -> "link" (operator, same review): 63 + 2 text/JSON files, 30 PowerShell files, 4 code-block diagram lines by hand; 190 kind-specific lines kept; names, identifiers and data values kept. The `JunctionState` column rename is CRP-408.
- Live test (operator, Gate 2): ShowRules "Edit" of `ElevationPolicy.md` made Notepad++ offer to open 737937 files. The daemon received the correct command (`notepad++ "D:\Git_Repositories\.agents\rules\ElevationPolicy.md"`); first suspected cause (the relative directory symlink `.agents`) was wrong: with the real path Notepad++ reported `"<file>\"` - a folder. Cause: the DO daemon escaped the whole `cmd.exe /c` command as one argument (pre-existing defect) -> BUG-409; the real-path change in `Show-Rules.ps1` was withdrawn.
- Operator review 2026-12-14: the ShowRules governance notice named only a CRP (and RULE-LCM-012); it now reads "a registered item - CRP or BUG (RULE-LCM-001) - and ADMINMODE for the commit (RULE-REV-011)" in all three places.
- The non-LCM repositories are outside the governed completion tool; their changes (this CRP and the BUG-407 `.gitignore` / gate changes) need their own commits.

### Evidence

- `Test-LcmGitRootPaths.py` (whole root, failing mode): `[PASS] absolute git-root paths: 0 file(s), 0 line(s)`.
- Syntax of every changed file: 188 PowerShell (Parser), 18 Python (`ast.parse`), 11 JSON (`ConvertFrom-Json`): 0 failures; Go `go test -run TestElevationDecision` ok, `go vet` clean.
- Version gate (`Assert-LcmPackageVersion`): LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision, LCM_Tools OK.
- `lcm_rule_drift.py`: no drift; `lcm_lifecycle_tables.py --action check`: OK; `lcm_doc_check.py audit`: 0 discrepancies; documentation gate for CRP-371: passed.
- `Test-RepoReadiness.ps1 -MinimalTests` (LCM_Inventory): all gates PASSED (3/4, unit tests skipped by -MinimalTests), gate 3 runs the git-root check in failing mode.
- `Test-LCMRuleHealth.ps1`: all repositories `Link Valid`; `lcm_junction_guard.py --check`: OK; `Test-ExternalTools.ps1`: content folders OK (remaining failure: registered `rg.exe` path missing, unrelated).
- Pester (LCM_Inventory tests): 379 passed, 8 failed - the same 8 pre-existing failures as before this CRP (ControlHubSafety 2, FailureModeAnalysis 2, ShowFailureAnalysis 1, Complete-Review R1, TrampolineBanner 2).

## Change Inventory (git, before the commit)

Source: `git diff --numstat HEAD` and `git status --porcelain` per repository (administrative data and the proposal bundles excluded). Includes the uncommitted BUG-407 leftovers of the non-LCM repositories (`.gitignore`, HaSSD06 gates).

| Repository | Files | + | - | ps1/psm1 | py | md/txt | json | other |
|:---|---:|---:|---:|---:|---:|---:|---:|---:|
| (root) | 5 | 16 | 16 | 1 | 0 | 4 | 0 | 0 |
| AuthorizeMasterUser | 12 | 50 | 50 | 3 | 0 | 8 | 0 | 1 |
| BackgroundModifier | 19 | 41 | 41 | 12 | 0 | 6 | 0 | 1 |
| BGMSAMVInv | 5 | 6 | 6 | 0 | 0 | 4 | 0 | 1 |
| BootEntryManager | 6 | 9 | 9 | 1 | 0 | 4 | 0 | 1 |
| HaSSD06 | 22 | 97 | 78 | 3 | 11 | 7 | 0 | 1 |
| HaSSD06_Inventory | 13 | 61 | 56 | 6 | 1 | 5 | 0 | 1 |
| InstallFonts | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| LCM_AI | 83 | 585 | 584 | 1 | 0 | 76 | 6 | 0 |
| LCM_Inventory | 132 | 677 | 618 | 101 | 6 | 19 | 1 | 5 |
| LCM_Shared | 11 | 24 | 24 | 5 | 0 | 6 | 0 | 0 |
| LCM_Supervision | 9 | 29 | 28 | 3 | 0 | 4 | 1 | 1 |
| LCM_Tools | 21 | 136 | 136 | 15 | 0 | 3 | 0 | 3 |
| MacriumTemplateUpdater | 2 | 2 | 2 | 0 | 0 | 0 | 1 | 1 |
| MSG file conversion | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| NextBootTray | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| OneDriveMaintenance | 10 | 32 | 32 | 0 | 0 | 9 | 0 | 1 |
| OutlookVBAConversion | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| ReEnableRadeonRx580 | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| Rename_ByContent | 1 | 1 | 1 | 0 | 0 | 0 | 0 | 1 |
| RollingCalendar | 2 | 8 | 8 | 0 | 0 | 1 | 0 | 1 |
| SystemConfiguration | 39 | 127 | 127 | 32 | 0 | 6 | 0 | 1 |
| TimeStamper | 5 | 8 | 8 | 3 | 0 | 1 | 0 | 1 |
| VolumeInventory | 8 | 14 | 14 | 2 | 0 | 4 | 1 | 1 |
| **Total** | 410 | 1928 | 1843 | | | | | |

### Repositories outside the LCM core

Documentation impact: none (repositories outside the LCM core: code takes the git root from the machine variable Git_Root instead of a literal path, behaviour unchanged, no documented interface changed; their documents were converted where they named the root).

### How to re-measure

- `python -I LCM_Inventory/tools/Test-LcmGitRootPaths.py --list` (from the git root): 0 findings expected; a mounted baseline or sandbox copy runs the same check against its own root.
- After the commits: `git show --stat <commit_sha>` per repository (ledger `commit_sha`).
