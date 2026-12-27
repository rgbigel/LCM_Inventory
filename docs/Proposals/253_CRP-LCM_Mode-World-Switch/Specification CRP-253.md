# CRP-253: LCM_Mode - World Switch for Governance Off / Resume


```yaml
CRP-ID: CRP-253
Title: Hybrid Git World Mounting and Child Repository Junction Architecture
Scope: LCM_Inventory
Baseline-Version: 10.1.0
Author: rgbig
Date: 2026-10-13 15:55:00
Status: Suggested
Plan-State: suggested
Progress-State: undecided
Priority: 6
App-ID: None
```

| Metadata Field | Value |
|---|---|
| **Proposal ID** | `CRP-253` (registered in proposals.json) |
| **Lifecycle State** | `HELD` (Postponed) |
| **Origin Repository** | `LCM_Inventory` |
| **Date** | 2026-12-01 17:16:35 (Updated from 2026-11-09) |
| **Supersedes** | `CRP-251` (Sandboxed Prototyping Mode - merged into CRP-253) |
| **Related** | `RULE-LCM-020`, `RULE-EFF-008` |

## Problem

- Governance (rules, entry points, commit gate) must be switchable off during
  major method realignment and during prototype runs of an LCM variant, and back
  on afterwards, without harming the physical storage in `LCM_AI`.
- On 2026-10-13 `D:\Git_Repositories\.agents` was renamed to
  `.agents.disabled` outside any tool. Nothing detected it, nothing restored it,
  and it persisted for a week.
- Rules reach agents through several independent channels (verified 2026-10-13):
  - `AGENTS.md` / `GEMINI.md`: physical files in the root and in child repos;
    child copies differ in content.
  - Junctions: root `.agents`, `.copilot`, `.github\agents` to `LCM_AI`;
    child `.agents\rules` to `LCM_AI\.agents\rules`.
  - Inside `LCM_AI\.copilot`, `Rules`, `Atoms` and `Methods` are junctions to
    `LCM_AI` (they stay live regardless of any root switch).
  - `.githooks\pre-commit` (commit gate; `core.hooksPath = .githooks`) is
    physical and independent of `.agents`.
  - `.vscode`, `.mcp.json`, `.venv` are physical and carry no rules.
- A root `.agents` junction alone therefore cannot switch governance off:
  the physical entry points and the commit gate remain active.

## Proposed Architecture ("World Switch") & Analysis Insights

### 1. Empirical Analysis Findings (2026-10-13 Trial)
An exhaustive analysis demonstrated that replacing the entire Git Root (`D:\Git_Repositories`) or all internal folders with junctions to an external world is broken:
- **Root Git Tracking (`typechange`)**: `D:\Git_Repositories` tracks `.github/`, `.githooks/`, `.vscode/`, `docs/`, and `LCM_Tools/` in Git. Converting them to junctions creates permanent `typechange` index conflicts in Git for Windows.
- **Machine Registry `Git_Root` Mismatch**: LCM tools resolve `$gitRoot` via `HKLM:\...\Environment\Git_Root` (`D:\Git_Repositories`). If target paths resolve to `D:\Git_World\...`, path prefix boundary checks (`$path.StartsWith($gitRoot)`) fail across security and search gates.
- **Chained Junction Failures**: Repositories already contain internal junctions (`.agents/rules`, `.agents/rules`, BCR scratchpads). Nesting parent junctions creates reparse-point loops and depth exceptions in recursive tools.
- **IDE File Watchers Disconnect**: Windows `ReadDirectoryChangesW` APIs do not propagate change events across junction boundaries into the open IDE root.

### 2. Refined Hybrid Architecture
To make the World Switch functional without breaking Git or LCM governance:
- **Physical in Git Root**: Root repository files (`.git`, `docs`, `LCM_Tools`, config) and all `LCM_*` infrastructure repositories (`LCM_Inventory`, `LCM_AI`, `LCM_Shared`, `LCM_Supervision`, `LCM_Backup`) MUST remain physical folders in `D:\Git_Repositories`.
- **Offloaded to Git World**: Detached child application and utility repositories (`HaSSD06`, `VolumeInventory`, `BootEntryManager`, etc.) physically reside in `D:\Git_World`.
- **Child Governance Pre-linking**: Each offloaded child repo in `D:\Git_World` is adjusted via `Initialize-GitWorld.ps1`, establishing `.agents/rules` junctions back to the canonical hub in Git Root and configuring Git global `safe.directory`.
- **Linkage Switch**: A future operational switch determines how and when child application repositories in `D:\Git_Repositories` are linked to `D:\Git_World`. Git Root remains untouched until this switch is activated.

### 3. Prototype World (`CRP-Proto-nnn`) - merged design conclusions (2026-10-13)

A prototype is a per-CRP world built by a tool, using branches for content and
junctions for everything the CRP does not touch. It lives outside Git Root and
never replaces the physical Git Root assets (section 2 still holds).

1. **Governed repos only.** The tool operates on an explicit governed-repo list
   and refuses anything else with a message. Non-governed repos are never
   junctioned or copied; if one is needed it is onboarded first.
2. **Clean-tree precondition.** At entry and at every later addition each
   repo must be clean (no tracked changes, no detached HEAD, nothing
   unpushed when a remote exists). Ignored runtime content (logs, `.agents`,
   `.copilot`, `LCM_Inventory\data` state) is not cloned; the tool lists it and
   creates or links it separately. Example: `RollingCalendar` currently has 4
   uncommitted files and must be committed or stashed before joining.
3. **Clones, not worktrees.** Each touched repo is a full local `git clone`
   with its own `.git`, a `crp-nnn` branch and the base commit recorded in the
   prototype manifest. A worktree is rejected because its `.git` file points
   at the authoritative repo, so branch, prune and reset operations in the
   prototype would act on it. Repos without an `origin` use the base folder as
   origin. Shared clones (`--shared`) are rejected (gc of the base can corrupt
   them).
4. **Junction-to-base by default.** Repos the CRP does not touch appear in the
   prototype world as junctions to the single base repo, so the world is
   complete from the start.
5. **Mid-prototype additions** (`Add-PrototypeRepo`): verify clean base, record
   its commit, clone, create `crp-nnn`, swap that one junction for the clone
   in a single guarded step, refuse when any process holds the path open, and
   list dependent repos (for example `LCM_Shared`).
6. **Write enforcement.** A junction is transparent, so a write through it
   lands in the base before anything can intervene. Enforcement is therefore:
   (a) governed tools call the add step before writing in a junctioned repo,
   (b) read-only ACLs on the base repos while a prototype is active as a
   safety net (untested), (c) the commit gate refuses commits in a base repo
   while a prototype is active. Writes made before a swap are detected by
   comparing the base against the recorded commit.
7. **Base changes during a prototype** (`Sync-PrototypeFromBase`): base fixes
   are committed in the base first, then fetched and merged into `crp-nnn`
   (the base is an ordinary remote of each clone). Conflicts stop the tool.
   A drift report (commits behind, overlapping files) is available per repo.
   A hotfix needed in the base immediately is cherry-picked from the prototype
   branch so the next sync merges cleanly.
8. **Registry stays in the base.** `proposals.json`, review receipts and
   `docs\Proposals` are edited only in the base to avoid merge conflicts.
9. **Reconciliation and cleanup** are one operation: merge or PR per repo
   (local merge for repos without a remote), then remove clones, restore
   junctions and return to the norm. A failed cleanup must never leave rule
   links pointing at a deleted prototype; fall back to the production target.
10. **Naming.** `D:\Git_World` is the offloaded non-LCM child store. The
    per-CRP world is named `CRP-Proto-nnn` to avoid confusion.
11. **Where "rules changed away from production" live.** The prototype clone of
    `LCM_AI` holds the prototype rules. The switch point is the child
    `.agents\rules` junction (the 15 in Git_World and those in Git Root),
    repointed to the prototype rules hub and back.

### 4. Alternatives considered

| Alternative | Verdict |
|---|---|
| Root `D:\Git_Repositories` as junction to a world folder | Rejected by the 2026-10-13 trial (section 1). |
| Ghost copy of Git Root acting on Git World | Duplicates registries; data not isolated; superseded by the prototype world. |
| Branch-only (no clone) in the base repo | Shares one working directory; no concurrent prototypes; prototype acts on the authoritative repo. |
| Super-junction `D:\LCM_Active` that all rule links resolve through | Attractive (one switch), but conflicts with requirement 2 (hub physical in `LCM_AI`), the `Git_Root` registry prefix checks and the correction tool's no-reparse-target guard. Not adopted; revisit after the open questions below. |
| `.agents` rename to `.agents.disabled` | The ad hoc method that went unnoticed for a week. Replaced by the tool. |

### 5. Configurable Sandbox Root Authority & Internal Junction Switch (2026-11 Operator Proposal Update)

> [!NOTE]
> **Status: POSTPONED (Not Dead)**. The proposal is actively retained in `HELD` status for future scheduling.

Key architectural enhancements contributed by the operator for the next iteration:
1. **Configurable Sandbox `Git_Root` Variable**:
   - The name of the `Git_Root` variable to point to a sandbox copy should be made available and configurable across workspace tooling.
   - Rather than assuming an immutable machine registry binding (`HKLM:\...\Git_Root`), tooling should support resolving the active workspace root via an explicit sandbox variable (e.g. `Git_Root_Sandbox` or session-scoped environment override).
2. **Internal Junction Switching Scripts**:
   - The operator already maintains scripts that switch internal junctions to point to those in the sandbox copy.
   - When resumed, this proposal will integrate and formalize these existing switching scripts into canonical tooling, ensuring internal reparse points (e.g. `.agents/rules`, subsystem links) cleanly track the sandbox copy during testing and revert predictably upon return.

### 6. Sandboxed Prototyping Mode & Isolation Architecture (Merged from CRP-251)

`CRP-251` (Sandboxed Prototyping Mode) is formally merged into this proposal. The combined architecture unites the world-switching mechanism with sandbox isolation tiers and prototype lifecycle management:

#### 6.1 Two-Tier Sandbox Model
1. **Tier 1: Baseline Prototype (Virtual Sandbox Drive)**:
   - Uses a dedicated sandbox volume/drive (e.g. `F:`) backed by a stable baseline snapshot.
   - Operates without on-demand copying from the live `D:` root.
   - Driven by the exposed/configurable `Git_Root` variable and the operator's internal junction switching routines (`RelocateJunctions.ps1`, `ReplaceByJunction`).
   - Changed repositories utilize full independent clones with dedicated `crp-<id>` branches; unchanged repositories map via junctions to the base.
   - A rule-change map and base-drift report track deltas from the baseline to live production paths.
2. **Tier 2: Disposable Secure Sandbox (Windows Sandbox)**:
   - Reserved for prototypes requiring complete isolation from host credentials, registry, network, or destructive tools.
   - Spawned from an immutable LCM manifest with a read-only input bundle. Network, clipboard, and host-folder mapping are disabled by default.
   - Discarded completely upon session termination; fails closed if virtualization is unavailable.

#### 6.2 Prototype Manifest & Promotion Protocol
- Every prototype operation emits an append-only, versioned manifest recording its identifier, purpose, input hashes, isolation profile, non-production labeling, and entry/exit timestamps.
- **Promotion Contract**: Promotion is strictly intentional. A promoted sandbox artifact transitions into an ordinary formal CRP with standard specification, Gate 2 review, BCR verification, and commit gating. Sandbox changes are never silently pushed or copied into production.

## Interface: `LCM_Mode`

| Parameter | Alias | Meaning |
|---|---|---|
| `-Off` | `-O` | Repoint child repositories to the configured prototype / off world. |
| `-Resume` | `-R` | Repoint child repositories to the production world. |
| `-Status` | `-S` | Report the active world; read-only. |
| `-WhatIf` | | Preview. |

Two exported functions back the script: `Disable-LcmGovernance` and
`Enable-LcmGovernance`. Both are idempotent.

## Requirements

1. Root core repository files and `LCM_*` infrastructure repositories remain physical in Git Root and are never converted to junctions.
2. The canonical rules hub remains physically anchored at `D:\Git_Repositories\LCM_AI\.agents\rules`.
3. Child repositories in `D:\Git_World` must be pre-linked via `Initialize-GitWorld.ps1` before mounting.
4. Git Root remains working as-is until the activation switch is explicitly invoked.
5. Every switch is logged (time, user, from, to).
6. After a switch, the tool reports that open editors and agent sessions must be restarted.

## Settled & Open Questions

- **Settled (Question 7 - Git Junction Behavior)**: Settle as **hybrid only**. Junctioning tracked root folders fails (`typechange`), but junctioning untracked/ignored child repositories is safe because they are covered by `/*/` in `.gitignore`.
- **Open Question 1**: Does VS Code / Copilot load the root `.agents`? Unconfirmed (docs search failed); a marker-rule test in a prototype world would settle it.
- **Open Question 2**: Should the commit gate (`.githooks`) follow the switch (off in world B) or stay on in every world?
- **Open Question 3**: Do `AGENTS.md` / `GEMINI.md` remain full indexes per world, or become tiny pointers? Child copies currently differ.
- **Open Question 4**: Relation to `CRP-251`: LCM_Mode as the switching mechanism that CRP-251 builds its sandbox entry/exit on, or merged into one proposal?
- **Open Question 5**: Scope outside the root (`D:\OneDrive\cmd`, `C:\Temp`, user-level `~\.copilot`): out of scope, or included?
- **Open Question 6**: Promotion path from world B back to A (normal CRP with review?). Proposed: merge or PR per repo, each under the normal review gate.
- **Open Question 7**: Where does the governed-repo list live (`proposals.json`, a new manifest, or the repo inventory)?
- **Open Question 8**: Is "registry edited only in the base" acceptable, given that a CRP cannot then be created inside a prototype?
- **Open Question 9**: Manual sync only, or a session-start warning when drift exists?
- **Open Question 10**: Does the ACL safety net (read-only base repos during a prototype) work with git and the hooks? Needs a scratch trial.
- **Open Question 11**: One active prototype at a time (assumed), or several?
- **Open Question 12**: Title and `details` in proposals.json describe the Git World mounting only; update them if the prototype-world scope is accepted here.
- **Open Question 13** (operator 2026-12-01 17:16:35): Workspace-root authority for launchers and tools. CRP-283 (registry-only CMD launchers, from CRP-250) was dropped; `DoT\*.cmd` stay `%~dp0`-relative. When this CRP resumes, decide how launchers and tools resolve the active root in a sandbox (registry, the configurable variable of section 5.1, or the relative default), keeping multi-boot and fresh-machine operation working.

## Non-Goals

- No bypass of governance inside the live world A.
- No change to the contents of `LCM_AI` rules.
- No switching of `.mcp.json` or `.venv` beyond what a world contains.

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- junction guard residual gap: whole-tree restore from an old commit still writes through a junction (from BUG-395 open item 1) [source: BUG-395 Specification BUG-395.md]
- onboarding: lcm_junction_guard.py --apply and --install-hooks for new repositories and fresh clones (from BUG-395 open item 2) [source: BUG-395 Specification BUG-395.md]

## Operator Remark 2026-12-13 (recorded by Claude during CRP-406 review)

- "crp 371 and preliminary ideas for a sandbox must be considered. when we chose to have a macrium mount as sandbox, i want to minimize the number of places that require changes to altering junctions and as few textual references."
- Findings 2026-12-13: 56 top-level junctions (root 8; `.agents` 23, `.githooks` 23, `.vscode` 6 incl. root), all with absolute `D:\Git_Repositories\LCM_AI\...` targets - NTFS junctions cannot be relative, so on a Macrium mount (e.g. `F:\Git_Repositories`) every one of them still points into the live `D:` tree. Relative directory symbolic links (`mklink /D .vscode LCM_AI\.vscode`) would resolve inside the mount without change (untested on a mounted image; needs the symlink privilege; Git and BC5 FollowSymLinks behaviour to be checked).
- Textual references: `LCM_AI/.vscode/settings.json` holds 5 absolute in-root paths (interpreter `D:\Git_Repositories\.venv\...`, 4 `python.analysis.extraPaths`, one of them to the non-existent `SharedModules`); `tasks.json` is already root-relative (``) but names `LCM_Inventory` 6 times. The `.venv` launchers embed the absolute interpreter path by design (regenerated, not repaired).- Operator decision 2026-12-13 (Q1 B): junctions stay; the sandbox tool redirects every junction when it mounts a Macrium image as sandbox (and back). Text references in `.vscode` were made root-relative under CRP-406 (Q2 A).
- Finding 2026-12-13 (Claude, on operator request "change the junction target to F: so we can get at the truth"; Macrium image `D827E2C81E236BE3-@B_D4P3+4-WDB850-AD-07-07.mrimgx` mounted as `F:`):
  - Every junction in the mounted image keeps its stored absolute target (`fsutil`: `\??\D:\Git_Repositories\LCM_AI\.agents`); reads through it reach the live `D:` tree (`version.json` read via `F:\Git_Repositories\.agents` gave today's `10.8`, the image's own `F:\Git_Repositories\LCM_AI\.agents\version.json` holds `10.8.4` of 2026-11-20). Explorer's "Location" field shows the folder that holds the junction (`F:\Git_Repositories`), not its target.
  - The mount accepts deleting a junction but refuses creating one ("Access is denied"), also elevated through DO; junctions therefore cannot be re-pointed inside a mounted image. The deleted junction returns only by remounting (the `.mrimgx` file stayed unchanged).
  - Consequence for Q1 B: a sandbox on a Macrium mount cannot redirect its junctions in place; options to be designed here: a writable restore/copy instead of a mount, or a mount whose junction paths are replaced on access by the tools (as BCR does with its rules snapshot, RULE-REV-008).

## Delegated To This Item (restored 2026-12-26 15:50:35, from the former workplan decisions; binding until this item is carried out)

- From CRP-283 (operator 2026-12-01, D-45): "Nov-8 conflict C dropped (CRP-283; subject returns with sandboxing CRP-253)".
- Operator 2026-12-13 (D-48): "Sandbox (CRP-253, Q1 B): links stay and are redirected by the sandbox tool; finding: a mounted Macrium image keeps the absolute D: link targets and refuses creating links." Since D-49 (2026-12-14) workspace links are relative symlinks (RULE-REV-008 (7)).
