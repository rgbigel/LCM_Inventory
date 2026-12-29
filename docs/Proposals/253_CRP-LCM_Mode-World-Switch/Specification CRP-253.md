# CRP-253: Sandbox on a Mounted Macrium Image

```yaml
CRP-ID: CRP-253
Title: Sandbox on a Mounted Macrium Image
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: rgbig, Claude (Anthropic)
Date: 2026-12-28 00:00:00
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

Rewritten 2026-12-28 00:00:00 on operator instruction. The earlier design (world switch, `LCM_Mode`, `D:\Git_World`, Windows Sandbox tier, merged CRP-251) is replaced; its text is in LCM_Inventory commit `65db297`. The ledger still carries the old title.

## Executive Summary

Try changes with LCM in a sandbox (a mounted Macrium image, or a saved copy of one) while the live tree on `D:` keeps working, then bring good results back through transfer and pull. Only this Specification needs review.

## Gate 0 Contract

### Target State

- "Sandbox init" turns `<drive>:\Git_Repositories` on another drive than the live one into a working sandbox with its safeguards in place.
- Transfer (run in the sandbox) writes the work to `J:\Git_Repositories`; pull (run in live) applies it under a normal CRP with `bcr` review and `COMPLETE`.

### Invariants

- The live tree is never blocked and can keep working from `D:`.
- Nothing in live ever points into the sandbox; a manual dismount cannot break live.
- Sandbox changes never reach live except through pull.
- The sandbox cannot publish; its AI cannot access the D: drive (hook on the sandbox side only). Its only way out is the folder transfer to `J:\Git_Repositories`.
- Live does not write to `Sandbox_Root`; no exception. This is a convention: the live side has no hook.
- Init and de-init replace text only inside the `Git_Repositories` tree (workspace files included); the rest of the drive is off limits (operator 2026-12-28 00:00:00).
- The synchronized cloud drive (`D:\GDrive`) can be neither read nor written from the sandbox (operator 2026-12-28 00:00:00).
- Pull translates sandbox values back to live values and never brings over the safeguards.

### Exit Criteria

1. In a sandbox, an edit, a review and a commit succeed while live works in parallel.
2. In a sandbox, a push, a publish, a read or write of `D:` and a call to the live daemon are each refused (`D:`: for the sandbox AI).
3. A change made in the sandbox arrives in live as an uncommitted change and keeps a different change made in live meanwhile; a clash stops the pull.
4. No new memory entry reaches live without the operator's confirmation.
5. A second pull from the same sandbox is refused.

### Explicit Non-Goals

- Saving a sandbox automatically, or recovering one after an unplanned reboot.
- Bringing back ledger, logs or other `data/` content.
- Protection against a deliberately hostile program.

## Design

### Sandbox init (run on the sandbox, never on the live system)

Init works on any Macrium image, of any date and backup version. Its code checks on both sides that it is not running against the live system and refuses there.

1. Replace absolute links of older images with plain copies taken from inside the image (not built: such an image is refused).
2. Commit the image's disk state in every repository (the common base).
3. Rename the variable `Git_Root` to `Sandbox_Root` everywhere in the sandbox and set it to the sandbox drive.
4. Switch the DO ports globally (9876 to 8876, 9877 to 8877), give the sandbox daemon its own key file and rebuild the binaries that hold these values.
5. Disable the Git remotes, install the hook that keeps the sandbox AI off `D:`, and write the sandbox marker.
6. Commit these changes as the safeguard commit; they are never exported.
7. Run a sandbox GoodMorning (a modified one where needed): the sandbox takes its memory from the image, never from live.

### New sandbox (one command in live)

`LCM_Inventory/tools/lcm_sandbox.py new` creates a new Macrium increment, mounts it and runs init from the script copy inside the mounted image (operator 2026-12-28 00:00:00). `-getBaseline <date>` takes an existing image of that date or later instead of creating one. `-getBaseline <drive:>` uses the image already mounted on that drive and stops if none is mounted there. An image made before the script existed is initialised by the live script acting on it.

### Saved and restored sandboxes (operator 2026-12-28 00:00:00)

A sandbox need not be a Macrium mount, which does not survive a reboot. Before a planned reboot the operator saves the sandbox drive (`Git_Repositories` with its links, and `Tools`) and restores it as `<drive>:\Git_Repositories` on any drive but `D:` and `C:`. `relocate`, run inside the restored copy, moves every reference and the sandbox memory to the new drive. Init likewise accepts such a location and refuses only the live system and the transfer folder. Init and relocate also move the values of the sandbox's own `tools.db`, which is never transferred.

### State file (operator 2026-12-28 00:00:00)

`sandbox-state.json` in the sandbox root marks a tree as sandbox and holds its origin (image file, backup date), root and drive, earlier drives, the commits and remotes per repository, the state (`active`, `saved`, `transferred`) and the history of actions. `saved` is set by the operator with `lcm_sandbox.py saved` before a reboot; `status` shows the file. De-init removes it and keeps a copy in `LCM_Inventory/data/sandbox_history.json`.

### De-init (a sandbox tree copied to D:)

A copied sandbox tree is recognised by its state file. De-init reverses init (variable name, ports, key path, remotes, `tools.db`, state file) and states which memory the tree now uses; `do.exe` is rebuilt afterwards with `tools/build_do.py`. Not built: other tools refusing to work in such a tree.

### Workspace files

`D:\VSCode-Workspaces\Solution.code-workspace` lies outside `Git_Repositories` and names `D:` and `C:\Temp` folders; opened unchanged in a sandbox it would work on live. Init creates the sandbox variant of each workspace file (operator 2026-12-28 00:00:00), with folders and tool paths on the sandbox drive, and the sandbox is opened only through it. Copies of both workspace files are in the `Git_Repositories` root since 2026-12-28 00:00:00; the originals stay in use, because moving would lose the VS Code state tied to their location. The switch is done with `LCM_AI/tools/lcm_workspace_switch.py` (run 2026-12-28 15:46: 176.4 MB with 21 chat files carried over for Solution). Open: its main documentation in LCM_AI before completion. The workspace file is not transferred back. Workspace settings inside `Git_Repositories` (`.vscode`) are.

### DO daemon

The sandbox runs its own daemon and data service on **8876** and **8877** (live: 9876, 9877), with its own key. Init writes these values into the sandbox files and rebuilds `do.exe`. It is started from the sandbox, not by a logon task (not yet tried).

### Transfer out (in the sandbox)

1. Checkpoint-commit the sandbox repositories.
2. Copy only the folders of `Git_Repositories` to `J:\Git_Repositories`, with a manifest (image, drive, time, repositories), the new memory entries and session notes. The copy never follows a link: not when reading, writing or clearing the target.

### Pull (in live, with the self-contained script; needs only Python and Git)

The copy is de-initialised first (variable name, ports, safeguards), so no sandbox setting reaches live.

- **Merge** (healthy live): three-way per file from the sandbox base, the copy and the live disk, including uncommitted live work. A clash stops and names the files. The result stays uncommitted under the CRP for `bcr` and `COMPLETE`.
- **Replace** (defective live): save the live tree aside, then take the copy's code. Ledger, logs and other `data/` stay live. Review follows once the tools work.

In both modes each memory entry is confirmed by the operator, session notes are merged and never copied over, and only one transfer of a sandbox is ever applied.

### Outside the tree (operator 2026-12-28 00:00:00)

Nothing outside `Git_Repositories` is transferred. `transfer` warns when `SystemConfiguration` changed (the scripts are run on live by the operator); `pull` ends with a reminder to compare `Tools` and `OneDrive\cmd` of the sandbox drive with `D:` in Beyond Compare before dismounting.

### Lifetime

One pull per sandbox; new work starts from a fresh backup. Work not transferred to `J:` before a dismount is lost, unless the drive was saved and restored. A drive holding `Git_Repositories\sandbox-state.json` is no review baseline: `bcr` neither uses nor dismounts it, and the dismount tool refuses it even with `-Force`.

## Verified Findings

- Root resolution differs (read 2026-12-28 00:00:00): `LCM_Context.psm1` takes `LCM_WORKSPACE_ROOT`, then its own location, then the registry; `do.exe` and several tools take `$env:Git_Root` first, which every process inherits as the live root.
- Ports 9876/9877 appear in 50 LCM_Inventory files (same search).
- Workspace links are relative symlinks since 2026-12-14 00:00:00 (RULE-REV-008 (7)), so they should resolve inside an image made after that date; not tested.
- A mounted image accepts file writes and deletes and refused creating links (2026-12-13 00:00:00), so init must not need new links.

## Open Points

1. How Copilot and Antigravity file their memory (operator 2026-12-28: later).
2. `PATH` entries and user-level Git settings that point into `D:`.
3. Whether changes to a mounted image are lost on dismount (assumed); a restored copy does not depend on it.
4. The ledger title of CRP-253 (no title setter found in `ProposalManager.psm1`).
5. junction guard residual gap: whole-tree restore from an old commit still writes through a junction (from BUG-395 open item 1) [source: BUG-395 Specification BUG-395.md]
6. onboarding: lcm_junction_guard.py --apply and --install-hooks for new repositories and fresh clones (from BUG-395 open item 2) [source: BUG-395 Specification BUG-395.md]
7. Root authority for launchers and tools must keep multi-boot and fresh-machine operation working (operator 2026-12-01 00:00:00; from CRP-283, D-45: "Nov-8 conflict C dropped (CRP-283; subject returns with sandboxing CRP-253)").

8. The present `J:\Git_Repositories` is an old copy whose junctions point into the live `D:` tree (read 2026-12-28 00:00:00): operator 2026-12-28: it is not renamed; its content is irrelevant and may be removed. Removal must delete the links as links first, never recurse through them.

## Operator Decisions

- 2026-12-13 00:00:00 (D-48): "Sandbox (CRP-253, Q1 B): links stay and are redirected by the sandbox tool". Overtaken for images with relative links.
- 2026-12-13: "when we chose to have a macrium mount as sandbox, i want to minimize the number of places that require changes to altering junctions and as few textual references."
- 2026-12-28: "sandbox init" makes the safeguards effective in the mounted image; live keeps working; `Sandbox_Root` instead of `Git_Root`; IDE memory covered.
- 2026-12-28: export and import like GoodNight / GoodMorning; the sandbox is always a mounted Macrium image (replaced later the same day: saved copies are allowed); no re-use after import.
- 2026-12-28: sandbox daemon ports in the 8000 range; the operator confirms each memory entry.
- 2026-12-28: init runs on the sandbox, never on live, and checks this on both sides; init renames `Git_Root` to `Sandbox_Root` and switches the DO ports; any image of any date and backup version; a sandbox copied to D: needs a de-init; memory behaviour at GoodMorning on either side must be settled.
- 2026-12-28: the sandbox cannot push or publish or access the D: drive; `Sandbox_Root` is not writable from live; Copilot and Antigravity come later.

## Operator Decisions 2026-12-28 00:00:00, later

- The sandbox takes its memory from the image through a (modified) GoodMorning at the end of init.
- The D: hook is active only for the AI on the sandbox side (no separate Windows account, no live-side hook).

- Transfer: only the folders of `Git_Repositories` to `J:\Git_Repositories`, with merge and replace modes.
- `new` with `-getBaseline <date|drive:>`; the automatic GoodMorning at the end of init stays.
- A sandbox may be saved before a planned reboot and restored elsewhere; a state file records it.
- `SystemConfiguration` is translated like the other repositories and `transfer` warns about its changes; `pull` reminds of the folders outside the tree. Installers in the sandbox are not blocked.

## Memory and GoodMorning

| Where | Session files (`.agents`) | Claude memory |
|---|---|---|
| Live | live files | live key; unaffected until a confirmed import |
| Sandbox | state of the image date | own key for the sandbox path, filled from the image only |
| Copy on D: after de-init | state of the image date | by folder path: over the live tree = live memory (newer than the files); another folder = empty |

Init reports the image and the history before the GoodMorning; a later GoodMorning does not yet.

## Acceptance

Accepted by rgbig on 2026-12-28 14:57:46 ("with these additions, A"), scope: this Specification. Not yet recorded in the ledger (no tool found that writes the acceptance).
