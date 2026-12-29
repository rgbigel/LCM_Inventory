# CRP-253 Implementation Plan

Status: 2026-12-28 00:00:00, matches `tools/lcm_sandbox.py` as written. The accepted Specification of the same day governs; the earlier world-switch plan is in LCM_Inventory commit `65db297`.

## Built

One live tool, `tools/lcm_sandbox.py` (standard library only), with `tests/test_lcm_sandbox.py` (16 unit tests on temporary trees).

| Command | Where | What |
|---|---|---|
| `new [-getBaseline <date\|drive:>]` | live | new Macrium increment through `Start-MacriumDailyBackup.ps1`, or an existing image; then `init` from the image's copy of the tool |
| `init` | sandbox | common base commit, rewrite of text files and `tools.db`, stubs, AI hook, workspace files, `do.exe` build, safeguard commit, remotes removed, state file, empty memory, GoodMorning |
| `relocate` | restored copy | move every reference and the memory to the new drive |
| `saved`, `status` | sandbox | record and show the state file |
| `transfer` | sandbox | link-safe copy of `Git_Repositories` to `J:\` with manifest; warns about `SystemConfiguration` |
| `pull --mode merge\|replace [--dry-run]` | live | translate back, apply, confirm memory entries, list translated lines, remind of the folders outside the tree |
| `deinit` | copied tree | reverse `init` |

`init` accepts `<drive>:\Git_Repositories` on any drive but the live and system drives, and not the transfer folder. It never rewrites `data/`, `logs/`, `_blobs` or anything outside the tree.

Drives with a sandbox are left alone by `bcr` and the dismount tool (`Test-LcmSandboxDrive` in `modules/LcmMacriumAtoms.psm1`, tests in `tests/LcmSandboxDrive.Tests.ps1`).

## Open

1. Images with absolute links are refused; replacing the links with copies is not built.
2. Live tools do not refuse a copied sandbox tree; only `pull` does.
3. Starting the sandbox DO daemon on 8876 and 8877 is untried.
4. Trampolines, tool catalog, `macro-definitions.md` (RULE-LCM-021), Architecture and Requirements.
5. Registering the CRP at `pull` is manual.

## Not yet tried on a real drive

1. Relative links and `git commit` work inside an image (links seen relative on `F:` 2026-12-28 00:00:00).
2. The image's commit hooks during the first commit: they start Python from live `D:\Tools` before anything is rewritten.
3. `new`, `init`, `relocate` (no end-to-end test), `transfer` to `J:`, `pull`.
4. The `D:` hook with the sandbox IDE.

## Verification

| Exit criterion | Test | State |
|---|---|---|
| 1 parallel work | live test: edit and commit in both at once | open |
| 2 refusals | push, publish, `D:`, live daemon | open |
| 3 merge | unit tests, then live test | unit tests pass |
| 4 memory | unit test, then live pull with one refused entry | unit test passes |
| 5 single pull | unit test | passes |

`go vet` / `go build`, `py_compile` and the PowerShell parser for what the sandbox rewrites are checked on the first real init.
