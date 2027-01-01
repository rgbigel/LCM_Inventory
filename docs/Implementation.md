# Implementation Specification: Workspace Inventory & Configuration Management Engine

Module: docs/Implementation.md  
Purpose: Code-level catalog, data schemas, exported functions, tool parameters, and testing traceability for LCM_Inventory.  
Path: LCM_Inventory/docs/Implementation.md  
Authors: Rolf, LCM_AI Engine, Claude  
Version: 11.0.2
Status: Authoritative Implementation  
Date: 2027-01-01 10:17:45  

---

## 1. Directory Structure & File Taxonomy

```
LCM_Inventory/
├── .agents/
│   └── rules/                  # Link to the canonical rule files of LCM_AI (21 files)
├── data/
│   ├── artifacts/              # HTML presentation viewers (untracked)
│   ├── analysis/               # Retained machine-readable LCM analysis evidence
│   │   ├── definitions/        # Approved, operator-editable CON definitions
│   │   └── history/            # Immutable analysis runs
│   ├── inventory.json          # Live multi-repo configuration audit manifest
│   ├── proposals/
│   │   └── proposals.db        # Proposal ledger (SQLite; committed projection proposals.sql)
│   ├── tools/
│   │   └── tools.db            # Tool store: catalog, intents, atoms, standard displays
│   ├── readiness/              # Quality gate test output files
│   ├── reviews/                # Cryptographic review receipts (untracked)
│   └── staging/                # Transient patch and diff staging
├── docs/
│   ├── Architecture.md         # End-user & topology architecture spec
│   ├── Requirements.md         # Normative technical & invariant requirements spec
│   ├── Implementation.md       # Code catalog, schemas & exported cmdlets spec
│   ├── Implementation of Security in LCM.md # Atomic elevation & privilege architecture
│   ├── INVENTORY_DASHBOARD.md  # Live audit markdown dashboard
│   ├── CHANGE_REQUEST_INDEX.md # Historical proposal reference table
│   ├── CM_POLICIES.md          # CM governance policy summary
│   └── Proposals/              # Link or directory for proposal plans
├── logs/
│   └── cm_activity.log         # Append-only multi-repo audit & push log
├── DoT/                        # do.exe (DO gateway and daemon) and generated tool trampolines
├── modules/                    # PowerShell modules (ProposalManager.psm1 and others, sections 2 and 3.6)
├── src/
│   └── do/                     # Go source of do.exe (sections 3.6, 3.7, 3.13)
└── tools/                      # CLI tools, display renderers, data service lcm_data_service.py
```

---

## 2. Core Module Architecture (`ProposalManager.psm1`)

The former `modules/WorkspaceCM.psm1` no longer exists. The proposal ledger is `data/proposals/proposals.db` (SQLite;
committed text projection `proposals.sql`; `docs/DataDesign-Proposals.md`), and [`modules/ProposalManager.psm1`](../modules/ProposalManager.psm1)
exports the proposal cmdlets. The main ones:

| Exported Cmdlet | Purpose & Contract | Key Parameters |
|:---|:---|:---|
| **`Get-ProposalStore`**, **`Set-ProposalStore`**, `Get-ProposalStorePath` | Read and write the ledger document of `proposals.db`. | |
| **`New-LCM_Proposal`** (alias `New-WorkspaceProposal`) | Registers an item at `suggested` with the next id and scaffolds its bundle; a title starting with `BUG:` registers a BUG (DOIT). | `-Title <string>`, `-OriginRepo`, `-Details`, `-Author`, `-Priority <int>` |
| **`Move-LcmProposalLifecycleState`**, `Test-LcmProposalLifecycleTransition`, `Get-LcmProposalLifecycleActions` | Lifecycle transitions of the flat state table (Architecture section 2); `verified` is refused while an open item of the bundle is not passed on (BUG-393). | |
| **`Assert-LcmReadiness`** | Refuses a forward transition of an item that is not ready (BUG-467); called by `Move-LcmProposalLifecycleState` and `Complete-Review.ps1`. | `-Proposal`, `-ToState` |
| **`Start-LcmProposalReinstatement`** | Reinstates a completed or pushed item (`suggested`, or `in_progress` with changes). | |
| **`Register-LcmCrossRepositoryReviewObligation`**, `Complete-LcmCrossRepositoryReviewObligation`, `Get-LcmProposalReviewObligations` | Repositories of an item for completion and push (BUG-351). | |
| **`Set-LcmReviewCohort`**, `Get-LcmReviewCohortResolution`, `Complete-LcmReviewCohortAcceptance` | Review cohorts (`COH-<prime>`). | |
| **`Set-LCM_ProposalPriority`** | Priority 0..10; changes no lifecycle state (BUG-288). | |

The workspace inventory (`data/inventory.json`, `docs/INVENTORY_DASHBOARD.md`) is written by `tools/Invoke-LCM_Audit.ps1`
with `modules/LCM_CM.psm1` (section 3.6).

---

## 3. Tool Scripts Inventory

All tools in `tools/` conform to `RULE-PS-008` (Headers), `RULE-PS-009` (Logging), and `RULE-PS-010` (CLI Help):

| Tool Script | Role & Function | Key Parameters |
|:---|:---|:---|
| **`Invoke-MacriumBcrReview.ps1`** | Visual review gate using the writable Macrium baseline and Beyond Compare 5 `_LCM` profile. | `-CRP <string>`, `-RepositoryName <string>`, `-BaseCommit <string>`, `-NoLaunch` |
| **`Invoke-LCM_Push.ps1`** | PUBLISH: multi-repo lockstep push with Gemini rule export, publish readiness check per repository and the move of fully published items to `pushed` (section 3.6, `LCM_PushEligibility.psm1`). | `-Reason <string>`, `-Repositories <string[]>`, `-SkipGemini`, `-Force`, `-OverwriteRemote`, `-DryRun`, `-Help` |
| **`Invoke-LCM_Audit.ps1`** | Multi-repo audit: writes `data/inventory.json` and `docs/INVENTORY_DASHBOARD.md` (RULE-EFF-003). | `-Help` |
| **`Test-LCMRuleHealth.ps1`** | Validates rule link integrity (`.agents` relative symlink, relative targets resolved; junctions recognised) and rule header parity across all repositories. | `-Fix`, `-Help` |
| **`Show-LcmControl.ps1`** | Canonical CM Control Hub renderer and launcher. The first functional release provides refresh, proposal/document viewing, log viewing, and Macrium BCR review launch. An ordinary launch never creates a background daemon session. | `-ReviewMode`, `-DatesMode`, `-Repo <string>`, `-State <string>`, `-Id <int>`, `-CliMode`, `-NoLaunch`, `-StartDaemon`, `-TimerOn` |
| **`Show-LcmActiveLauncher.ps1`** | LCM Tool Explorer displaying all 192 workspace tools with category filtering and execution routing. | `-Help` |
| **`Show-LCM_Readiness.ps1`** | Readiness rollup of the repositories from their readiness receipts, as console report or HTML display. | `-Repository <string>`, `-Html`, `-RunMissing`, `-NoLaunch`, `-Help` |
| **`Invoke-Level1AnalysisRefinement.ps1`** | Generates the next immutable Level 1 evidence run from an approved `CON-001-L01` definition and retained baseline; an existing run is never overwritten. | `-DefinitionPath <string>`, `-OutputPath <string>`, `-RunId <string>`, `-Help` |
| **`Show-LcmAnalysisViewer.ps1`** | Renders the latest retained CON analysis evidence by default as an interactive, sortable, filterable LCM Analysis Viewer dashboard. | `-ReportPath <string>`, `-OutputPath <string>`, `-NoLaunch`, `-Help` |
| **`Complete-ToolDocumentation.ps1`** | Runs CRP-121’s data-first dependency passes: forward `WIUD` call evidence, then reverse `WUD` caller evidence. | `-Pass1`, `-Pass2`, `-All`, `-VerifyOnly`, `-Help` |
| **`Submit-ReviewResult.ps1`** | Review disposition of one repository: records the receipt in `data/reviews/` and makes the review-acceptance commit (called by `Complete-Review.ps1`). | `-RepositoryPath <string>` (required; root = `root`), `-Result <Completed / CompleteAll / CompleteWithEdits / Rejected / Deferred>`, `-CRP <string>`, `-Notes`, `-MinimalTests`, `-Force`, `-Help` |
| **`Test-ReviewCommitGate.ps1`** | Git pre-commit validator for the current Macrium BCR-approved baseline and staged diff; passes checkpoint commits (`LCM_COMMIT_KIND=checkpoint`, section 3.2). | `-RepositoryPath <string>` |
| **`lcm_data_service.py`** | Resident read-only data service of the live displays on `127.0.0.1:9877`, started by the DO daemon (section 3.13). | `serve [--port 9877] [--daemon-port 9876]`, `views`, `view <name>`, `query <view> [term ...]` |

---

### 3.1 Control Hub Safe-Action Contract

`Show-LcmControl.ps1` renders the Control Hub template `assets/CM_CONTROL_HUB.html` without data; the page loads the
ledger, documents, the activity log and review receipts through the DO daemon (section 3.13). Lifecycle, cohort, FIX,
priority and workspace switch actions are typed requests to Status Control (`controlRequest` in the page; CRP-266,
section "Status Control"): the page reads a preview, then posts `/control/execute`, and Status Control runs
`tools/Invoke-ProposalAction.ps1`; the page never writes `proposals.db` or Git itself. Command strings to `/api/action`
remain for maintenance, the BCR cohort preview, the review temp purge, commit, the legacy bulk delete and defer, and
push, which runs `tools/Invoke-LCM_Push.ps1 -NonInteractive` (BUG-472). The developer template (not rendered by `Show-LcmControl.ps1`) sends nothing. Show CRP opens the bundle
documents.

The inspector also makes missing historical plan or walkthrough paths explicit; it
does not invent cached document content when an old ledger reference no longer exists.

- CRP-450: in the Control Hub (`assets/CM_CONTROL_HUB.html` 10.8.16) a click on a proposal name (work queue, dates
  table) performs "Show CRP" (`showProposalBundle`); the rest of the row selects the ITEM.

### 3.2 Enforced Review Commit Gate

The root workspace and `LCM_Inventory` repositories use repository-local
`.githooks/pre-commit` hooks. A material commit from the command line or VS Code
Source Control is rejected unless `Submit-ReviewResult.ps1` has created a current
review authorization for the same repository, HEAD baseline, and staged diff.

The authorization expires after two hours and is removed immediately after the
commit succeeds. This makes an IDE commit attempt visible as a review-gate
failure instead of silently allowing an unreviewed change. The required sequence
is: launch BCompare, obtain operator acceptance, run
`Submit-ReviewResult.ps1`, then let that command create the commit and receipt.

The commit content is the disk state (CRP-406): `Submit-ReviewResult.ps1` empties the Git index (BUG-470), takes the
commit paths from `Get-LcmCommitPathSet` (`modules/LcmReviewCompletionAtoms.psm1`) - every changed, new and deleted
path on disk minus the BCR exclusion rule (which skips everything under `data/`, `logs/` and `scratch/`) - and stages
them itself. `-StagedOnly` (BUG-399) is retired.

**Checkpoint commits (CRP-406 revision 1, `RULE-REV-001` item 7).** A commit is a checkpoint of the disk state, not a
review statement. `Invoke-LCM_GoodNight.ps1` (step 5 and the final session snapshot) and the pre-push ledger
projection commit of `Invoke-LCM_Push.ps1` set the environment variable `LCM_COMMIT_KIND=checkpoint` for their
`git commit` and no longer use `--no-verify`. `Test-ReviewCommitGate.ps1` returns at once for such a commit: no
review authorization, no version gate (`Assert-LcmPackageVersion`); the other hook checks (Guardrail scan) still run.
A checkpoint commit changes no lifecycle state, review status or version; unverified work stays unverified.
GoodNight checkpoints every Git repository below the git root that has changes (`Git_Repositories` plus every
non-dot folder with `.git`, names with spaces included); before, a hard-coded list of 11 repositories left
`LCM_Supervision`, `General_Tools` and all repositories outside it uncommitted. Tests: `tests/CheckpointCommit.Tests.ps1`.

`Invoke-ProposalAction.ps1 -Preview` is defined for `bcr` only; any other action refuses it before dispatch and
changes nothing (CRP-406 revision 1 item 7).

### 3.3 IDE Canvas Read-Only Work Queue Projection

The project canvas extension at
`.github/extensions/lcm-control-hub/extension.mjs` serves the root-owned live
Control Hub page within the IDE and exposes a CRP-196 work-queue projection.
The projection separates visible lifecycle status from plan and progress state,
includes lifecycle counts, latest state-history evidence, milestone dates, and
repository-matched App catalog context. The `refresh-ledger` and `get-work-queue` canvas actions do not write proposal,
Git, or execution state. `prepare-review-decision` persists only a
non-mutating cohort-and-switches draft; it cannot accept a review, transition
lifecycle state, stage, commit, or publish.

---

### 3.4 BCR Baseline Selection, Records, Pin And Review Safety (CRP-397; before: BUG-348 item 6)

Status (CRP-397, 2026-12-12 00:00:00): the currency decision of BUG-348 item 6 is superseded. Before, `Invoke-MacriumDailyBcrBaseline.ps1`
decided whether a mounted baseline is current with `Test-MountedBaselineCurrency` (`modules/LcmMacriumAtoms.psm1`): the last
`cm_activity.log` entry inside the mounted image was compared with the append-only live log, with a 36 h tolerance, and the
newest-log candidate was chosen; a newer image of the day led to detaching every baseline and remounting. The atom
`Test-MountedBaselineCurrency` stays in the module; no BCR path calls it. The registry values `MRMImagePath` / `MRMdrive`
remain LCM telemetry only.

Now the baseline is chosen as follows (Requirements REQ-WINV-015):

- Images are found on disk: `Get-MacriumBackupStatus` returns the newest `*.mrimgx` in the backup directory that no
  writer holds open (`Test-MacriumImageInUse`); Macrium HTML reports are not read (BUG-402).
- Identity: `Get-LcmBaselineIdentity` = timestamp of the last entry of `LCM_Inventory\logs\cm_activity.log` in a
  workspace (`Get-LcmActivityLogTimes`); `Get-LcmMountedBaselines` reads it live from every candidate drive whose label
  equals `Get-LcmReferenceVolumeLabel` (D:), whoever mounted it.
- Catalog `LCM_Inventory/bcr_baselines.json` (`Read-` / `Save-LcmBaselineCatalog`, atomic write, `Add-LcmBaselineImage`):
  `Pin` (identity, image path), `Mounts` (drive, identity, image file, mounted by LCM / outside LCM, seen at) and
  `Images` (image file -> identity) limited to the baselines mounted now and the pinned one (`Limit-CatalogToCurrent`):
  current situation only, no history. It never decides what is mounted. First run: seeded from the HKLM telemetry
  `MRMdrive` / `MRMImagePath`; the per-boot registry store of the first CRP-397 draft is removed.
- `-UseDrive <X:>` (CRP-461, replaced `-Unpin`) clears the pin and reviews the newest backup file on that drive; an
  older baseline on it is unmounted through DO (`Dismount-MacriumCurrentBaseline.ps1`), the only unmount BCR does.
- `Invoke-MacriumMountWorker.ps1` (elevated atom) never detaches: occupied candidate letters are kept and excluded
  from the result search; Reflect mounts on its first free letter; no free candidate letter = failure naming the
  occupied drives. After a mount the caller reads the new drive's identity and records image -> identity; a second
  drive with the same identity is reported (mounted outside LCM).
- `Invoke-MacriumBcrReview.ps1` passes `-Drive`, `-Image`, `-UseDrive`, `-ListBaselines`; the item is optional, a bare
  number resolves to its `CRP-`/`BUG-nnn` identity; only a `verified` item is moved to `in_review`; the review
  metadata records `BaselineIdentity`.
- `Mount-MacriumLatestBaseline.ps1` without `-ImagePath` (used by `Start-MacriumDailyBackup.ps1 -Mount`) calls the
  workflow without `-NewBaseline`; `-NewBaseline` now only mounts the selected image again, nothing is detached.
- `Invoke-LCM_GoodMorning.ps1` `[BASELINE]` lists the mounted baselines with identity, image file and pin, and reports
  a pinned baseline that is no longer mounted (read-only).
- Caveat: the image file of a baseline mounted outside LCM stays unknown until LCM mounts that image itself; a manual
  mount of the newest image may then be mounted a second time (reported as "also mounted on").

```mermaid
flowchart TD
    A(["Invoke-MacriumBcrReview.ps1<br/>-CRP | -Drive | -Image | -UseDrive | -ListBaselines"]) --> B["Invoke-MacriumDailyBcrBaseline.ps1"]
    B --> L["ExpectedVolumeLabel = Get-LcmReferenceVolumeLabel D<br/>catalog = Read-LcmBaselineCatalog<br/>mounted = Get-LcmMountedBaselines (identity per drive)"]
    L --> SD{"catalog Images empty?"}
    SD -- "yes" --> SD1["seed from HKLM MRMdrive / MRMImagePath"] --> UP
    SD -- "no" --> UP{"-UseDrive X:?"}
    UP -- "yes" --> UP1["catalog.Pin = null; unmount an older baseline on X:;<br/>mount the newest backup file there"] --> LS
    UP -- "no" --> LS{"-ListBaselines?"}
    LS -- "yes" --> LS1["Format-BaselineList; save; return"]
    LS -- "no" --> DR{"-Drive?"}
    DR -- "yes" --> DR1{"mounted drive with identity?"}
    DR1 -- "no" --> X1["throw: list of mounted baselines"]
    DR1 -- "yes" --> DR2["Pin = identity (+ image if known)"] --> TG
    DR -- "no" --> IM{"-Image?"}
    IM -- "yes" --> IM1["Resolve-BaselineImage; target = mounted drive<br/>with the image's known identity; pin after mount"] --> TG
    IM -- "no" --> PV{"Pin set?"}
    PV -- "yes" --> PV1{"identity mounted?"}
    PV1 -- "yes" --> TG
    PV1 -- "no" --> PV2{"pin image known?"}
    PV2 -- "yes" --> PV3["selected = pin image (mount again)"] --> TG
    PV2 -- "no" --> PV4["clear pin, NOTICE"] --> NW
    PV -- "no" --> NW["Get-MacriumBackupStatus -NotBefore MinValue<br/>(-ForceNewBackup / -StartBackupIfMissing)<br/>NOTICE when not from today"]
    NW --> NW1["target = mounted drive with the image's known identity<br/>(unless -NewBaseline)"] --> TG
    TG{"target found?"}
    TG -- "yes" --> WIN
    TG -- "no" --> FR{"free letter in CandidateDrives?"}
    FR -- "no" --> X2["throw: all candidate drives in use + list"]
    FR -- "yes" --> MT["Mount-MacriumLatestBaseline.ps1 -ImagePath<br/>-> DO daemon -> Invoke-MacriumMountWorker.ps1<br/>(no detach; first free letter; receipt)"]
    MT --> MT1["Get-LcmBaselineIdentity of the new drive<br/>Add-LcmBaselineImage; twin drive -> NOTICE"] --> WIN
    WIN["pin after -Image; Mounts = live list; Limit-CatalogToCurrent; Save-LcmBaselineCatalog<br/>push-newer NOTICE; Test-LcmBcrProfile; Open-LcmReviewWindow<br/>HKLM telemetry MRM* (on mount), actM*, ActMTimeStamp = identity"]
```
Review window reuse (BUG-432, `Invoke-MacriumDailyBcrBaseline.ps1` 10.8.17): the record `scratch/BC_Review/review-window.json`
(process id, start time, handle, compared drive) decides; when the recorded window is closed, BCR launches a new window and
adopts no other Beyond Compare window (its baseline is unknown); only without any record is the single `_LCM` window adopted
(windows from before CRP-346). A recorded window that compares another baseline stays open and gets the title marker
`[STALE: compares <drive>, current baseline <drive> - close it]` once the new window is open.

### 3.5 ADMINMODE State (RULE-REV-011)

The authorization model is described in `Architecture.md` section 6; this section is the implementation.

| Component | Path | Role |
|:---|:---|:---|
| `AdminMode.psm1` | `modules/AdminMode.psm1` | `Get-AdminModeActor` (current Windows identity, SID, membership of `S-1-5-32-544`, `whoami /groups` fallback), `Get-AdminModeState`, `Initialize-AdminMode`, `Set-AdminMode`, `Get-RuleChangePaths` (`.agents/rules`, `.copilot/Rules`), `Assert-AdminModeForRuleChange` |
| `Initialize-AdminMode.ps1` | `tools/Initialize-AdminMode.ps1` | Writes the state at workspace open |
| `Make-Admin.ps1` | `tools/Make-Admin.ps1` | `Make-Admin -Mode On\|Off` through `Set-AdminMode`; a non-administrator request leaves the state unchanged |
| VS Code task "Initialize ADMINMODE" | `.vscode/tasks.json` (workspace root; physically `LCM_AI/.vscode/tasks.json` through the root link, BUG-404; relative symlink since BUG-407) | Runs `Initialize-AdminMode.ps1` on `folderOpen`, hidden panel |
| Rule gate | review submission (`Submit-ReviewResult.ps1`) | Calls `Assert-AdminModeForRuleChange` for staged rule paths |

State file `data/adminmode.json` (local state, git-ignored since 2026-12-01 00:00:00; recreated at every workspace open):

| Column | Type | Meaning |
|:---|:---|:---|
| `schema_version` | text | `1.0` |
| `enabled` | bool | ADMINMODE on; initialized to the administrator membership, changed by `Make-Admin` |
| `actor_user` | text | Windows account (`MACHINE\user`) that wrote the state |
| `actor_sid` | text | SID of that account; a rule change is authorized only for the same SID |
| `initialized_at` | text | ISO 8601 time of the last write |
| `authorization_source` | text | `Windows local Administrators SID S-1-5-32-544` |
| `elevated_process_required` | bool | always `false` (ADMINMODE is not an elevation signal) |

- Fail closed: a missing state file means no rule change is authorized (`RULE_CHANGE_DENIED`).
- Audit: every write and every rule-change decision appends one line to `logs/cm_activity.log`:
  `[<time>] [ADMINMODE] [Action: ADMINMODE_INITIALIZED|ADMINMODE_SET|ADMINMODE_DENIED|RULE_CHANGE_AUTHORIZED|RULE_CHANGE_DENIED] [User: ...] [SID: ...] [CRP: ...] <details>`.
- Rationale (operator 2026-12-01 00:00:00, CRP-358): the file holds machine-local identity data (account, SID) and changes at
  every workspace open; it is local state, not a versioned artifact, and is therefore not committed or pushed.

### 3.6 Module, Asset And DO Daemon Inventory (BUG-403, 2026-12-12 00:00:00)

Functional code that no main document described before BUG-403 (found by `tools/lcm_doc_check.py audit`). One line per
component, at section level; details stay in each file's header.

| Component | What it does |
|:---|:---|
| `modules/AnalysisGovernance.psm1` | Read-only analysis gating (`ANALYZE`), runtime state tracking and circuit breaker (RULE-ANA-001..006). |
| `modules/BCompareWindowTools.psm1` | Selects and closes stale repository-specific Beyond Compare windows (never operator windows, RULE-REV-012). |
| `modules/FailureAnalysisHtml.psm1` | Builds the daemon-served failure-analysis snapshot page (`AnalyzeFailures` / `ShowFailureAnalysis`). |
| `modules/LCM_CM.psm1` | Multi-repository state audit: classification, Git inspection, inventory data for `Invoke-LCM_Audit.ps1`. |
| `modules/LCM_Context.psm1` | Resolves the authoritative LCM workspace context (workspace root, governed repositories). |
| `modules/LCM_PushEligibility.psm1` | Resolves and validates the completed-proposal push cohort used by `Invoke-LCM_Push.ps1`. `Resolve-LCM_PushPlan -ReviewObligations` gives each completed proposal its `Repositories` (origin plus completed `review_obligations.repository`), widens a narrower `-Repositories` list to those still ahead (`WidenedRepositories`) and exposes `AheadRepositories`; `Invoke-LCM_Push.ps1` moves a proposal to `pushed` only when none of its repositories is still ahead (CRP-406 revision 2) and none holds commits on no remote (a held repository, or one without a remote; BUG-438); a held repository without a remote is reported with its local commit count. CRP-439 (operator 2026-12-22: no held repositories): readiness alone decides for a governed repository (core or classified governed); step 4a repairs a failing CDR (`Repair-LCMRules.ps1`) or AR (UTF-8 BOM, `Repair-LcmLineEndings.py --apply --strip-bom` 10.8.7) of a repository without other pending changes, re-checks it and commits the repair as a checkpoint (`LCM_COMMIT_KIND=checkpoint`, `[PUBLISH REPAIR]`, `PUBLISH_REPAIR` in `cm_activity.log`); other failures skip it with the proposed step. A repository that is not governed is not pushed (`Get-LCM_UngovernedPushRepositories`, `-ExcludedRepositories`) and is listed with its onboarding steps (`LCM_PushEligibility.psm1` 10.8.6, `Invoke-LCM_Push.ps1` 10.8.16). `Complete-Review.ps1` records every repository committed with an item as a completed obligation. A repository without a remote but with commits is a push target (`NeedsRemote`); the lockstep preflight (`Test-LCM_PushCohort`) accepts such a core repository (BUG-437, `LCM_PushEligibility.psm1` 10.8.5); step 4b runs `gh repo create <owner>/<name> --private --source <path> --remote origin` (or links an existing GitHub repository) and the first push uses `push -u` (CRP-406 revision 3). A remote without upstream is a push target with `push -u`; `-OverwriteRemote` (only with `-Repositories`, never the LCM core) fetches and pushes `--force-with-lease -u`; the remote step reports "linked" for an existing GitHub repository (CRP-406 revision 4). Step 4a runs `Test-GeneralReadiness.ps1` for every repository to be published (`[PUBLISH CHECK]` lines; failing = `SkipPush`, LCM core into the failed list, no bypass, RULE-LCM-013 item 4); `Test-GeneralReadiness.ps1` (10.8.5) excludes nested repositories (subfolders with their own `.git`) from its file gates. BUG-447 (10.8.6): one listing serves gates 2, 3 and 4; excluded folders (`.git`, `.venv`, `scratch`, `node_modules`, `logs`, `data`), links, hidden items and nested repositories are never entered, so files reached through a link are checked in the repository that owns them and the duration does not grow with `scratch`, `data` or `logs`. |
| `modules/LcmAhkAtoms.psm1` | AutoHotkey v2 atoms: discovery and execution of registered AHK intents (e.g. the Macrium browse dialog). |
| `modules/LcmDependencyIndex.psm1` | Extracts static dependency evidence between LCM tools and builds reverse caller indexes. |
| `modules/LcmDisplayCoordinator.psm1` | Coordinates non-blocking Standard Display generation and verified publication. |
| `modules/LcmDisplayDependencies.psm1` | Declares and fingerprints the inputs of each Standard Display (freshness decisions). |
| `modules/LcmDisplayHttp.psm1` | Serves allowlisted Standard Displays through the port 9876 listener. |
| `modules/LcmDisplayVersion.psm1` | Reads constructing-script and template versions for display provenance (RULE-DSP-016). |
| `modules/LcmDoClient.psm1` | Client atoms for PowerShell tools calling the DO daemon directly (daemon key, `Invoke-LcmDaemonCommand`). |
| `tools/Set-GitRoot.ps1` 10.8.2 | Admin tool (through DO): sets the Machine variable `Git_Root`, puts `LCM_Inventory\DoT` on the Machine PATH ahead of `D:\OneDrive\cmd`, adds the `addToPath` folders of `LCM_AI/docs/Requisites/external-tools.json` and removes a dead Machine PATH entry that is a version sibling of a declared folder (same parent, same name up to the first digit; CRP-434); other dead entries stay. |
| `modules/LcmPackageVersion.psm1` | LCM method version gate (CRP-405): `Assert-LcmPackageVersion` blocks the commit of an LCM core repository while a component declares another major.minor than `.agents/version.json`; `Get-LcmComponentVersion`, `Get-LcmMethodVersion`, `Test-LcmCoreRepository`. Exempt: data, scratch, logs, templates incl. the document templates `docs/DataDesign-Proposals/blobs/templates` (placeholder `{{LcmVersion}}`), proposal bundles, historical snapshots. |
| `modules/LcmProgressAtom.psm1` | Multi-channel progress tracking and telemetry broadcasting (RULE-DSP-012). |
| `modules/LcmReviewCompletionAtoms.psm1` | Shared review-completion atoms (changed governed repositories - changes inside a submodule do not count, the parent cannot commit them -, completion bookkeeping, disk-state commit path set `Get-LcmCommitPathSet`, CRP-406). |
| `modules/LcmSessionStateAtoms.psm1` | Reads and writes `.agents/ACTIVE_SESSION.md` per the RULE-LCM-030 (5) session schema. |
| `modules/LcmStandardDisplay.psm1` | Opens Standard Displays only through the local HTTP daemon. |
| `modules/LcmToolScanLocations.psm1` | Shared catalog discovery locations for catalog generation and display invalidation. |
| `modules/ToolValidation.psm1` | Reusable validation for temporary PowerShell tools. |
| `tools/QualityGates/LCM_QualityGates.psm1` | Readiness and stabilization quality gates (tier order per RULE-EFF-005, Pester v5 syntax check). |
| `tools/QualityGates/RepoQualityGates.psm1`, `WorkspaceQualityGates.psm1` | Compatibility shims forwarding to `LCM_QualityGates.psm1`. |
| `assets/lcm-table-engine.js` | Universal table and theme engine of the HTML displays (column search, negation, Light Mode). |
| `assets/lcm-table-print-atom.js` | Table print and PDF export atom of the displays. |
| `assets/lcm-display-freshness.js` | Standard Display revision delivery over port 9876 and IDE webview hosting. |
| `assets/lcm-tool-explorer.js` | Client application of the Tool Explorer (`ToolExplorer`). |
| `assets/LCMToolCatalog.css` | Styles of the tool catalog display (summary cards as filters); color tokens `--te-*` (dark in `:root`, light in `body.light-theme` on the RULE-DSP-001 palette) and the ANSI classes `.ansi-*` of Execution Output. |
| `assets/LCM_INVENTORY_VIEWER.html` | Template of the Workspace Inventory Explorer display. |
| `assets/CM_CRP_DATES_READONLY.html` | Template of the read-only CRP dates display. |
| `src/do/auth.go` | DO daemon caller authentication: per-boot key file, key check on state-changing routes (CRP-343). |
| `src/do/callerid.go` | Slow-path caller identification for the elevation check: loopback connection -> PID -> command line -> parents. |
| `src/do/guard.go` | Request guard of state-changing routes: refuses foreign browser origins and non-JSON bodies (BUG-347). |
| `src/do/page_routes.go` | Routes still called by pages of the former PowerShell daemon (`/set_priority`, `/print`, `/abort`, ...); Tool Explorer writes `/sync_json` and the 501 answers of the routes not implemented (BUG-429, section 3.19). |
| `src/do/serverid.go` | Client-side identity check: the key is sent only to the same `do.exe` binary listening on the port. |
| `src/do/winutil.go` | Windows utilities: process attributes and Win32 interop; brings windows to the foreground (CRP-354, BUG-421). |
| `src/do/dataservice.go` | Starts, checks and stops the data service `lcm_data_service.py` and forwards `GET /data/<view>` to it (CRP-382, section 3.13). |
| `src/do/registry.go` | Standard display registry (export of `tools.db` table `standard_displays`): routes, `/displays/<kind>/<id>`, artifacts, render list, live views (CRP-410, CRP-382). |
| `tools/Export-LCMRules.ps1`, `tools/Update-Gemini.ps1` | Rule export for Gemini: every `*.md` of `LCM_AI/.agents/rules` in tier sections, unlisted files appended with a warning, header with the LCM baseline from `version.json`; written to `LCM_AI/docs` and `D:\GDrive\LCM`. `Update-Gemini.ps1` runs the export, the Drive mirror (`General_Tools`, App 1), the inbox sync and the `.gemini` baseline hashes (BUG-401). |
| `modules/LcmLifecycleData.psm1` | Lifecycle vocabulary accessor (CRP-398 T1): `Get-LcmLifecycleVocabulary` (cached export of the lifecycle tables), `Get-LcmLifecycleStates [-From] [-Through]` (lifecycle order), `Test-` / `Assert-LcmLifecycleState`, `Get-LcmLifecycleActions` (rule actions plus model actions), `Resolve-LcmLifecycleAction` (action aliases such as reopen / resume -> continue), `Test-LcmLifecycleTransition`, `Get-LcmLifecycleAliasValues`, `Resolve-LcmLifecycleAlias` (legacy state / progress values), `Get-LcmLifecycleLegacyValues` (derived progress_state / disposition), `Register-LcmLifecycleArgumentCompleter`. |
| `modules/ProposalCatalogData.psm1` | Governance catalog accessor (CRP-398 T2 / T3): `Get-LcmItemKind` (item_kinds), `Get-LcmDocumentTemplate`, `Expand-LcmDocumentTemplate -TemplateId -Values` (one-pass `{{Name}}` fill; a placeholder without a value throws). |
| `modules/LcmAppCatalog.psm1` | App catalog (CRP-398 T4, moved out of `ProposalManager.psm1`): `Get-LcmApps` (scan of the tripartite docs and DOX headers), `Sync-LcmAppCatalog` (writes the catalog tables of the workspace's `proposals.db`), `Get-LcmAppCatalog`, `New-LcmApp`, `Split-LcmAppDocs`, `Set-ActiveAppContext`, `Format-LcmAppsTable`; aliases `Workon`, `Apps`, `App`, `SplitDocs`. Depends on `ProposalManager.psm1` in one direction (`Get-ActiveAppContext` stays there). |
| `tools/lcm_lifecycle_tables.py` | Lifecycle tables (CRP-398 T1): parses the lifecycle table of `LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md` and rebuilds `lifecycle_states` / `lifecycle_actions` / `lifecycle_transitions` when the rule file hash differs (`ensure`, also inside `export`); `import-own-data` (aliases, legacy columns); `check` = rule table = other rules in place = tables = code (exit 1 on a mismatch; `--report` read-only, used by `Invoke-LCM_Maintenance.ps1`). |
| `tools/lcm_catalog_tables.py` | Governance catalog tables (CRP-398 T2-T4): `export` (item kinds, template rows), `export-apps` / `import-apps` (App catalog; a scan replaces the scanned repositories only), `import-kinds`, `sync-templates` (rows follow the template files), `check` (two-way template links, item kinds present). `--db-path` selects a sandbox database. |
| `tools/lcm_doc_check.py` | Documentation check (BUG-403): `audit` lists UNDOCUMENTED / STALE functional code per repository; `gate` (called by `Complete-Review.ps1` before any commit) refuses functional code changes without a main-document change beyond header stamps, unless a bundle states `Documentation impact: none (<reason>)` (RULE-DOC-011 (5)). Not documentation subjects: runtime (`DoT/`), administration data, tests, bundles. |
**DO version and build (CRP-430).** `src/do/version.go` holds the one version constant (`Version`, `ProductName`);
GET `/status`, `do -v` and the PE version resource of `DoT/do.exe` take it from there. `tools/build_do.py` builds
the binary: go-winres `simply` (manifest none) writes `src/do/rsrc_windows_amd64.syso` with FileVersion and
ProductVersion = `Version`, then `go vet`, `go test`, `go build` into `scratch/do-build/`, and checks the resource;
`--deploy` renames the running `DoT/do.exe` to `do.exe.old`, copies the new binary, stops the daemon (POST `/stop`),
starts it through the logon task `LCM_DesktopDaemon_<user>` and checks that `/status` reports `Version`. `go` and
`go-winres` are requisite entries of the tools.db table `runtimes`. `Show-LcmDaemon.ps1` (ShowDaemon) shows the
`/status` version and the binary's FileVersion side by side.

**Temporary item cleanup (CRP-448).** `tools/lcm_scratch_cleanup.py [--apply] [--days 7]` (GoodNight step 3b with
`--apply`; without it only the plan is printed). Unit: a direct child of `scratch`, one folder of `BC_Review`, one
session folder or loose file of `claude`; age = newest file time inside (folder modification times are not used).
Never removed: what an unfinished proposal refers to (ledger row, bundle documents in any repository, item texts:
path below `scratch`, file name of a loose file) or what is named after it; unfinished = every state except pushed,
rejected, withdrawn, superseded. Temporary copies do not wait for the age limit: `db-backups` / `db-dumps` entries go once a push happened after them
(`PUSH_EXECUTED` in `cm_activity.log`), a unit named after a pushed proposal at once. Also kept: `claude/bundled-skills`, `BC_Review/review-window.json`, cohort review folders while any cohort is open, units named by a scheduled task or
targeted by a link that stays. A unit that only removed units link to is removed with them; links are removed, never
followed; nothing outside `scratch` is removed; a git worktree entry is dropped only when its folder lay inside a removed item
(no general prune). Administration data (ledger, tool catalog, inventory, review receipts, logs, SQL projections) is
never deleted or changed: the databases are read-only, the only write is the own log. Log in
`data/logs/lcm/`. Tests: `tests/test_lcm_scratch_cleanup.py`.

### 3.7 DO Route Decision (CRP-361, `src/do/route.go`, `src/do/client.go`)

Moved to [App 2, DO Gateway](App%232-DOGateway/Implementation.md) (CRP-506).

### 3.8 Completion Gates (`tools/Complete-Review.ps1`)

Order before any commit (Requirements REQ-WINV-017); each gate refuses with "Not ready for completion (no change
made)". Before the gates below, the bundle documents must be written (CRP-454) and every member must pass the readiness
check of forward transitions (BUG-467). Only an incomplete live review continues under `-Force` with a warning; every
other gate also applies to IMMEDIATELY:

0. Closing section (BUG-513): `tools/lcm_closing.py check --items <IDs>` refuses a member whose Walkthrough lacks `## Closing`
   with a non-empty `### Result`; after the commits `lcm_closing.py write` adds `### Completion record` (time, acceptor,
   commits) and sets the Specification status to Completed. The documents of an item are in one folder, the one the ledger records (for another repository: in that repository); two folders of one number are refused (BUG-519). Test: `tests/test_lcm_closing.py`.
1. Live review (CRP-386): `tools/lcm_live_review.py check <ID>` for every open member.
2. Open items passed on (BUG-393): `tools/lcm_open_items.py check <ID>`; `Move-LcmProposalLifecycleState`
   (`modules/ProposalManager.psm1`) also refuses `verified` while the item's bundle names an open item that is not
   passed on (exit 2 = item not in the live ledger, e.g. a test store).
3. Main documentation (BUG-403): `tools/lcm_doc_check.py gate --items <IDs> --repo <each repository>`.
4. Lifecycle consistency (CRP-398): `tools/lcm_lifecycle_tables.py --action check` (rule table = other rules in place =
   lifecycle tables = code); the tables follow the rule file on disk, so the item that changes the rule is never blocked
   by its own transition window.

CRP-522: after the closing record, `Complete-Review.ps1` commits the bundle of an item in another repository
(`Get-LcmForeignBundlePaths`, `Invoke-LcmBookkeepingCommit`); `New-LCM_Proposal` refuses an AI-authored item without
`-NewItemReason`. Test: `tests/NewItemAndForeignBundle.Tests.ps1`. The closing record of items and of a cohort lists repository and commit (`Format-LcmCommitList`, CRP-517).

The three gate tools find the bundle of an item in `LCM_Inventory/docs/Proposals` first, then in the proposal store of any repository below the git root (`<repository>/docs/Proposals`, e.g. SystemConfiguration, RULE-SUB-008; CRP-434): `lcm_live_review.py` 10.8.7, `lcm_open_items.py` 10.8.5 (before, an item with a subsystem bundle was skipped silently), `lcm_doc_check.py` 10.8.7.

Repositories committed: the changed governed repositories, the unresolved review obligations and, since CRP-434 (`Complete-Review.ps1` 10.8.17), the origin repository of an item outside the governed list (a subsystem such as SystemConfiguration) when it has changes on disk.

Remaining repositories of an item already `completed` (CRP-346 R1): each repository is registered as a review obligation of the first member, committed without a lifecycle change, and its obligation is resolved right after its commit (CRP-371 completion; before, only open items resolved their obligations, after the loop, and the next repository's step refused while the others were open); the origin repository has no obligation (BUG-399). A repository whose folder name contains spaces cannot be an obligation (repository name pattern).

### 3.9 Workspace Links And BUG Reclassification (BUG-407)

Every link of the workspace is a directory symbolic link whose target is relative to the folder of the link (RULE-REV-008 item 7): child `.agents -> ..\LCM_AI\.agents`, `.githooks -> ..\LCM_AI\.githooks`, `.vscode -> ..\LCM_AI\.vscode`; root `.agents`, `.claude`, `.copilot`, `.githooks`, `.vscode`, `.venv`, `docs`, `.github\agents` into `LCM_AI`; `LCM_AI\.copilot\Rules -> ..\.agents\rules`. A mounted Macrium baseline resolves these links inside the image (absolute junction targets resolved to the live workspace, so BCR compared live with live on every linked path). Creating a symlink needs Windows Developer Mode or the SeCreateSymbolicLinkPrivilege; junctions cannot be created on a mounted image, symlinks can.

| Component | Behaviour |
|:---|:---|
| `tools/lcm_junction_guard.py` | A link is a junction or a symlink (`is_link`); `--install-hooks` creates `.githooks` as relative symlink; exclude entry `/.githooks` without trailing slash. |
| `tools/Repair-LCMRules.ps1` | Makes `<repo>\.agents` the relative symlink `..\LCM_AI\.agents` (replaces junctions and wrong targets, refuses a physical `.agents` folder, never deletes `.agents\rules`); `.gitignore` entry `.agents` without trailing slash. |
| `tools/Initialize-GitWorld.ps1` | Creates the Git World rules link as relative symlink (absolute across drives); resolves relative targets before comparing. |
| `modules/ChangeRequestManager.psm1` (`Update-CRJunctions`) | Mirrors proposal folders as relative symlinks; replaces junctions. |
| `tools/Test-LCMRuleHealth.ps1` | Resolves relative link targets; states `Link Valid`, `Link Invalid Target`, `Missing Link`. |
| `tools/Test-LcmDeterministicGate.ps1` | Checks `<repo>\.agents` as link to `LCM_AI\.agents` (link: warning). |
| `tools/Test-Guardrail.ps1` (`-Scan`) | An ignored path that is itself a link counts as reached through a link (git lists a symlink as one ignored file). |
| `tools/Clear-BCReviewTemp.ps1` | Treats symlinks like junctions (never review folders, unlinked before a tree is deleted). Removes folders also while Beyond Compare runs; cohort folders stay while a cohort is open. The push runs it with `-All` and writes `HKLM\SOFTWARE\LCM\MRPushTimeStamp` through DO with `Set-LcmMachineRegistry.ps1` (BUG-456). |
| General_Tools link utilities (`ReplaceByJunction.ps1`, `RelocateJunctions.ps1`, `Copy-JunctionsOnly.psm1`, `LcmJunctionFixer.ps1`, migration scripts) | Create symlinks (`ConvertTo-LcmLinkTarget`: relative on the same drive, absolute across drives); `Resolve-LcmLinkTarget` resolves relative targets; checks accept both kinds. |

Git sees a symlink as a file: ignore entries for links carry no trailing slash (`.agents`, `.copilot/Rules`, `.venv`); `.githooks` stays in the local `.git/info/exclude` (BUG-395).

BUG reclassification (`Set-LcmProposalBugIdentity`): `identity_history` is one event object (the ledger column kind); an existing bundle `<nnn>_CRP-<Slug>` becomes `<nnn>_BUG-<Slug>` with its documents `<Prefix> BUG-<nnn>.md` (`Rename-LcmProposalBundleToBug`; identity and folder replaced inside, `bundle_dir`, `docs`, `plan_path`, `walkthrough_path` updated). `New-LCM_Proposal` registers a title starting with `BUG:` (intake syntax, RULE-LCM-015) as BUG; the intake prefix does not enter the bundle slug.
### 3.10 Git-Root-Relative References (CRP-371, RULE-ENV-003)

No file below the git root names the root by its absolute path (drive and root folder); paths outside the root (machine tools, `D:\Tools\...`) stay absolute.

| Kind | Form |
|:---|:---|
| PowerShell in the LCM core and HaSSD06 / HaSSD06_Inventory | `[System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..\..'))` (one `..` per folder level below the root); in double-quoted strings `$(...)` |
| PowerShell in the other repositories (payloads may run installed outside the tree) | `$env:Git_Root` (machine variable, set by `Set-GitRoot`; a sandbox overrides it per process) |
| Python | `_GIT_ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', ...))`, paths via `os.path.join(_GIT_ROOT, ...)` |
| CMD | `%~dp0..\..` |
| Commands through the DO daemon (`assets/lcm-tool-explorer.js`) | root-relative; the daemon runs every command with the root as working folder |
| Claude Code `.mcp.json` | `${Git_Root}/...` (variable expansion of Claude Code) |
| Markdown / text | root-relative paths (`LCM_Inventory/tools/<Tool>.ps1`); links relative to the document, computed between the real (link-resolved) locations, so links inside a linked tree (`.agents`, `.claude`) work in every view |
| JSON data and configuration | root-relative values; `Test-ExternalTools.ps1` resolves `includeFolderMustCover` (`.` = the root) against its git root |

`tools/Test-LcmGitRootPaths.py` scans every repository below the root and the files of the root container (excluded: `data/`, `logs/`, `scratch/`, `out/`, `docs/Proposals/`, `.copilot/History/`, `testResults.xml`, binaries) and fails on a finding; `Test-RepoReadiness.ps1` gate 3 runs it. Documented exceptions (`EXCEPTIONS` in the check): `LCM_AI/.claude/settings.json` (Claude Code hook commands; the project folder is not always the git root) and `LCM_AI/.agents/mcp_config.json` (Antigravity; no documented variable expansion).
### 3.11 Atoms, Call Scan, ShowAtoms And Table Scrolling (CRP-363)

- `tools/lcm_atom_calls.py`: call scan of the tool store. `refresh_atom_calls(conn, git_root)` replaces `atom_calls` with every
  scanned call: a source line of a catalog tool with a call marker (`&`, `-File`, `do` / `do.exe` / `do.cmd`,
  `Start-Process`, `Join-Path`; the CRP-343 detection rules of `Export-LcmElevationPolicy.py`), the called atom found by
  file name (atom script or the trampoline of one of its intents; several candidates: the caller's repository first, else
  all); comment lines, string-literal assignments and HTML markup are mentions; a tool's own atom is not its call.
- `tools/sync_tool_catalog_db.py`: `rebuild_atoms` runs the scan on every store write (import, sync); `v_atoms` gains
  `callers`; `export_intents` adds per intent `atom_id`, `atom_elevated` (`atoms.elevated`), `tool_level` and
  `tool_level_text` of the owning tool.
- `tools/Show-Atoms.py` (`ShowAtoms`, display id `atoms`, `data/artifacts/SHOW_ATOMS.html`): one row per active atom
  (script, owning tool, admin yes / no, elevated, required switch, intent keys, permitted callers, scanned callers with
  admin and line, conflicts); filters: search with `!` negation, repository, admin, elevated / conflicts / called only;
  `/atoms?atom=<id>` preselects one atom. Conflicts apply the CRP-427 rules to the stored data (elevated atom no
  eligible tool lists; scanned call of an elevated atom by a tool that is not eligible or does not list it).
  `--no-launch` writes the file only; otherwise `Open-LcmStandardDisplay -DisplayId atoms`.
- `tools/Show-ToolIntents.ps1`: column Admin (yes / no) replaces Privilege (ADMIN / USER); column
  Elevated from the atom with a link `atom <id>` to ShowAtoms; filters by admin and elevation; CLI columns Level,
  Elevated, Atom.
- Display registration `atoms`: `modules/LcmDisplayDependencies.psm1` (renderer `Show-Atoms.py`, input `tools.db`),
  `tools/Invoke-LcmDisplayRender.ps1` (a `.py` renderer runs with `Get-LcmRuntimePath python -I ... --no-launch`),
  `modules/LcmDisplayHttp.psm1`, `modules/LcmStandardDisplay.psm1`; DO daemon 10.2.13 (`src/do/daemon.go`): routes
  `/atoms`, `/show_atoms`, `/show_atoms.html`, `/displays/<kind>/atoms`; `atoms`, `tool_intents` and `intents`
  are renderable, so a refresh re-renders them.
- Table scrolling (T5): the table area of a display is bounded to the window height and scrolls in both directions, so
  its horizontal scroll bar is in view whenever the columns do not fit: `assets/StandardTableDisplay.css`
  (`.table-container`, unchanged), `assets/LCM_INVENTORY_VIEWER.html` (`overflow: auto`, `max-height: calc(100vh - 48px)`,
  sticky header; before `overflow: hidden` clipped columns), `tools/Show-LCM_Readiness.ps1` (same, `100vh - 40px`),
  `assets/CM_CRP_DATES_READONLY.html` (`body { min-width: 1180px }` removed; the window clipped the page, the table
  area scrolls itself).
### 3.12 Display Registry, Home Page And Back Navigation (CRP-410)

- `tools/lcm_display_registry.py`: table `standard_displays` (schema, seed, `load` with subsystem and Back URL,
  `check`, `export`); `python lcm_display_registry.py [list]` prints rows and findings (exit 1 on findings).
  `sync_tool_catalog_db.py` creates the table in its schema setup and calls `refresh` on every store write.
- `tools/Show-Home.py` (`ShowHome`, display id `home`, `data/artifacts/SHOW_HOME.html`): groups by subsystem
  (anchor = subsystem), rows by home number (`<group>-<position>`) with title, technical name, App (`app_constituents` of `proposals.db`),
  predecessor and call-up; a display with a caller opens the caller section (retained failure-analysis reports, read
  from `data/artifacts/failure-analysis/<id>/`); hierarchy tree.
- `assets/lcm-display-nav.js` (common layer of every display page, operator live test 2026-12-18 00:00:00):
  - Back to `meta lcm-display-parent`; redirects existing page-level Back controls (`btn-back-nav` or text starting
    with "Back"; not inside a dialog, drawer or table, not `data-lcm-keep`), adds one otherwise; none on the home page.
  - Refresh: keeps a page's own Refresh control (text "Refresh"), adds one otherwise: the page's revision adapter
    (`window.LcmDisplay.refresh`, `lcm-display-freshness.js`), else `POST /displays/refresh/<meta
    lcm-display-refresh-id>` and a reload, else a reload; F5 the same on pages without the adapter.
  - Uniform header group `.lcm-std-controls`: Theme, Print, Refresh, Help, Back (recognized by their text) in this
    order and one style at the right end of the page header (`header.topbar`, `header.top-bar`, `header`,
    `.header-container`; a page without a header gets the group fixed at the top right).
  - Keyboard: when the page itself does not scroll, the largest scrolling area gets the focus at load (Up / Down /
    Page Up / Page Down / Home / End scroll it).
  - More columns: removed on 2026-12-19 00:00:00 (the operator dropped the requirement; the arrow was not visible in the
    live test).
- DO daemon 10.2.14 (`src/do/registry.go`): routes, `/displays/<kind>/<id>`, artifacts and the render list come from
  the export (re-read when it changes; no restart for a new display); `GET /` with `Accept: text/html` serves the
  home page, other clients keep the status JSON; every display and snapshot page gets the navigation script, the
  Back meta (not the home page) and, for a renderable display, `meta lcm-display-refresh-id`.
- Intent call statistics (`src/do/intentcalls.go`): every command of `/execute` and every local `do.exe` call
  (`route.go` `clientReportIntentCall` -> `POST /intent_call`) is queued (256, never blocking) and written by one
  worker through `Update-LcmToolIntentCall` (`sync_tool_catalog_db.py --action record-call`) into `tool_intents`
  (`call_count`, `last_called_at`, `last_duration_ms`); a command line counts for the intent of its program (first
  token, or a script file named in it); ShowToolIntents shows them. Without a daemon the local call
  is not counted.
- `Open-LcmStandardDisplay`: before opening a browser window, `POST /foreground` with the page title (without its
  version part); a found window is brought to the front and no new one opens. A display in a background tab of a
  browser window is not found (the window title shows the active tab only).
- Display details of the live test: Tool Explorer header shows the active subsystem filter as text
  (`showHeaderSubsystem`, `assets/lcm-tool-explorer.js`; chosen in the Subsystem column filter); Rules Explorer header
  carries one version tag (static `LCM 10.0.0` badge removed); Dates dialog `z-index: 1000` (above the sticky table
  header of `StandardTableDisplay.css`, 50 / 51); ShowHome keeps title and filters frozen (`.frozen`, column headers
  stick below at `--frozen-h`). Tool Explorer colors come only from the `--te-*` tokens of `assets/LCMToolCatalog.css`;
  Execution Output renders ANSI SGR colors (`ansiToHtml`, `assets/lcm-tool-explorer.js`) and strips other control
  sequences. Theme (RULE-DSP-002): every display keeps the choice in `localStorage` `lcm_theme` (`lcm_theme_mode`
  written too); Control Hub: "Theme" button, `data-theme` set in the head, dark mode by `:root[data-theme="dark"]`
  (light default); Inventory Explorer: `body.light-theme` token block, choice applied on load.
  Print (`assets/lcm-table-print-atom.js`, RULE-DSP-007): live preview on sheets of the chosen paper size and
  orientation (mm), rows measured, break rows (`.lcm-preview-break`: band "Page n" and repeated header) inserted and
  removed before printing and on exit, too-wide tables scaled with `zoom`; grayscale = black text, white chips and
  headers; printing unclamps html / body / container height and overflow; preview and print set `body.light-theme`
  for their duration (`body.lcm-printing` while printing). Page margin: no title line (the display's header block
  prints once on page 1); bottom margin (at least 10 mm) with "Printed <date time> | Data <date>", "<display> -
  <subsystem>" and "page / pages" (CSS margin boxes, Chromium browsers; Firefox-based browsers print their own
  footer through the print option "Print headers and footers").
- PowerShell: `Get-LcmDisplayRegistry` / `Test-LcmDisplayId` (`modules/LcmDisplayDependencies.psm1`; a workspace
  without its own export, e.g. a test fixture, uses the module's registry); `Get-LcmDisplayDefinitions` takes
  renderer, artifact and render arguments from it (the map there keeps only freshness inputs);
  `Invoke-LcmDisplayRender.ps1` passes the render arguments as switches; `LcmDisplayHttp.psm1` routes from the
  registry; `Open-LcmStandardDisplay` accepts any id (the daemon refuses unknown ones). A new display = one registry
  row (seed in `lcm_display_registry.py` or an SQL insert) plus its renderer.
### 3.13 Live Display Data (CRP-382, segments S1-S4)

- `tools/lcm_data_service.py` (launcher `DoT/lcmdataservice.cmd`): resident read-only data service on
  `127.0.0.1:9877`, started non-elevated by the DO daemon. Endpoints (all need header `X-LCM-Key` = the daemon key
  of `%LOCALAPPDATA%\LCM\do.key`; requests with `Origin` / `Sec-Fetch-*` are refused): `GET /health`, `GET /views`,
  `GET /view/<name>[?args]` (`{view, source, asOf, revision, data}`), `GET /revision?views=a,b`
  (`{revision, asOf, source}`), `GET /payload?views=a,b` (object of the views; headers `X-LCM-Data-Revision`,
  `X-LCM-Data-AsOf`, `X-LCM-Data-Source`), `POST /stop`.
  - Port: the daemon starts the service with `serve --port <port> --daemon-port <daemon port>`; the port is 9877
    unless the daemon's environment sets `LCM_DATA_SERVICE_PORT` (on a port conflict: set it, then restart the
    daemon task); the daemon port follows `LCM_DAEMON_PORT` (default 9876). Started by hand, `serve` defaults to
    9877 / 9876.
  - Registered views only (`VIEWS`): `proposals` (ledger document of `proposals.db`,
    `lcm_proposal_store.export_document`), `documents` (keys of the repository documents, proposal documents and
    proposal plans; rescanned at most every 10 s), `document?key=` (one indexed document), `activity_log`
    (`logs/cm_activity.log`), `review_receipts?tag=&sha=&names=` (receipts of one item from `data/reviews/`),
    `user_tools`, `developer_tools`, `tool_intents_summary` (views of `tools.db`); S4: `tool_catalog` (Tool Explorer:
    `export_catalog` in the order and index of `Show-ToolsExplorer.ps1`, metrics and option lists of
    `Measure-LcmToolCatalogMetrics`, `tool_catalog_view`), `intents` (`export_intents`), `atoms` (`Show-Atoms.py`
    `load_atoms`), `strategies` (`sync_proposals_db.export_strategies`), `home` (`Show-Home.py` `build_rows` and
    `load_snapshots`). Each view declares its sources (database files, folder trees: ledger text files, failure-analysis
    reports); the revision is made of their marks.
  - Each query opens a short `mode=ro` connection (busy timeout 5 s) and closes it, so no open handle blocks the
    atomic replace of a database file; results are cached until the revision (file time and size) changes. The
    ledger revision also covers `docs/Proposals/_blobs` (newest time and entry count, about 15 ms): the store writes
    the text files after its commit. `lcm_proposal_store.export_document` reads in one read transaction (no mix of
    rows from before and after a write; a writer waits for the export). WAL stays off (operator 2026-12-19 00:00:00).
  - Ends itself when the daemon does not answer `/ping` three times (20 s apart) or its code (or the imported store
    code: store engines, `sync_tool_catalog_db.py`, `sync_proposals_db.py`, `lcm_display_registry.py`, `Show-Atoms.py`,
    `Show-Home.py`) changes; log `data/logs/lcm/lcm_data_service-<start>.log` (start, stop reason, errors).
  - CLI: `lcm_data_service.py views`, `lcm_data_service.py view <name>` (one payload view as JSON),
    `lcm_data_service.py query <view> [term ...] [--fields a,b] [--limit n]` (CRP-419: JSON lines, one per matching
    row with the matched fields and an excerpt; tokens `term`, `!term`, `field:value`, `field:!value`, all must hold;
    rows of list views and the entries of the ledger, intents, tool catalog, home and live review documents).
  - View `live_review` (CRP-419): latest non-superseded run per item (30 newest) with its steps, from the tables of
    `tools/lcm_live_review.py` in `proposals.db`.
- DO daemon 10.2.16 (`src/do/dataservice.go`): checks the service every 15 s and starts it when it does not answer
  (at most every 30 s); a data request waits up to 8 s for it; `POST /stop` stops it too. `GET /data/<view>[?args]`
  passes the service's answer through (`/data/health`, `/data/views`; unknown view 404, no service 503).
- Live displays (registry column `data_views`: `hub`, `dates`, S4 `tools`, `tool_intents`, `atoms`, `home`,
  `strategies`; CRP-419 `live_review`; CRP-416 `supervision`, section 3.18): `POST /displays/refresh/<id>` renders only on a format change (artifact missing or older than
  `renderer_path`, `template_path` or a `format_paths` entry, `formatStale`); status and refresh
  answer the data revision (`data-<revision>`), `publishedAt` = time of the data, `source`;
  `/displays/data/<id>` is the service payload of the display's views. `lcm-display-freshness.js` (unchanged polling,
  2.5 s) applies a new data revision in place through the page's `LcmDisplayApply`; its badge shows time and source
  of the data (T4).
- `tools/Show-LcmControl.ps1` renders the Control Hub and Dates templates without data (payload `{proposals:
  {proposals: []}, documents: [], live: true}`); the Control Hub fetches a document, the activity log and review
  receipts when shown (`fetchDataView`, `assets/CM_CONTROL_HUB.html`).
- S4 pages: `Show-Atoms.py`, `Show-Home.py`, `Show-ToolIntents.ps1`, `Show-Strategies.ps1` write their pages without
  data; each page has `LcmDisplayApply` (atoms: rows and repository filter; home: `setData` for groups, filters,
  reports, tree; intents: `toItems`, group / category filters; strategies: `setPayload`, accepts the ledger document);
  the Tool Explorer page (`Show-ToolsExplorer.ps1` passes no rows, `LcmToolCatalog.psm1` card ids) takes rows, metric
  cards and Tool / SubSystem / Category / Env options from `tool_catalog` and keeps filter selection and page config
  (`assets/lcm-tool-explorer.js`). ShowToolIntents and ShowStrategies open through the daemon
  (`Open-LcmStandardDisplay`), before from the file. Displays whose data is not in a database keep their renderer:
  rules (rule files), inventory (`inventory.json`), readiness, failure-analysis, ha_inventory (supervision is live
  since CRP-416, section 3.18).
- GoodMorning reports `[DATA SERVICE]` through `/data/health`; no answer is an attention item.
- `POST /hub-refresh` (CRP-320; `ProposalManager.psm1` calls it after a lifecycle change) only acknowledges
  (`{status: OK, delivered: true}`): open pages take the change from the data revision. The Go daemon has no
  `/hub-events` stream (the push stream of the PowerShell daemon).
- CRP-419 (RULE-DSP-017): daemon 10.2.17 names the source of a rendered display (`source`: `render <renderer>`,
  `renderSource`), so every badge shows time and source; readiness, supervision and ha_inventory carry the display id
  and the revision adapter; the adapter treats a page without `LcmDisplayApply` as current when its presentation
  revision matches (a re-render reloads the page).
- Live review page (CRP-419, CRP-386 option B): `tools/Show-LiveReview.py` (ShowLiveReview, display `live_review`,
  `/live_review`, parent hub, live view `live_review`): runs and steps; Passed / Failed / Skipped with note, Continue /
  Fix now / Defer for a failed step, Start run, Write to Walkthrough. Every answer runs
  `DoT/lcmlivereview.cmd` (`lcm_live_review.py record|dispose|start|render`) synchronously through `/api/action`,
  then the page reloads its data (read-after-write); item ids `CRP-nnn` / `BUG-nnn` only, results and dispositions
  fixed words, note text Base64 (`--note-b64`).
- Measured 2026-12-19 00:00:00 (Walkthrough CRP-382): refresh hub 5071 ms -> 3 ms, dates 4619 ms -> 3 ms; page hub 5.29 MB ->
  220 KB, dates 5.08 MB -> 13 KB; data hub about 20 ms (1 MB). S4: refresh 3-18 ms (before: tools 1785, tool_intents
  1281, atoms 953, home 1392 ms); data 37-209 ms, cached 4-73 ms.
### 3.14 Catalog Macro Sync (CRP-280, BUG-420)

- `tools/Sync-LcmCatalogMacros.ps1` (`-SubAction Sync|List|Add|Update|Retire|Validate`, `-DryRun`,
  `-MacroFilePath`, `-CatalogPath`): writes the managed section of every catalogued `Show*` tool into
  `.agents/rules/macro-definitions.md` (RULE-LCM-021) and keeps the manual macros.
- Line endings (BUG-420): the file is read as LF (a CRLF file is normalized when read) and every write joins with LF
  (newline-lf, BUG-365); Sync ends the document with exactly one LF, so a repeated sync leaves the file unchanged
  (the Claude adapter hash taken after a sync stays valid through the completion's line-ending normalization).
- Tests: `tests/Sync-LcmCatalogMacros.Tests.ps1` (10, incl. LF on every write, Update in a CRLF file, repeated sync).
- CRP-339: the default target is `LCM_AI/docs/Rules/macro-definitions.md` (the managed section is a generated index of the
  tool catalog; the compact canonical `.agents/rules/macro-definitions.md` keeps the normative macro table).
### 3.15 Rule Drift Check And Content-Since (CRP-400, CRP-412)

- `tools/lcm_rule_drift.py` compares the canonical rules (`LCM_AI/.agents/rules/`) with the Claude adapter
  (`LCM_AI/.claude/rules/`): inventory and tier (RULE-AUTH-004), hash table `translation/CANONICAL_HASHES.md`, cited
  Source version, rule ID coverage and (CRP-412) the `Content-Since` line of every rule file and adapter
  projection (RULE-DOC-003 item 3). `Submit-ReviewResult.ps1` runs the check for every LCM_AI commit that touches
  rule files; a finding refuses the commit.
- Content-Since: `rule_body` is the file without frontmatter, title, comment lines before it and header (up to
  `---`, or up to the last header field in older layouts). Reference (BUG-446, RULE-REV-015): the accepted state of
  the previous version, i.e. the oldest revision carrying the newest recorded Version other than the file's own (a
  version raise happens only at a review acceptance; later checkpoint commits with unreviewed text under the old
  Version are skipped); HEAD only when the history holds no other version. Changed rule text -> the file's Version;
  header-only change -> the value stays. `--update-hashes` sets it that way, then rewrites the hash rows;
  `--fill-content-since` set it once from `git log --follow` (Version of the oldest revision with the same rule
  text; unchanged back to the first revision in LCM_AI -> `<= <version> (history before the move not traced)`).
  Before the first fill a missing line was reported only for new files.
- Tests: `tests/test_lcm_rule_drift.py` (rule text across header layouts, fill from a test history, maintenance
  against the accepted previous version, checkpoint commit with unreviewed text (BUG-446), missing line).
- CRP-339: when `LCM_AI/.claude/rules` is the relative symlink to `../.agents/rules` (one rule set), the check verifies
  that link and the Content-Since lines of the canonical files only; the adapter comparisons and the hash table are
  gone (`translation/CANONICAL_HASHES.md` retired).
- CRP-339: `tools/lcm_lifecycle_tables.py` 10.8.2 reads the compact rule: the revision route from the line
  `- ` + '`reinstate <CRP>`' + ` ...` when the former section `### Reinstating` is absent (same target states), and the main path
  as the first arrow line whose states start with `suggested` and reach `pushed` (the compact text has other arrow
  lines before it).
### 3.16 Display Contract And Item Views (CRP-390, CRP-381)

- `assets/lcm-display-nav.js` (10.8.1, injected into every display page by the DO daemon) carries the common part of
  the contract (Requirements section 3 items 7 and 8):
  - Theme: one state, `localStorage` `lcm_theme` (`lcm_theme_mode` kept), light by default; applied as
    `html[data-theme]` and `body.light-theme` / `body.dark-theme` (the pages key their palettes on one of the
    two); written at load, so a page's own init reads the same choice; the `storage` event makes every open display
    follow a change. The page's own theme control is replaced by the common one (`lcm-display-nav-theme`, keeps the
    page's id); a page without one gets one.
  - Labels: the standard controls carry `LABELS` (Theme, Print, Refresh, Help, Back) in this order.
  - Frozen header: a page whose document scrolls gets `.lcm-frozen-header` (sticky, background of the current
    theme) on its header unless the header sits in a sticky or fixed area.
  - The layer applies itself after the page's own `DOMContentLoaded` handlers (`setTimeout 0`; a deferred script
    runs before them), so no page init relabels or re-themes the common controls afterwards.
  - Item views: `window.LcmNav` with `params()` (query of the current URL), `item(params, label)`
    (`history.pushState` with the query, page title `<label> - <display title>`; same URL = title only) and
    `onItem(fn)` (called on `popstate` with the restored params); `theme(t)` sets the theme.
- Item views: Control Hub `?Item=CRP:<id>` / `COH:<id>` (`selectItemTarget` -> `setItemUrl`; a deep link waits
  in `pendingUrlItem` until `LcmDisplayApply` brings the ledger; `?Id=` stays the work-queue launch filter);
  Inventory Explorer `?repo=<name>` (documents window) and `?repo=&doc=<path>` (preview); Rules Explorer
  `?Rule=<file>` (`Domain` / `Filter` kept). Closing an item view writes the plain page URL as a new entry,
  so browser Back returns to the item.
- Pages: Inventory Explorer template 10.8.4 (page = window height, header / cards / search frozen, only the table
  scrolls; compact cards; dark muted text `#7d8590`; column filter drop-downs Domain / Role, LCM Version, Git
  Status, Governance in a second header row (`rowValues`, `fillColumnFilters`); documents window 94vh with list
  and preview sharing the height, `n of m selected` in its top row, no Close button; light by default; the static
  `LCM Active 10.0.0` badge removed, RULE-DSP-016); `assets/ShowStrategies.html` 10.8.2 (dark palette, tokens
  instead of fixed colors); `tools/Show-Rules.ps1` 10.8.7 (`lcm_theme` instead of `lcm_rules_theme`, light by
  default); `assets/StandardTableDisplay.css` 10.8.1 (light tokens = canonical palette, before Solarized cream);
  Control Hub template 10.8.15 (Execution Output opens after every completed action, success too: CRP-390 L2);
  `tools/Show-Home.py` 10.8.2 (Open in a new tab). Browser: the daemon opens a display with
  `cmd /c start "" <url>` (Windows default browser); no LCM code chooses a browser (CRP-381 T4).
- `tools/lcm_display_contract_check.py` (CRP-390 T3): every registered display with a route is loaded through the
  daemon in headless Edge (App Paths entry, fresh profile, `--dump-dom`) and checked: standard control group with
  the common labels in order, Theme and Refresh present, Back on every display but home, `data-theme` and body class
  agree, light in a fresh browser, data badge `#lcm-display-status`, page title. `--display <id>`, `--json`,
  `--budget <ms>`; exit 0 / 1 findings / 2 could not run.
- Tests: `tests/ControlHubLaunchFilters.test.cjs` (deep-link ITEM applied when the ledger arrives),
  `tests/test_lcm_atoms.py` (table area bounded by the Inventory Explorer layout).
### 3.17 Browser Extension LCM Display Tabs (CRP-414)

- Daemon 10.2.18 (`src/do/extension.go`): `POST /displays/activate {url, waitMs}` (local callers; url must be a
  display URL of the daemon) -> when the extension polled within 40 s the request is queued and answered with
  `{extension, found, title, active}` within `waitMs` (default 1500, at most 5000 ms); a found tab's window is raised
  by its title (`WaitForWindowForeground`); without a recent poll `{extension: false}` at once. `GET /ext/poll`
  (extension long-poll, 25 s, header `X-LCM-Ext: 1` required, previous result in `done` / `found` / `title`,
  version `v`) answers `{id, url}` or 204; `GET /ext/status` -> `{connected, lastPoll, version}`. Only GET with
  the custom header, so `guardMutations` / `requireCaller` need no exception; a foreign page cannot send the header
  without a CORS preflight. Tests: `src/do/extension_test.go`.
- Extension `extensions/lcm-display-tabs/` (Manifest V2, persistent background page: Firefox suspends MV3 event
  pages, which would end the long-poll; id `lcm-display-tabs@lcm.local`; permissions `tabs` and the daemon
  hosts, without a port because Firefox-based browsers reject one in a match pattern (BUG-499), the port being
  checked in the code): a display matches by port and path (`/` = `/home`); the most recently used matching tab is activated,
  loads the asked URL when it differs, its window gets `focused`; the title after the load is reported.
- `modules/LcmStandardDisplay.psm1` 10.8.3: `Open-LcmStandardDisplay` asks `/displays/activate` first, then the
  window lookup (`/foreground`), then a new tab.
- `tools/lcm_browser_extension.py` (`browser`, `pack`, `install --confirm`, `uninstall --confirm`,
  `status [--quiet]`): default browser from the http UserChoice ProgId; Firefox-based = `omni.ja` with the policy
  engine (`MOZ_APP_NAME`, `MOZ_REQUIRE_SIGNING` read from `AppConstants`); `install` merges `ExtensionSettings`
  (force_installed, `install_url` = `data/artifacts/extensions/lcm-display-tabs.xpi`) and, for an unsigned build,
  `Preferences` `xpinstall.signatures.required` false locked into `distribution/policies.json` (backup
  `policies.json.lcm-backup`); `status` reads `extensions.json` of the profile named in `profiles.ini`
  `[Install<ProgId suffix>]` and `/ext/status`. `pack` writes a deterministic archive (fixed entry times).
- Edge (operator 2026-12-20 00:00:00): one `background.js` for both builds (`api = browser || chrome`); the Chromium build
  (`manifest.chromium.json` -> `data/artifacts/extensions/chromium/lcm-display-tabs/manifest.json`, Manifest V3
  service worker, permission `alarms`) is woken by a 30 s alarm that restarts the poll loop when the worker was
  suspended. `status` checks Edge when it is the default browser or owns a visible window (EnumWindows +
  `tasklist`; background processes of Edge's startup boost do not count): an `extensions.settings` entry of an
  Edge profile (`Preferences` / `Secure Preferences`) with the Chromium folder as path and no disable reasons.
  `install --browser edge` builds and prints the Load-unpacked steps.
- Integration test `tests/lcm_display_tabs_edge.integration.mjs` (headless Edge, throw-away profile,
  `--load-extension`): background `/tools` found and loaded with the asked URL, no new tab; display not open ->
  `found: false`.
- GoodMorning 10.8.10: `[BROWSER EXTENSION]` (`status --quiet`; not installed / not active = attention item).
### 3.18 Supervision Inventory (CRP-416)

- The tasks and runs of LCM_Supervision live in the new core repository `LCM_Supervision_Inventory`
  (`data/supervision.db`, projection `data/supervision.sql`, store `tools/lcm_supervision_store.py`; its own
  `docs/DataDesign-Supervision.md`).
- `tools/lcm_data_service.py` 10.8.3: view `supervision` (`lcm_supervision_store.read_payload`, read-only; source
  `LCM_Supervision_Inventory/data/supervision.db`); the store module is watched code (a change ends the service).
- `tools/lcm_display_registry.py` 10.8.4: `DATA_VIEWS['supervision'] = 'supervision'` (the Supervision Hub is a live
  display; its page is written without data).
- Core repository lists (`LcmPackageVersion.psm1`, `LCM_PushEligibility.psm1`, `LcmReviewCompletionAtoms.psm1`,
  `Invoke-ProposalAction.ps1`, `Submit-ReviewResult.ps1`, `Sync-LcmModuleVersions.ps1`,
  `Test-DocumentationCompleteness.ps1`, `Test-LCMIncrementalGovernance.ps1`, `Test-LcmExternalToolDocumentation.ps1`,
  `lcm_doc_check.py`) and the tool scan (`LcmToolScanLocations.psm1`: `LCM_Supervision_Inventory\tools` `*.py`,
  group LCM_Supervision) name the new repository. The list is still kept in each of these places (no shared source).
### 3.19 Tool Catalog And Elevation (CRP-422 Part 1)

This section describes the tool catalog and the elevation decision as one mechanism, as the code works on
2026-12-22 00:00:00. Sections 3.7 (DO route decision, BUG-421 refusal and admin trampolines) and 3.11 (atoms, call scan,
ShowAtoms) keep their change details. A place marked "⚠ **REVIEW** current behaviour, under review (CRP-<nnn>)" is described
as it is; its correction is planned in the named item. Evidence: `data/analysis/CRP-422/Part1-Inventory-R001.md`.

#### 3.19.1 Store

The tool store is `data/tools/tools.db` (SQLite; projection `data/tools/tools.sql`; full DDL in
`docs/DataDesign-Tools.md`). Its tables:

| Table | Content | Written by |
|:--|:--|:--|
| `tools` | one row per catalogued tool file (name, short name, subsystem, category, audience, role, domain, admin (yes / no), type, description, example, relative path) | catalog build (3.19.2), replaced as a whole |
| `tool_aliases`, `tool_parameters`, `tool_dependencies` | aliases (extra trampoline names), parameters from the PowerShell param block, referenced scripts | catalog build |
| `tool_intents` | one row per intent key (goal, executable, script, trampoline, `elevated`, copies of subsystem / category / audience / role, call statistics) | catalog build; statistics by the DO daemon (3.19.6) |
| `intent_parameters` | parameters of an intent | catalog build |
| `atoms` | one row per intent script, owned by the tool of the same file (`elevated` = highest `elevated` of its intents); never deleted, archived when the script is gone | `rebuild_atoms` on every store write |
| `tool_atom_permissions` | the elevated actions an eligible tool may call, by tool path and intent key (catalog field `AllowedAtoms`); the one permission list (CRP-427) | catalog build; `add_own_permissions` |
| `atom_permissions` | no longer filled (CRP-427); kept empty | `rebuild_atoms` empties it |
| `atom_calls` | scanned calls of an atom by a catalog tool (3.11) | `rebuild_atoms` |
| `runtimes` | registered interpreters (RULE-PY-010) | `ensure_runtimes` |
| `standard_displays` | standard display registry (documented with CRP-424) | `lcm_display_registry.py` |



Columns of `tools` that steer behaviour:

| Column | Values today | Effect |
|:--|:--|:--|
| `admin` | 1 yes (82 tools), 0 no | 1 = eligible for elevation (CRP-427, RULE-ELEV-001): with its own action in the list the trampoline gets the elevation branch (3.19.4); the daemon grants only listed actions to an admin user (3.19.6) |
| `audience` | `User` (59), `Developer` (291) | Tool Explorer audience filter (3.19.7), README tables; the Tool Explorer value `Internal` is not stored: ⚠ **REVIEW** current behaviour, under review (CRP-428) |
| `role`, `category`, `domain` | free text | display and grouping; they do not decide the audience (CRP-428) |
| `intent_elevated` | NULL / 0 / 1 | declared elevation of a new intent of the tool (CRP-345); seeds `tool_intents.elevated`, the one elevation flag of an action; `atoms.elevated` mirrors it |
| `no_exit` | 0 / 1 | metadata only; trampolines never start `pwsh -NoExit` (BUG-388) |

#### 3.19.2 Catalog Build (`tools/Update-ToolCatalog.ps1`)

The catalog build is the main writer of the store. Steps in order:

1. Scan: every location of `Get-LcmToolScanLocations` (`modules/LcmToolScanLocations.psm1`): `LCM_Inventory\tools`
   (`*.ps1`, `*.py`), `LCM_Inventory\tools\automation` (`*.ahk`), `General_Tools\tools` (`*.ps1`),
   `SystemConfiguration\tools` and its subfolders (`@*`, `*.ps1`, `*.cmd`), `HaSSD06`, `HaSSD06\tools`,
   `HaSSD06_Inventory\tools`, `LCM_Supervision\tools`, `LCM_Supervision_Inventory\tools`; skipped: `scratch`, `.venv`,
   `__pycache__`, `LCM_Inventory\Cmd`, `LCM_Inventory\DoT`; a symbolic link counts once with its target. The type
   follows the extension (PowerShell, Python, Batch, Executable, Registry, Shortcut, Instruction, AutoHotkey).
2. Metadata of each file, later sources overriding earlier ones:
   1. the stored `tools` row (matched by path; by name only when the recorded path no longer exists);
   2. the dictionary `$metadataOverrides` inside the script (66 tool entries; `Audience` and other display values, no `Admin`);
   3. `config/tool_catalog_overrides.json` (merged into the dictionary, wins over it);
   4. a file without any metadata gets audience `Developer`, role and category `Utility`, description
      "`<name>` execution tool.";
   5. admin: the stored value or an operator edit (1 / 0) is kept; a new tool starts as 0. No heuristic and no
      repository declaration changes it (CRP-427).

   For the other columns a value stored in `tools.db` is replaced at the next build wherever a later source names it:
   ⚠ **REVIEW** current behaviour, under review (CRP-428).
3. Short name: the declared one, else derived from the file name (numbering such as `@20-` stripped; `Create`,
   `Set`, `Show`, `Get` and action verbs kept as prefix, `Invoke-` dropped, separators removed); a collision gets the
   domain prefix, then the repository prefix and a counter.
4. Parameters (PowerShell AST of the param block, help text from `HelpMessage` or `.PARAMETER`), dependencies
   (`.DEPENDENCIES` header, referenced script files, AST), NoExit (metadata, see 3.19.1).
5. Write: the sorted list goes to `Save-LcmToolStoreDocument -Store catalog`, which runs
   `tools/sync_tool_catalog_db.py --action import`: `write_tools` deletes and re-inserts every row of `tools`,
   `tool_aliases`, `tool_parameters`, `tool_dependencies` and `tool_atom_permissions`; `rebuild_atoms` then updates
   `atoms`, gives an eligible tool without a list its own action, refreshes `atom_calls` and the display registry.
6. Trampolines: one `DoT/<name>.cmd` per short name and alias (3.19.4); an existing file without the marker
   `:: Generated by Update-ToolCatalog` is kept; AutoHotkey atoms get none (they run only through `Invoke-LcmAhkAtom`).
7. Every `*.cmd` directly in `LCM_Inventory\tools` is deleted (legacy companion launchers).
8. Intents: per tool the keys file stem, stem without `-` / `_` (not for `@` names) and short name, plus 16 fixed
   shortcuts (`bcr`, `tools`, `push`, `showcm`, ...). `elevated` keeps the stored value; a new intent takes the
   tool's declared `IntentElevated`, else 0. `audience`, `role`, `category` and the subsystem are copied from the
   tool; call statistics are kept. Written with `Save-LcmToolStoreDocument -Store intents` (`write_intents`
   replaces `tool_intents` and `intent_parameters`).
9. `docs/README.md` is regenerated: tool tables for audience `User` and `Developer`.

The build ends with the elevation policy export (3.19.5); a failed export fails the build (BUG-429).

Other writers:

| Writer | Effect |
|:--|:--|
| `tools/Create-LcmTool.ps1` 10.8.2 | scaffolds a new PowerShell tool (DOX header, StrictMode, `-h`, logging), its trampoline and, in a child repository, a symbolic link, then runs the catalog build |
| `tools/Sync-ToolSymlinks.ps1` 10.8.2 | keeps symbolic links in `General_Tools` to the catalogued tools of child repositories and removes orphaned links |
| Tool Explorer (BUG-429) | edits (cell, bulk, NoExit) are staged in the browser and block the tool; Set posts the staged fields to the DO daemon `POST /sync_json`, which merges them field by field into `config/tool_catalog_overrides.json` (allowed fields, `Admin` 0 or 1, other entries kept; atomic write) and runs the catalog build with the explorer token; the page reports success only on status OK, else the reason, and the tool stays blocked; Revert is local |
| DO daemon, `src/do/intentcalls.go` | every command run through `/execute` updates `call_count`, `last_called_at`, `last_duration_ms` of its intent through `Update-LcmToolIntentCall` (`record-call`); a full queue drops the statistic |

#### 3.19.3 Store Engine

- `tools/sync_tool_catalog_db.py` (the only code with SQLite access to the store): actions `import` (document from
  stdin into the tables, then `rebuild_atoms`), `export` (`--store catalog` / `intents`: the tables as the
  document shape of the retired JSON files), `record-call`, `sync`, `verify`, `dump` / `restore` (`tools.sql`),
  `migrate`; `admin_level` maps a value to 1 or 0 like the catalog build. Readers open the database read-only.
- `modules/LcmToolCatalog.psm1` 10.8.10: `Get-LcmToolStoreDocument`, `Save-LcmToolStoreDocument` (the only
  PowerShell writer), `Get-LcmToolCatalogData`, `Measure-LcmToolCatalogMetrics` (admin metric = tools with admin 1),
  `Test-LcmToolOwnElevation` (admin 1 and own action listed; used by the catalog build and the PowerShell launchers),
  `Format-LcmToolCatalogCli`, `Build-LcmToolIndexHtml` (Tool Explorer page), `Update-LcmToolIntentCall`,
  `Send-LcmIncidentTelemetry`. The engine runs on the registered interpreter (`modules/LcmRuntimeAtoms.psm1`,
  `Get-LcmRuntimePath -Key python`). `LCM_TOOLS_DB_PATH` redirects the store to an isolated copy for tests.
- `tools/Sync-LcmToolCatalogDb.ps1` 10.8.6: PowerShell front end of the engine actions.

#### 3.19.4 Trampolines (`DoT/*.cmd`)

Generated per short name and alias (390 files). Body by type, with `%~dp0..\..\<relative path>`:

| Type | Body |
|:--|:--|
| PowerShell | `pwsh.exe -NoProfile -ExecutionPolicy Bypass -File "<tool>" %*` |
| Python | `"<registered python>" "<tool>" %*` inside `setlocal` / `endlocal` |
| Batch | `call "<tool>" %*` |
| Executable | `"<tool>" %*` |

Each body is preceded by `echo # [LCM Launcher] %~nx0 - Goal: <description>`. A tool with admin 1 that lists its own
action adds the elevation branch: `net session` first; when it fails (not elevated) the trampoline runs
`do.cmd -elevated -noexit -command "<launch of the tool> %*"` and exits with its code (details 3.7). Two trampolines
are hand-written gateways: `do.cmd` and `run.cmd` (`Invoke-LcmAction.ps1`).

#### Status Control and typed lifecycle views (CRP-266 step 1)

`tools/lcm_status_control.py` answers, read-only, which lifecycle actions a target (item or cohort) allows, why not,
and what an action would change (all or nothing for a cohort; an older expected revision is refused). The data service
serves it as the views `control_state` and `control_preview` (`GET /data/<view>?target=...` through the DO daemon);
contracts: `config/contracts.json`.
`execute <target> <action> --revision R` (step 2) runs an allowed action through
`Invoke-ProposalAction.ps1` with separate arguments, then compares the new states with the preview.
Step 3: `POST /control/execute` on DO (daemon key) forwards the typed request to the data service. The Control Hub uses
it for do, verify, bcr, complete, hold, reopen, reinstate, supersede, force and retire on one item or cohort and (step 4) for the workspace switches
(target `workspace`);
step 5 adds item lists (`n,m`), proceed, priority, cohort membership (`cohort-<verb>`), review obligations and the
override switches. Command strings remain for maintenance, BCR preview, purge, push and the legacy bulk commit, delete
and defer.

#### Stores after a git operation (BUG-460)

The `.sql` projections of `proposals.db` and `tools.db` are tracked in git, written at push and only read at rebuild.
When a pull, merge or branch switch changed one, the shared git hook (`LCM_AI/.githooks`, `lcm_hydrate`) runs
`tools/lcm_db_store.py --action after-git`: equal content needs nothing; on a difference the operator chooses rebuild
(with a backup), show or keep on a terminal; without one the database is kept and the choices are printed. A file-only
checkout runs no check. A kept difference is overwritten from the database at the next export.

#### Readiness of forward transitions (BUG-467)

Every forward transition (`suggested` to `in_progress`, `verified`, `in_review`, `completed`) requires
`tools/lcm_readiness.py`: Specification present, Implementation Plan and Walkthrough written from `verified` on,
documentation gate and rule checks over the governed repositories with uncommitted changes. It is enforced in
`Move-LcmProposalLifecycleState` (all actions) and before any change in `Complete-Review.ps1`; a Status Control
preview names missing documents (`not_ready`). `push` keeps its own full checks.

#### Review completion and temporary pages (BUG-469, BUG-470)

`Submit-ReviewResult.ps1` empties the git index before it stages: the reviewed disk state is the only input of a review
commit. `Show-CmdFolderAnalysis.ps1` writes its page to `LCM_Inventory/scratch/cmd-analysis/`, which the GoodNight
cleanup of temporary items empties after 7 days.

#### 3.19.5 Elevation Policy (`tools/Export-LcmElevationPolicy.py`)

Reads `tools.db` read-only and writes `data/tools/elevation_policy.json`, the only elevation input of the DO
daemon (it has no SQLite driver; it reloads the file when its time stamp changes):

- `elevated_atoms`: every script with an intent `elevated = 1`, its intent keys and a required parameter switch.
- `tools`: admin (1 / 0) of every tool; `allowed_atoms`: the permission list of every tool that has one.

The consistency check of the sources is a separate tool, `tools/Test-LcmElevationConsistency.py` (name
`CheckElevation`, BUG-457): run on operator request or after a change of the elevation rules, never by a runtime
procedure. It reports `elevated-atom-without-tool`, `elevated-atom-without-permission`,
`non-eligible-tool-invokes-elevated-atom` and `eligible-tool-invokes-unlisted-atom` (exit 3). A call is a line with `&`, `-File`, `do` or
`Start-Process` naming the atom, a `Join-Path` variable that is run, or an AHK `-Intent` of the atom.
**Rule checks (CRP-373, `tools/lcm_rule_checks.py`, name `CheckRules`).** Gate 7 of `Test-GeneralReadiness.ps1` runs the
mechanical rule checks that are relevant: the rule file or a file the rule applies to changed on disk since the last
pass (hashes in `data/readiness/rule_checks_state.json`); `CheckElevation` only for a changed rule or permission set.
A check blocks in a repository once it has passed there, before that it warns. Line endings are not a check: gate 7
repairs them silently first (`Repair-LcmLineEndings.py`). `--all` runs everything. The former gate on the `$ElevatedOperations` list is removed.
`Test-RepoReadiness.ps1` gate 4 runs the Python unit tests next to Pester.

Number, name and check status of every rule entry are part of the rule files (CRP-463):
`**RULE-X-001** (name) [check: <name> | enforced: <where> | judgement | unchecked: <why>]`. `lcm_rule_checks.py` reads them;
editing only a tag reruns nothing. `ShowRules` lists one row per rule with a filterable Check column.
**BCR baseline selection (CRP-461).** `bcr -UseDrive <X:>` (replaces `-Unpin`) clears the pin and reviews the newest
backup file on that drive, unmounting an older baseline there through DO after the RULE-REV-013 question. Baseline
dates are the backup file's time.

`Invoke-LcmDaemonCommand` (`modules/LcmDoClient.psm1`) throws when the daemon answers `REFUSED` or `DENIED`.

The catalog build runs the export at its end (3.19.2, BUG-429); with `LCM_TOOLS_DB_PATH` set it reads that store
and writes the policy next to it. `tools/convert_crp427_admin.py` (dry run without `--apply`) converted the former
levels 0..3 once from the review table of CRP-427.

#### 3.19.6 DO Elevation Decision (`src/do/elevation.go`, `callerid.go`, `auth.go`)

For every command the daemon runs (`/execute`, `/api/execute`, `/action`, `/api/action`, all `handleExecute`),
CRP-511: a refused `-elevated` request of an administrator at the screen is first offered for one elevated run
(`src/do/consent.go`, route `/api/elevation/consent`, helper `do consent`); `lcm_readiness.py` refuses `do` for an item
whose Gate 0 Contract still holds the template text.

`verifyLegalElevation` decides (`GET /api/elevation/verify?command=...` returns the verdict without running):

1. Named atoms: the command's words ending in `.ps1`, `.psm1`, `.cmd`, `.bat`, `.reg`, `.py` that are elevated atoms
   of the policy; a missing required switch is noted.
2. Non-elevated: no atom; a composite command (`;`, `|`, `&&`, redirection, newline, `$(`, backtick); an
   unauthenticated caller; a missing required switch; a shell user who is no administrator (`shellUserIsAdmin`:
   split UAC token, or an elevated shell token without UAC).
3. Tool: the caller is identified from the loopback connection (TCP table -> process id -> command line -> up to 6
   parents; the first process naming a catalogued tool). The DO client and the gateway scripts (`Invoke-LcmDo`,
   `Invoke-LcmAction`, `Invoke-InteractiveDesktop`) are skipped. Without a catalogued caller the tool is the atom.
4. `elevationDecision`: elevated only when the tool has admin 1 and every named atom is in its list. A script that
   calls another one in the same process is invisible: the outermost catalogued script is the caller.
5. Refusal (BUG-421): a request with `-elevated` whose verdict is non-elevated runs nothing (status `REFUSED`, exit 1).
6. Execution: elevated with the daemon's token (the daemon runs elevated, logon task with highest run level);
   non-elevated with the explorer token (`startUnelevated`).

Authentication (`auth.go`): a key of 32 random bytes, new at every daemon start, in `%LOCALAPPDATA%\LCM\do.key`;
every request that changes state is refused without it (401), also from a local
program (CRP-452). `modules/LcmDoClient.psm1` sends the key for PowerShell callers.
Pages served by the daemon carry a key shim (`keyShimScript`) that adds the key to same-origin requests; after a
daemon restart (new key) a request answered 401 makes the shim read its own page again, take the new key and repeat
the request once (BUG-433), so an open page keeps working without a reload.



#### 3.19.7 Readers And Displays

- Tool Explorer (`ToolExplorer` / `tools`; `tools/Show-ToolsExplorer.ps1`, page by `Build-LcmToolIndexHtml`,
  client `assets/lcm-tool-explorer.js`, live data view `tool_catalog`):
  - audience filter All / Internal / User / Developer / TestSupport: matches the stored `audience` only (CRP-428); `Internal` also shows `TestSupport` (CRP-515);
  - admin column shows yes / no (eligible for elevation);
  - running a tool posts `/api/action` (`DO`, synchronous, never with `-elevated`; the DO decides, 3.19.6); the
    details dialog shows exactly that command (BUG-429); Help writes the tool's `-h` output to
    `scratch/help_<tool>.txt` and opens it in Notepad++ through `/execute`, and reports a refused or failed answer
    (BUG-433);
  - edits are staged until Set (writer table in 3.19.2); rename, archive, cleanup, delete and add option are not
    implemented in the DO daemon and answer 501, which the page reports (BUG-429).
- ShowToolIntents (`tools/Show-ToolIntents.ps1`; columns Level, Elevated, Atom; 3.11), ShowAtoms
  (`tools/Show-Atoms.py`, 3.11).
- `tools/Show-ToolIndex.ps1` 10.8.0 delegates to `Show-Tools.ps1`, which no longer exists (current behaviour, under
  review (CRP-428)).

### 3.20 Further Lifecycle, Review And Baseline Units (CRP-423)

> ⚠ **REVIEW:** entries of this section were taken from file headers, file names and code tables and were not compared with what the code does. Rows marked ⚠ are doubtful: no caller found, no or a cut description, a retired name, or a route that only answers "not implemented".

| Unit | Role | Called by |
|:---|:---|:---|
| `modules/CompactBCompareReview.psm1`, `tools/Invoke-CompactBCompareReview.ps1` | Review projection of manifest-selected files into scratch `Baseline` / `Working` roots; `-Launch` opens Beyond Compare read-only through DO. | operator |
| `modules/LcmPushRequalification.psm1`, `tools/Invoke-LcmPushRequalification.ps1` | Stepwise requalification before PUBLISH (RULE-DEC-005): resets relief switches, checks syntax and encoding, runs the quality gates, completes minimal-test items, records a receipt. | `Invoke-LCM_Push.ps1`, operator |
| `tools/Complete-ReviewCohort.ps1` | Forwarding shim to `Complete-Review.ps1` (CRP-357). | launchers |
| ⚠ `tools/Invoke-BcrDispatcher.ps1` | BCR cohort scope defaulting and confirmation; delegates to `Invoke-ProposalAction.ps1`. | no code caller found |
| ⚠ `tools/Get-OpenProposals.ps1` | Open items in chronological order. | no code caller found |
| ⚠ `tools/Get-ReposUnderReview.ps1` | Repositories under review with changed file counts and review status. | operator, named by `ProposalManager.psm1` |
| `tools/Update-Proposal.ps1` | Writes the disposition of an LCM_AI proposal record. | `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Sync-LcmProposalsDb.ps1` | Sync, dump, hydrate and query of `proposals.db` (CRP-322; ledger writes are now `lcm_proposal_store.py`). Current behaviour, under review. | `Invoke-LcmMajorCleanup.ps1` |
| ⚠ `tools/Publish-LCM_ProposalBundles.ps1` | Commits, and optionally pushes, only `docs/Proposals` content of the governed repositories. | no code caller found |
| `tools/Invoke-LearnedAdviceReview.ps1` | Lists, accepts, rejects and promotes the candidates of `LEARNED_ADVICE.md`. | operator |
| `tools/Create-LCM_Baseline.ps1` | Configuration baseline snapshot of all workspace repositories. | operator |
| ⚠ `tools/Test-MacriumCurrentBaseline.ps1` | Plausibility check of the mounted BCR baseline. | no code caller found |
| `tools/Dismount-MacriumCurrentBaseline.ps1` | Detaches the current BCR baseline (F: to I:). | `Invoke-MacriumDailyBcrBaseline.ps1` |
| ⚠ `tools/Test-LCM_Readiness.ps1` | LCM_AI self-readiness checks before testing on real repositories. | no code caller found |
| `tools/Test-RealRepoProposalCleanup.ps1` | Reports proposal files in a target repository that are void because they are implemented. | `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Invoke-LcmGiantReview.ps1` | Retired stub of the former review launcher. | none |

## 4. Data Models & JSON Schemas

### Proposal Ledger Schema (retired document shape)

Since CRP-358 (2026-12-01 00:00:00) the ledger is `data/proposals/proposals.db` only; `proposals.json` is deleted. The
tables, child tables, text files (`docs/Proposals/_blobs/`) and tools are specified in `DataDesign-Proposals.md`
section 2.4. `tools/lcm_proposal_store.py --action export` still produces the document shape below (the shape
every reader of `Get-ProposalStore` receives); `ProposalManager.psm1` `Read-` / `Write-` / `Test-LcmProposalDocument`
map the live ledger path to the database. Example of a record (historical sample):

```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "version": "10.2.0",
  "updated_at": "2026-10-13 18:05:38",
  "proposals": [
    {
      "id": 156,
      "crp_id": "CRP-156",
      "timestamp": "2026-10-13 15:30:00",
      "title": "Standardize HTML Presentation Artifacts to data/artifacts/",
      "origin_repo": "LCM_Inventory",
      "state": "pushed",
      "progress_state": "pushed",
      "priority": "M",
      "author": "Rolf, LCM_AI",
      "details": "Relocate runtime HTML viewer generation to untracked data/artifacts/.",
      "plan_path": "LCM_Inventory/docs/Proposals/CRP-156-LCM-10.0.0-Standardize-HTML-Presentation-Artifacts-To-Data-Artifacts.md",
      "pushed_at": "2026-10-13 18:05:33"
    }
  ]
}
```

### 4.1 Recovery-Lifecycle Documentation Contract

The planned ledger/tool evolution uses `state` plus `state_reason` as one flat
current lifecycle record. Historical `state_history` data is append-only:
legacy entries remain byte-for-byte historical evidence, while future entries
may include `from_state`, `state_reason`, revision, cohort, semantic-delta,
review, and test-scope fields.

Active CRP/BUG bundles are temporary specifications. Push absorbs their
implemented delta into baseline tripartite documentation; reopening the same
work returns the same ID to `suggested` and appends a revision event. A semantic
specification change similarly restarts only affected IDs and drives
delta-only review/testing. A cohort coordination bundle records shared members,
dependencies, and aggregate verification without replacing individual records.

`ShowCM` is documented as both an overview and requested state-navigation
surface, with accept/reject and repository/cohort/complete forms. BCR remains
the main visual review surface. Review is not required for generated artifacts,
scratch content, data, logs, or routine test output; an unfiltered BCR peek and
helpful advisory are allowed. Managed lifecycle hooks remain applicable to
governed lifecycle transitions.

#### Lifecycle State, Gate, Action, and Switch Contract

The lifecycle table of `LCM_AI/.agents/rules/ProposalReviewFlowPolicy.md` is the
lifecycle authority; `modules/ProposalManager.psm1` enforces it through the lifecycle
tables generated from it (CRP-398, `LcmLifecycleData.psm1`). The Control Hub
projects its persisted state; it does not infer or change a transition. The
two review checkpoints deliberately use matching labels: **`1 - REVIEW`** is
the plan/activation decision and **`2 - REVIEW`** is the BCR/operator decision.

`Set-ProposalStore` also projects changed lifecycle states into the owning
bundle's `Specification.md` YAML header using `ProposalSpecificationState.psm1`.
Only `Status`, `Plan-State`, and `Progress-State` are replaced; the contract
body and unrelated metadata remain unchanged. Deferred batch transitions are
mirrored when the batch is persisted. New suggested bundles initialize their
own headers, and legacy records without bundles remain supported. Unchanged
states do not trigger historical-document reconciliation.

All affected headers are validated before writes. The ledger is staged beside
its destination and replaced only after specification writes succeed. A failed
write leaves the previous ledger intact and restores written specifications;
rollback errors are reported explicitly. This is failure recovery, not a
cross-file crash-atomic transaction.

```mermaid
stateDiagram-v2
  [*] --> suggested: create / propose
  suggested --> in_progress: do / proceed\n1 - REVIEW accepted
  in_progress --> verified: verify
  verified --> in_review: bcr\n2 - REVIEW opened
  in_review --> completed: complete\n2 - REVIEW accepted
  completed --> pushed: push

  suggested --> held: hold
  in_progress --> held: hold
  verified --> held: hold
  in_review --> held: hold
  completed --> held: hold
  held --> suggested: continue
  held --> in_progress: continue
  held --> verified: continue
  held --> in_review: continue
  held --> completed: continue
  in_review --> rejected: reject
  suggested --> withdrawn: withdraw
  in_progress --> withdrawn: withdraw
  held --> withdrawn: withdraw
  suggested --> superseded: supersede
  in_progress --> superseded: supersede
  verified --> superseded: supersede
  completed --> suggested: reinstate
  completed --> in_progress: reinstate -Changes
  pushed --> suggested: reinstate
  pushed --> in_progress: reinstate -Changes
```

The diagram follows the generated lifecycle tables (CRP-398; `tools/lcm_lifecycle_tables.py --action export` shows
them): held resumes with `continue` (aliases `reopen`, `resume`) to its recorded state; `withdrawn`, `rejected` and
`superseded` are terminal (BUG-364); the backward steps (`reset`, `reopen` from `verified` / `in_review`) are omitted
for readability.

| Persisted state | Hub label | External action(s) | Internal transition checks |
|---|---|---|---|
| `suggested` | `1 - REVIEW` | `do` / `proceed`, `hold`, `withdraw`, `supersede` | CDR permits only an explicit transition to `in_progress`. |
| `in_progress` | In Progress | `verify`, `hold`, `reset`, `withdraw`, `supersede` | Verification evidence must exist before `verified`. |
| `verified` | Verified | `bcr`, `reopen`, `hold`, `supersede` | BCR resolves the exact CRP/COH and records the review identity. |
| `in_review` | `2 - REVIEW` | `complete`, `commit`, `reject`, `reopen`, `hold` | Completion requires no blocking `COH-<parent> — 1 - REVIEW (<repository>)` component; the disposition is recorded by the completion itself. |
| `completed` | Completed | `push`, `hold`, `reinstate` | Commit/review gate evidence remains authoritative before publication. |
| `pushed` | Published | `view`, `reinstate` | Terminal publication state; no forward transition exists. |
| `held`, `withdrawn`, `rejected`, `superseded` | Held / terminal disposition | `held`: `continue` (aliases `reopen`, `resume`), `edit`, `withdraw`; terminal states: `view` (`rejected` also `create-linked-bug`) | The transition matrix rejects every omitted edge. |

In the Work Queue, **Status** owns the review/disposition indicator and its
color: both CDR and AR review work display **`REVIEW`** with the review
badge. **Plan State** identifies only the numbered lifecycle gate:
**`1 - REVIEW`** or **`2 - REVIEW`**. It must not repeat a BCR mechanism,
“pending” wording, or any review disposition.

An open cross-repository review is projected as a synthetic `COH-<parent-id>`
work item. It is presented as **`COH-<parent-id> — 1 - REVIEW
(<repository>)`** and has priority over its parent’s `2 - REVIEW`. A `do` or
`proceed` request for that parent redirects to the synthetic `COH` and opens
its required BCR; it never changes the parent state or accepts review evidence.
After the `COH` review is accepted, **Complete** returns to the parent.

If no lower-priority blocking `COH` exists, a `do`/`DOIT` request at
`2 - REVIEW` returns a decision report rather than regressing status: choose
**Complete** after BCR disposition is confirmed, or choose **Reopen** only for
further implementation. `DOIT` never selects either decision automatically.
For a selected CRP at `Verified`, `DOIT` routes `do` / `proceed` to the required
`bcr` action, opening `2 - REVIEW` without changing or accepting its disposition.

The following switches are **checks only**. They are intentionally absent from
the diagram because none changes a state by itself.

| Internal check/switch | Effect | Gate boundary |
|---|---|---|
| Workspace `flow_mode = doit` / `always_proceed = true` | Continues eligible planned work automatically. | May cross CDR; never accepts or bypasses AR. |
| `MinimalTests` / testing mode | Selects the permitted validation depth and records that scope. | Does not waive verification, BCR, or disposition checks. |
| `Force` / IMMEDIATELY | Implicit acceptance: completion without a Beyond Compare review (CRP-454). | Does not waive readiness, documentation, evidence or obligation checks. |
| `bcr_disposition` | Records the operator review result. | Recorded on `in_review → completed` when the completion is an operator acceptance; a bypass is recorded as such. |
| Cross-repository obligation ledger | Tracks review required in another repository. | Blocks `in_review → completed` until every obligation is completed. |

ShowCM renders all switches as individual colored **Workspace** buttons beside
**Work Queue**, never as lifecycle-menu actions. Governance, Testing, Review
Granularity, Analysis Mode, Flow (`DOIT`), and test depth are global settings;
neither a CRP nor a COH owns a switch.

#### Unresolved Design Questions

1. Confirm the exact persisted JSON names and required/optional metadata for
   future rich history events while preserving legacy records unchanged.
2. Define the authoritative baseline-document absorption receipt and retention
   location after push.
3. Define cohort coordination bundle schema, member ordering, and partial
   reopen behavior.
4. Define how `ShowCM` renders repository/cohort/complete forms when a request
   intentionally has no single CRP identity.

### 4.2 Cohort Control-Hub Contract (CRP-259)

The following is the implementation contract for the cohort controls; the Hub changes cohorts through typed
Status Control requests (CRP-266).

A cohort created while another is open is `paused`; when the open cohort is completed, closed or held, the oldest paused cohort opens by itself (BUG-471). `held` is the operator's own decision and is never opened automatically.

⚠ **REVIEW** Current behaviour, under review (BUG-471): reopening is refused while a cohort is open, it does not close that one.
 A cohort
record must persist an Item target of kind `COH`, `coh_id` in the form
`COH-<prime>`, exactly one `head_id`, zero or more additional `member_ids`, an
`open`/`closed` status, and append-only lifecycle, synchronization, BCR, and
member-disposition evidence. The corresponding CRP/BUG target uses kind
`CRP`; it must not be coerced into a COH.

Target resolution occurs before an action is enabled or dispatched. Row actions
operate on their own explicit Item target: CRP rows act on that CRP, and COH
rows act on that COH. No backend handler may use a repository, selection cache,
or active-cohort fallback. The sole convenience rule is unqualified
add-member: it resolves to the sole open COH only when exactly one exists.

The future mutation boundary must construct and validate a complete prospective
ledger change before writing it. It must reject duplicate or missing members,
an absent/non-member/non-unique head, an invalid status transition, ambiguous
target resolution, and a second open cohort. Opening a closed cohort performs
close-current/open-selected in one transaction. Failed validation, write, gate
sync, BCR launch, or disposition recording leaves no partial cohort, member,
or lifecycle update.

For a COH AR request, the dispatcher first evaluates every member's
required gate and evidence. It either records an all-member aligned/no-op
result or returns the specific failing member without launching BCR. Only an
aligned cohort can create one BCR session/receipt for the cohort, and that
receipt contains the exact COH target and a disposition for every member.
Result UI and the activity/audit record must show target resolution, member
dispositions, synchronization checks/result, BCR identity/disposition, and
refusal details. CDR planning actions and AR BCR actions remain
separate; `DOIT` may automate flow to, but never through, the latter.

### Inventory Manifest Schema (`data/inventory.json`)
```json
{
  "$schema": "https://json-schema.org/draft/2020-12/schema",
  "title": "LCM Workspace Inventory",
  "generated_at": "2026-10-13 18:24:12",
  "workspace_ai_baseline": "10.0.0",
  "repositories": [
    {
      "RepositoryName": "LCM_Inventory",
      "Path": "LCM_Inventory",
      "Classification": "governed",
      "GitStatus": "Git",
      "Branch": "main",
      "HeadCommit": "3d3c128",
      "DirtyState": "clean",
      "AheadBehind": "synced",
      "HasUnpushed": false,
      "LCMStatus": "governed",
      "AbsorbedLCMVersion": "10.0.0",
      "CurrentLCMVersion": "10.0.0",
      "ElevationRequired": false,
      "MinimumPrivilege": "User",
      "JunctionsHealthy": true
    }
  ]
}
```

<!-- FixDocumentation: CRP-196 Implementation -->
### 3.1 Documentation Reconciliation Tool

| Tool Script | Role & Function | Key Parameters |
|:---|:---|:---|
| **`Fix-Documentation.ps1`** | Reconciles explicit, repository-qualified CRP/BUG payloads into tripartite documents. | `<CRP/BUG scope>`, `-Apply`, `-OpenReview`, `-Trace` |
<!-- /FixDocumentation -->

## Resume Host (CRP-451, RULE-LCM-030 (7))

- `tools/lcm_resume_host.py get | check [host] | set [host]` owns section 1 `Resume Host` of `ACTIVE_SESSION.md`
  (hosts `claude`, `copilot`, `antigravity`; an omitted host is Claude Code when `CLAUDECODE` is set). `check` exits 4
  when another host is recorded; `set` is both the record and the explicit switch, and warns when the block of the
  host left behind is still `Active`. Tests: `tests/test_lcm_resume_host.py`.
- `Invoke-LCM_GoodMorning.ps1` 10.8.11: with `-AiHost` or in Claude Code it runs `check` before any change and exits
  with its code; `-Force` does not override. A run without a host (operator shell) is not checked.
- `Invoke-LCM_GoodNight.ps1` 11.0.1: with `-AiHost` or in Claude Code it runs `set` after Save All; without one the
  record of the last host close stays. A host close records itself with `set`.
- Host switch: Claude Code skill `switch-host`; other hosts run `set <host>` on operator instruction.

## LCM version lines of the session files (BUG-526)

`tools/lcm_version_lines.py [--apply] [--root <git root>]` compares the statements of the current LCM version in
`ACTIVE_SESSION.md` (section 1) and `ACTIVE_CONTEXT.md` (framework line, diagram label, LCM_AI bullet) with
`LCM_AI/.agents/version.json`; dated history is not matched. Exit 0 consistent or corrected, 1 stale without
`--apply`, 2 input missing. `Invoke-LCM_GoodNight.ps1` runs it with `--apply` after Save All (a dry run only checks);
a failure is reported and never stops GoodNight. Tests: `tests/test_lcm_version_lines.py`.

## Help without arguments (CRP-524)

`tools/Invoke-LcmProtocol.ps1` and `tools/Remove-LcmShortName.ps1` declare no mandatory parameter: `-h` works alone,
and the missing argument is reported after the help check. The same holds for `tools/Fix-Documentation.ps1`.
`tools/Invoke-MacriumBcrReview.ps1` takes the repository name of the git root as the workspace root.

## Tool Explorer actions (CRP-529)

The DO daemon routes `/add_explorer_option`, `/delete_short_name`, `/query_cleanup`, `/cleanup`, `/archive` and
`/rename` run `tools/lcm_tool_actions.py` with the explorer token. Catalog changes go into
`config/tool_catalog_overrides.json` (added options: `config/tool_explorer_added_options.json`), then the catalog
build runs. Cleanup deletes only `<tool>-*` files. Archive moves the script to `data/retired_tools/<tool>/`.
Rename and Archive change nothing while repository files, scheduled tasks, URL handlers or FileMenu commands name the
script: a review table is written to `data/tool_actions/`, stepped through with `lcm_review_table.py --file` and
carried out by `lcm_tool_actions.py apply --table <table> [--yes]`; `force` proceeds and leaves the references.
Tests: `tests/test_lcm_tool_actions.py`, `src/do/page_routes_test.go`.

## Review table page: legend and colors (CRP-537)

`assets/lcm-review-table.html` takes its palette from `StandardTableDisplay.css` (slate header, gold border), lists the
choice letters of the table in the header and scrolls its table below the fixed header. Show offers all (default), open,
unfinished work, undecided and all (meanings of ShowCM); the State and Decision headings filter too; the repositories
of an item come from the ledger and its specification (`lcm_review_page.repositories`).

## Review table page: Implement (CRP-537)

`review_implement` carries out the shown rows with a D or X decision that is not done: X rows without an item are
marked done, X items go to `/review/act` as one list (DO 11.5.0), D rows become one request for the listening AI.
Implement is green while anything is outstanding; the table closes itself when nothing is left, else all rows show.

P, H and B are kept in a table column `Line`, apart from the decision. P lines of completed items are published by Implement: the repositories of those items go to `/review/act` (DO 11.6.0).

### States of a review table line (CRP-537)

```mermaid
stateDiagram-v2
  state "Decision" as d {
    [*] --> undecided
    undecided --> K
    undecided --> D
    undecided --> X
    D --> done: item completed
    X --> done: item withdrawn
  }
  state "P mark" as p {
    [*] --> off
    off --> P: P, or Publish when no line has P
    P --> off: P, or Publish when a line has P
    P --> published: Implement, item completed
  }
  state "H and B marks, each" as hb {
    [*] --> clear
    clear --> set: H or B (B also Bypass all)
    set --> clear: same letter, Reset, or the hidden count (H)
  }
```

A decision can be changed until it is done. Implement skips lines marked B or H (a hidden line is not shown); Close waits for every line that is not
bypassed to be decided and done. The header shows "Listen: off" while no AI host waits (`lcm_review_wait.py`, started
at GoodMorning and again after every request).

A row whose open item has its own review table says how many rows are decided and links to it; a row's latest
request reads waiting, taken or answered.

A letter that means "look closer" in its table asks the listening AI at once (request `look`); the answer shows on
the row.

Documents opens the files in the preview window and raises it through the daemon's `/foreground` (`raise_window`),
because the data service runs in the background. Reset also sets Show to all and clears the heading and text filters. Opened by its route, the page compares the daemon's
`lcm-presentation-revision` every 5 s and reloads itself when its file changed, keeping Show and the filters.

## Session ticket (CRP-540)

`POST /review/ticket {start|end|status}` (`src/do/review_ticket.go`): start asks by dialog and Windows prompt; the
ticket lives at most 12 h (wall clock, so time asleep counts) in daemon memory; a daemon restart ends it, and so does
a lock of the session (`session_lock.go`), so that every sign-in starts without one. Asked by an agent it is bound to that agent
process and covers it and the page; asked from the page it covers the page's clicks only. `Request-LcmTicket`
(`LcmOperatorConfirm.psm1`) asks from a chat; every use is logged.

## Open points as rows (CRP-536)

`tools/lcm_open_rows.py --item <CRP>...` is called by `Complete-Review.ps1` after the closing record: each part of the
Walkthrough's `Open points:` becomes an undecided row, with the item in column `From`, of the review table marked`Running table: yes` that is not closed. Tests: `tests/test_lcm_open_rows.py`.

## Operator confirmation for AI callers (CRP-535)

`modules/LcmOperatorConfirm.psm1` is called by `Complete-Review.ps1` and `Invoke-LCM_Push.ps1` on the live tree; it asks`POST /review/confirm` of the daemon, which allows a caller without an AI agent on its chain and else asks by dialog and
Windows prompt. Programs that write the ledger or run git themselves are not stopped. The review table page is the
registered display `review_table` (route `/review_table?item=<CRP>`, CRP-534).

## Window placement: activate (CRP-533)

`tools/Set-LcmWindowZone.py --activate` brings the placed window to the front through the daemon's `/foreground` with the
daemon key; a failure is reported and the placement stays. Tests: `tests/test_set_lcm_window_zone.py`.

## Review table display, prototype (CRP-532)

`assets/lcm-review-table.html?item=<CRP>` shows the review table of an item (data view `review_table`, actions
`review_mark`, `review_documents`, `review_do`, `review_close` on `/control/execute`; `tools/lcm_review_page.py`).
The Markdown table stays the only record. "Do" writes a request to `data/review_requests/`, taken by
`tools/lcm_review_wait.py`, which the AI host runs as a background command; without it the page refuses "do". The AI
answers with a `<id>.result` file. Accept, Delete (withdraw) and Publish go to `POST /review/act` of the daemon (`src/do/review_consent.go`), which asks with the consent dialog and the Windows prompt and then runs the lifecycle tool; no AI is involved. Tests: `tests/test_lcm_review_page.py`.

## Common Next Step (CRP-385)

`Invoke-LCM_GoodNight.ps1 -NextStep <text> -NextTicket <id>` writes section 1 `Next Step` of `ACTIVE_SESSION.md`
(the ticket must be open); without them the line stays. `Invoke-LCM_GoodMorning.ps1` reports it;
`LcmSessionStateAtoms.psm1` flags a host block with its own. Tests: `tests/LcmSessionStateAtoms.Tests.ps1`.

## One name per action (CRP-531, RULE-LCM-038)

`tools/Invoke-ProposalAction.ps1` refuses removed words (`continue`, `accept`, `completed`, `commit`, `push`,
`advance`, spelling variants, `-Force`) with the name to use, takes `publish` and `resume`, and refuses `reopen` on a
held item. `Complete-Review.ps1` has `-Immediately` only. `lcm_status_control.py` and `CM_CONTROL_HUB.html` use the
same names. `Invoke-LCM_GoodNight.ps1 -Push` runs `git push` (hooks run) for each repository ahead of its upstream.

## Immediately (CRP-454)

`Invoke-ProposalAction.ps1 -Immediately` and `Complete-Review.ps1 -Immediately` carry the operator instruction `immediately` (RULE-REV-001): implicit acceptance, no Beyond Compare review. The open-items, documentation and lifecycle checks are never skipped, and completion refuses while an Implementation Plan or Walkthrough is still the scaffold placeholder. `COH-<prime>` completes every member of the open cohort through the items path; a single member of a cohort is only recorded as accepted (`bcr_bypass_authorized`) and completes with the cohort. The Control Hub offers one Immediately item action and shows a recorded `IMMEDIATELY` badge (`bcr_bypass_authorized`, time and user; cohort id from `bcr_scope`) on the item and its cohort card.

## Sandbox tool (CRP-253)

`tools/lcm_sandbox.py new [-getBaseline <date|drive:>] | init | relocate | saved | status | deinit | transfer | pull --mode merge|replace`. `init` accepts `<drive>:\Git_Repositories` on any drive but the live and system drives (not the transfer folder), so a saved copy of a sandbox works too; `relocate` moves it to a new drive letter. It commits the image state, rewrites the root variable, ports, key file name and drive in the listed text files (not `data/` or `logs/`), stubs the publishing and registering tools, adds an AI hook against `D:`, rebuilds `do.exe`, commits the safeguards and removes the remotes. `transfer` copies the tree without links to `J:\Git_Repositories`; `pull` reverses the rewrite and merges or replaces, leaving the result uncommitted. A drive with a sandbox state file is excluded from the BCR baseline discovery and refused by the dismount tool (`Test-LcmSandboxDrive`). Tests: `tests/test_lcm_sandbox.py`, `tests/LcmSandboxDrive.Tests.ps1`. Live-side `review --root <sandbox>` exports the state after `init` into the sandbox scratch and creates or repoints the Beyond Compare sessions `_Sandbox` (that state against the sandbox) and `_Sandbox_Live` (live against the sandbox), copied from `_LCM`, which it does not change. The DO daemon starts children of an elevated process with the explorer token and of a non-elevated process with its own token (`ownTokenElevated`, doubt counts as elevated); a daemon that is not elevated refuses `-elevated`. `DoT/do.exe` is left out of `transfer` and `pull`. One `do.exe` serves live and sandbox: `src/do/sandbox.go` (never rewritten) takes port, key file and root from whether the tree of the binary holds `sandbox-state.json`. Init and relocate also rewrite the sandbox's `tools.db`.

**System tools (CRP-477).** Non-portable software does not run complete from a mounted image, so `D:\Tools` is not rewritten: the sandbox uses it, `init` builds `do.exe` with its Go, and the hook lets the sandbox AI name it (not with `..` behind it). `init` records its progress and finishes a stopped run; the state file is excluded from git. `sandbox.cmd` starts VS Code with its own user data folder `LCM_Inventory/scratch/vscode-data`, a copy of the live profile with Settings Sync off and default approvals; it holds sign-ins and `transfer` leaves it out. VS Code keeps workspace trust in a store shared by all instances, so the launcher also passes `--shared-data-dir` (`LCM_Inventory/scratch/vscode-shared`), a copy that trusts the sandbox folders only. A sandbox GoodMorning announces the sandbox and starts no logon task. `init` and the launcher set `CLAUDE_CODE_TMPDIR` into the sandbox, and `lcm_rule_drift.py` reads rewritten rule text as live text there. State 2026-12-28: 20 unit tests pass; `init` ran once on a real image with the CRP-253 script, finished by hand; the CRP-477 changes have not run on a real image; `transfer`, `pull` and `relocate` have not run on a real drive.

## GoodNight checkpoint commit (BUG-478)

`tools/Invoke-LCM_GoodNight.ps1` commits the root repository last, so that it records the commits of nested repositories, and skips a repository where `git add -A` stages nothing.

## Completion without committable changes (BUG-455)

`tools/Complete-Review.ps1` counts the origin repository of an item as changed only when `Get-LcmCommitPathSet` returns committable paths, as for the governed repositories. Excluded files alone leave a lifecycle-only completion. Test: `tests/ProposalCompletion.Tests.ps1`.

## Data design display (CRP-411)

`tools/Show-DataDesign.py` (ShowDataDesign, display `data_design`, routes `/data_design`) writes `data/artifacts/SHOW_DATA_DESIGN.html`: one section per subsystem (`<Name>_Inventory` other than `LCM_Inventory` counts to `<Name>`), parameters `?subsystem=<name>` (without it all subsystems) and `?view=tables` or `?view=docs` (without it both).

- **Schema tree:** per database (`data/**/*.db`, read-only, as of generation) the tables drill down along the declared foreign keys: table (row and column count), column definitions (name, type, key, required, references, description), sub-tables. A table with several parents is shown once and then named "see above"; tables without relations are grouped. Row values are not shown.
- **Relations of tools.db:** `TOOL_FOREIGN_KEYS` in `tools/sync_tool_catalog_db.py`; a table without them is rebuilt once with its rows, indexes and counters (backup in `scratch/db-backups/`). They are not enforced. An archived atom may reference a tool row that no longer exists.
- **Descriptions:** `tools/lcm_schema_descriptions.py` copies them from `*/docs/DataDesign*.md` into `tools.db` table `schema_descriptions` at every store write; a column without a description in the documents stays empty.
- **Documents:** the `DataDesign*.md` of the subsystem follow below the tree.
- **ShowHome numbers:** a display is numbered `<group>-<position>` (columns `group_no`, `position` of `standard_displays`, assigned once from `NUMBERS` in `tools/lcm_display_registry.py`, not reused): home 0-0, LCM_Inventory 1, LCM_Supervision 2, HaSSD06 3. Each group ends with a "Data design" row numbered `<group>-0` with the call-ups "Tables" and "Documents". ShowHome has its own Refresh button. `significance` stays as a column but is no longer shown.

Test: `tests/test_show_data_design.py`.

---

## Further Code Units (CRP-424)

> ⚠ **REVIEW:** entries of this section were taken from file headers, file names and code tables and were not compared with what the code does. Rows marked ⚠ are doubtful: no caller found, no or a cut description, a retired name, or a route that only answers "not implemented".

Units the sections above did not name; purpose as their file header states it, referencing files found by name.

| Unit | Purpose (from the file header) | Referenced by |
|:---|:---|:---|
| `modules/FailureModeAnalysis.psm1` | Evidence selection and Markdown rendering for session failure analysis. | `Invoke-FailureModeAnalysis.ps1`, `lcm_lifecycle_tables.py` |
| ⚠ `modules/InboxWatcher.psm1` | Implements two-phase acknowledgement protocol (CRP-263) for LCM inbox: Phase 1 immediate receipt ACK upon discovery/acceptance; Phase 2 terminal outcome ACK (success with proposal ID or failure wit... | `Process-LcmInbox.ps1`, `Sync-GeminiInbox.ps1` |
| `modules/RepositoryIndexManager.psm1` | Discovers workspace repositories and applies an optional user metadata overlay. | `Show-Repos.ps1` |
| `src/do/types.go` | Data transfer objects and request/response models for LCM DO. | `ConvertTo-LcmTranscript.ps1`, `Copy-JunctionsOnly.psm1`, `EditSecurity.py` |
| `tools/APPLY.ps1` | Run native LCM_AI fix descriptor validation from PowerShell 7. | `Invoke-LCM_Maintenance.ps1`, `LoadAtoms.ps1`, `LoadFixes.ps1` |
| ⚠ `tools/Absorb-LcmContextRemark.ps1` | Absorbs an operator remark from ACTIVE_CONTEXT.md into a target CRP specification, performing contradiction checks and uncluttering the source (RULE-LCM-031). | no code caller found |
| `tools/Advance-Governance.ps1` | Validate native LCM_AI governance readiness and log separation without staging or committing changes. | `Generate-Log.ps1`, `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Archive-Clean.ps1` | Purges conversations from the Antigravity archive that are older than a specified duration threshold. | no code caller found |
| ⚠ `tools/Archive-Conversations.ps1` | Archives older Antigravity conversations while preserving the newest N active. | no code caller found |
| `tools/Archive-LcmDaemonLogs.ps1` | Archives active LCM Desktop Daemon logs without modifying their sources. | `Invoke-LCM_GoodNight.ps1` |
| `tools/AuthorizeMasterUser.ps1` | Root workspace wrapper for AuthorizeMasterUser Quad-Principal security engine. | `@Repair_Diagnose-OneDriveSync.ps1`, `@Repair_Test-OneDriveSync.ps1`, `LCM_CM.psm1` |
| ⚠ `tools/Disable-WakeDevices.ps1` | Disables Wake-on-LAN and Mouse wake triggers in Windows. | no code caller found |
| ⚠ `tools/Export-LcmKnowledgeBase.ps1` | [DEPRECATED / ARCHIVED] Forwarding stub for Sync-LCMResearchSnapshot.ps1. | no code caller found |
| `tools/Find-ChangeRequest.ps1` | Queries and displays Change Requests from the central CM index and link-mirrored proposals. | `ChangeRequestManager.psm1` |
| ⚠ `tools/Format-LcmMarkdownDiagrams.ps1` | Formats, audits, and converts diagrammatic structures in Markdown and CM documents into Mermaid diagrams. | no code caller found |
| `tools/Generate-Log.ps1` | Generate native LCM_AI step and permanent governance logs. | `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Get-GeminiInboxStatus.ps1` | Queries the LCM inbox two-phase acknowledgement back-channel for Gemini Cloud. | no code caller found |
| `tools/Get-LCM_Repositories.ps1` | Discover sibling Git repositories read-only for LCM_AI stabilization checks. | `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Get-LcmTablePrintAtom.ps1` | Retrieves the canonical LCM Table Print & PDF Export Atom (LcmTablePrintAtom) for HTML table displays. | no code caller found |
| `tools/Get-RealRepoActionPlan.ps1` | Build a read-only intended-action preview for a selected real-repository dry-run target. | `Invoke-RealRepoDryRun.ps1`, `Test-LCM_Readiness.ps1` |
| `tools/Get-RealRepoTargetProfile.ps1` | Build a read-only profile of the selected real-repository dry-run target. | `Get-RealRepoActionPlan.ps1`, `Invoke-RealRepoDryRun.ps1`, `Test-LCM_Readiness.ps1` |
| `tools/Get-RealRepoTestPlan.ps1` | Read LCM_AI real-repository test plan state without changing it. | `Test-LCM_Readiness.ps1` |
| `tools/Get-SystemPortInventory.ps1` | Audits, lists, and maps all active listening network ports and owning processes on this host. | `Show-LastLog.ps1` |
| `tools/Initialize-RealRepoMethodInstance.ps1` | Create a target-local Docs/Methods method instance for a selected real repository. | `LCM_QualityGates.psm1`, `Test-LCM_Readiness.ps1` |
| ⚠ `tools/Invoke-CallerIntentReconciliation.ps1` | Generates immutable caller-intent reconciliation evidence for CON-001-L01. | no code caller found |
| `tools/Invoke-ElevatedTest.ps1` | Runs Pester test suites with automatic Administrator elevation handoff and structured JSON evidence generation. | `Invoke-MacriumDailyBcrBaseline.ps1`, `RepoQualityGates.psm1`, `Test-RepoReadiness.ps1` |
| `tools/Invoke-FailureModeAnalysis.ps1` | Generates a timestamped session error catalog with lifecycle and action diagnostics. | `ConvertTo-LcmTranscript.ps1`, `FailureModeAnalysis.psm1` |
| ⚠ `tools/Invoke-LcmDecisionGate.ps1` | Orchestrator façade for the Multi-Stage System-1 Decision Cascade. | no code caller found |
| ⚠ `tools/Invoke-LcmPathMigration.ps1` | Mass-replaces retired '.lcm' folder paths using config\lcm-path-map.json. | no code caller found |
| `tools/Invoke-LcmProtocol.ps1` | Protocol handler for lcm:// URI execution from web browsers. | `Show-LastLog.ps1`, `Show-ToolsExplorer.ps1` |
| `tools/Invoke-LcmStageTwoFallback.ps1` | System-2 fallback adapter invoking existing LCM readiness validation (Stage 2). | `Invoke-LcmDecisionGate.ps1` |
| `tools/Invoke-LcmSystemOneClient.ps1` | System-1 decider client (/v1/systemone) for rapid heuristic evaluation (Stage 1). | `Invoke-LcmDecisionGate.ps1` |
| `tools/Invoke-RealRepoDryRun.ps1` | Report LCM_AI real-repository dry-run readiness without writing to any target repository. | `Test-LCM_Readiness.ps1` |
| `tools/Invoke-ReasoningAnalysis.ps1` | Generates an evidence-based execution trace from a conversation transcript. | `Invoke-CopilotReasoningAnalysis.ps1`, `Invoke-ReasoningAnalysisAuto.ps1` |
| ⚠ `tools/Link-LcmLearnedAdvice.ps1` | Links learned advice to a CRP as recognized, and safely purges it only when test harness guarantees satisfaction (RULE-LCM-031). | no code caller found |
| ⚠ `tools/LoadAtoms.ps1` | Load atom files for LCM_AI fix-module execution. | no code caller found |
| `tools/LoadFixes.ps1` | Load fix-module descriptors for LCM_AI fix-module execution. | `APPLY.ps1` |
| ⚠ `tools/LoadMethods.ps1` | Load method script metadata for LCM_AI fix-module execution. | no code caller found |
| `tools/LoadRules.ps1` | Load LCM_AI rule files for native governance validation. | `ValidateRules.ps1` |
| ⚠ `tools/New-RepositoryDocumentation.ps1` | Scaffolds standard tripartite specifications and installation runbooks for a repository. | no code caller found |
| ⚠ `tools/Process-LcmInbox.ps1` | Processes pending LCM inbox items with a two-phase acknowledgement protocol. | no code caller found |
| ⚠ `tools/Register-LcmDesktopDaemon.ps1` | Registers, manages, and automates the LCM Desktop REST Daemon for auto-start at user logon. | `Invoke-LcmAction.ps1`, `LcmDoClient.psm1`, `Show-LastLog.ps1` |
| ⚠ `tools/Remove-LcmShortName.ps1` | Safely deletes a duplicate short-name trampoline (.cmd) while preserving the underlying script. | no code caller found |
| ⚠ `tools/Repair-VolumeAcl.ps1` | Recursively applies the Quad-Principal AuthorizeMasterUser ACL standard across non-OS data volumes. | no code caller found |
| `tools/Restore-SystemSettings.ps1` | Restores system background services while permanently enforcing all verified Anti-Flicker Invariants. | `Start-RemoteBridge.ps1` |
| ⚠ `tools/Safe-Copy.ps1` | Recursively copies files with robust path handling, folder exclusions, and execution logging. | no code caller found |
| `tools/Save-AllSessionMemory.ps1` | "Save all": writes the session memory files and nothing else (no commit, no push). | `Invoke-LCM_GoodMorning.ps1`, `Invoke-LCM_GoodNight.ps1` |
| ⚠ `tools/Save-LCMRules.ps1` | Direct alias for Export-LCMRules.ps1. | no code caller found |
| `tools/Search-Everything.ps1` | Instantaneous LCM file and content search powered by Everything 1.5a HTTP REST API & CLI. | `LcmAhkAtoms.psm1`, `Show-LastLog.ps1` |
| ⚠ `tools/Set-LcmActionProgress.ps1` | Updates and queries the live action progress indicator engine. | no code caller found |
| `tools/Set-LcmReliefMode.ps1` | Toggles or configures the development relief switches across the LCM workspace. | `LcmPushRequalification.psm1` |
| ⚠ `tools/Set-LcmWindowZone.py` | Window-placement atom (CRP-361 T6): places a visible top-level window in a named zone of its monitor's work area, e.g. | no code caller found |
| `tools/Set-RealRepoTestPlan.ps1` | Update the LCM_AI real-repository test plan without enabling writes. | `Test-LCM_Readiness.ps1` |
| `tools/Show-Actions.ps1` | Displays recent operational actions, tool executions, and step-by-step summaries in the terminal (KISS). | `FailureModeAnalysis.psm1`, `Invoke-FailureModeAnalysis.ps1` |
| `tools/Show-FailureAnalysis.ps1` | Serves a retained failure-analysis snapshot through the LCM desktop daemon. | `FailureAnalysisHtml.psm1`, `Invoke-FailureModeAnalysis.ps1`, `lcm_display_registry.py` |
| ⚠ `tools/Show-HaInventory.ps1` | Displays the interactive HTML dashboard for Home Assistant Subsystem Inventory. | no code caller found |
| `tools/Show-LCM_InventoryApp.ps1` | Generates and opens the modern interactive HTML explorer for LCM Workspace Inventory. | `LcmDisplayDependencies.psm1`, `Show-LcmActiveLauncher.ps1`, `lcm_display_registry.py` |
| ⚠ `tools/Show-LastLog.ps1` | Locates and opens the latest operational LCM command log and reveals its folder in File Explorer. | no code caller found |
| `tools/Show-LcmFailureDiagnostic.ps1` | Shows a structured lifecycle failure diagnostic without mutating state. | `Invoke-FailureModeAnalysis.ps1`, `Invoke-LcmDecisionGate.ps1` |
| ⚠ `tools/Show-Repos.ps1` | Displays Inventory-owned, read-only workspace repository facts. | no code caller found |
| ⚠ `tools/Show-SuperController.ps1` | Workspace AI Super-Controller - Unified Navigation Dispatcher for ToolsExplorer and ShowCM. | no code caller found |
| ⚠ `tools/Start-RemoteBridge.ps1` | Launches the Antigravity authenticated local remote bridge daemon with mobile QR pairing. | `Show-LastLog.ps1` |
| `tools/Sync-GeminiInbox.ps1` | Watches and ingests Google Gemini instructions and BUG reports from GDrive Inbox into the LCM Proposal Queue. | `Update-Gemini.ps1` |
| `tools/Test-LCM_Drift.ps1` | Evaluates workspace repositories for configuration drift (dirty copies, unpushed commits, outdated LCM). | `LCM_CM.psm1` |
| `tools/Test-LcmStrategyConsistency.ps1` | Validates referential integrity and consistency between Strategies and Proposals. | `sync_proposals_db.py` |
| ⚠ `tools/Validate-CopilotProfile.ps1` | Validate the active LCM_AI .copilot profile structure. | no code caller found |
| ⚠ `tools/ValidateRules.ps1` | Validate that loaded LCM_AI rule sets are present and non-empty. | no code caller found |
| ⚠ `tools/build_offline_docs.py` | Converts Markdown specifications and runbooks into standalone, beautifully styled HTML documents for offline travel reading. | no code caller found |

---

## DO Daemon Routes And Data Service Views (CRP-424)

> ⚠ **REVIEW:** entries of this section were taken from file headers, file names and code tables and were not compared with what the code does. Rows marked ⚠ are doubtful: no caller found, no or a cut description, a retired name, or a route that only answers "not implemented".

Read from `src/do/daemon.go` and `tools/lcm_data_service.py`. State-changing methods pass the caller guard
(`guardMutations`, `requireCaller`).

| Handler | Routes |
|:---|:---|
| `handleAbort` | `/abort`, `/abort_execution`, `/api/abort` |
| `handleAssets` | `/assets/` |
| `handleControlExecute` | `/control/execute` |
| `handleData` | `/data/` |
| `handleDisplayActivate` | `/displays/activate` |
| `handleDisplays` | `/displays/` |
| `handleElevationVerify` | `/api/elevation/verify`, `/elevation/verify` |
| `handleExecute` | `/action`, `/api/action`, `/api/execute`, `/execute` |
| `handleExtPoll` | `/ext/poll` |
| `handleExtStatus` | `/ext/status` |
| `handleForeground` | `/api/foreground`, `/foreground` |
| `handleGetLogs` | `/action_logs`, `/actions`, `/logs` |
| `handleHubRefresh` | `/api/hub-refresh`, `/hub-refresh` |
| `handleIntentCall` | `/intent_call` |
| `handleLog` | `/action_log`, `/log`, `/report_incident`, `/telemetry` |
| `handleOpen` | `/api/open`, `/open` |
| `handlePrint` | `/export_pdf`, `/print` |
| ⚠ `handleProposals` | `/api/proposals`, `/proposals`, `/proposals.json` |
| `handleQueryAllShortNames` | `/query_all_short_names`, `/short_names_map` |
| `handleSessionState` | `/api/session_state`, `/session_state` |
| `handleSetPriority` | `/api/priority`, `/api/set_priority`, `/priority`, `/set_priority` |
| `handleSnapshots` | `/failure-analysis/`, `/snapshots/` |
| `handleStatusOrPing` | `/`, `/api/ping`, `/api/status`, `/ping`, `/status` |
| `handleStop` | `/api/stop`, `/stop` |
| `handleSyncOverrides` | `/sync_json`, `/sync_overrides` |

| View | Kind | Content |
|:---|:---|:---|
| `proposals` | ledger | ledger document (proposals, cohorts, obligations, settings) |
| `documents` | documents | keys of the repository and proposal documents |
| `document` | document | one document by key (?key=) |
| `activity_log` | activity_log | CM activity log text |
| `review_receipts` | review_receipts | receipts of one item (?tag=&sha=&names=) |
| `user_tools` | sqlite | tools of the operator audience |
| `developer_tools` | sqlite | tools of the developer audience |
| `tool_intents_summary` | sqlite | tool intents with call statistics |
| `atoms` | atoms | atoms with owning tool, level, callers and conflicts (Show-Atoms) |
| `tool_catalog` | tool_catalog | Tool Explorer catalog: ordered tools with index, metrics, options |
| `intents` | intents | tool intents document with call statistics |
| `strategies` | strategies | strategies with their CRPs |
| `home` | home | rows and reports of the home page |
| `live_review` | live_review | latest live review run per item with its steps |
| `supervision` | supervision | supervision tasks with their derived state and the run history |
| `control_state` | control | lifecycle state and actions of a target (?target=), CRP-266 |
| `control_preview` | control | what an action would change (?target=&action=&revision=&value=), CRP-266 |

## Sandbox shutdown (CRP-481)

`tools/lcm_sandbox.py shutdown [drive]`, run on live: stops the sandbox daemon and data service, closes its IDE window, frees the sandbox drive (`Dismount-MacriumCurrentBaseline.ps1 -Sandbox -Force`; what exists only there is lost, so transfer and pull first), closes the selected Zen tabs on 127.0.0.1:8876 / 8877 and dismounts baselines older than the newest remaining one. A Zen tab that is not selected is only reported.

## Review window reuse (bcr)

`Invoke-MacriumDailyBcrBaseline.ps1` reuses its review window only when the `_LCM` tab really shows the mounted baseline tree and the live tree (`Get-LcmWindowFolderPaths`, `Test-LcmReviewFolders` in `modules/LcmMacriumAtoms.psm1`). Otherwise the old window is left open, marked stale in its title, and a new one is launched.


## DoT launchers (BUG-391)

`tools/Update-ToolCatalog.ps1` owns `DoT`. A launcher is generated from its catalog row by file type: `.ps1` through `pwsh`, `.py` through the registered Python, `.cmd` through `call`, `.reg` through `regedit`, `.lnk` through `start`; manual instructions (`.txt`) get none. Hand-written gateways (`do`, `run`, `ShowCrpDates`, `RenameProposal`, `do.exe`) are rows of type `Gateway`: kept, never regenerated. Every catalog update reports missing targets and unowned launchers (`modules/LcmDotIntegrity.psm1`).

### Shared logging, group one (CRP-487, 2026-12-30 19:46:40)

`Archive-Clean`, `Archive-Conversations`, `Complete-ToolDocumentation`, `Format-LcmMarkdownDiagrams` and `Remove-LcmShortName`
log through `LCM_Shared/Modules/Logging.psm1`; they have no log function of their own.

### Shared logging, remaining tools (CRP-487, 2026-12-30 19:59:51)

The other tools with a local log function log through `LCM_Shared/Modules/Logging.psm1` too. Left as they are, because
they are reports, records or console timing rather than this log format: `APPLY`, `Invoke-MacriumDailyBcrBaseline` and
`Invoke-MacriumMountWorker` (a log file per entry), `Show-FailureAnalysis` (JSON records), `Test-Guardrail`,
`Start-MacriumDailyBackup`, `Show-LcmControl`, and the ledger lines that push, GoodNight and the review tools append.

## Documentation gate for App folders (CRP-506, 2026-12-30 20:13:51)

`tools/lcm_doc_check.py gate` also reads the Constituent Manifest of every `docs/App#*/Implementation.md`: a changed listed
file needs a change below that folder (or the bundle statement), and a touched App's requirements must be in its
"Requirements and tests" table with existing tests. Apps kept as sections of the root documents are not covered.

## Show CRP in the preview window (CRP-435, 2026-12-30 20:25:11)

The Control Hub action "Show CRP" runs `SystemConfiguration/tools/Open-InIdePreview.ps1 -ByFolder` with the bundle
documents: one preview window per bundle folder. The "Edit in Notepad++" buttons are unchanged.

## Catalog scan of one General_Tools batch file (CRP-508, 2026-12-31 11:52:42)

`modules/LcmToolScanLocations.psm1` also lists `General_Tools/tools/CmdAdm.cmd`, so that it gets the launcher `cmdadm`.

## Launchers after the duplicate cleanup (CRP-508, 2026-12-31 14:06:21)

`modules/LcmToolScanLocations.psm1` also lists `DoShell.cmd`, `WakeUpLog.cmd`, `Get_Indexing_Status.vbs`, `elsewhere.cmd` and
`getPathAndOwner.cmd` of General_Tools and `VolumeInventory/src/Get-RecoveryVolume.ps1`; repository prefixes of seven launcher
names are gone (`config/tool_catalog_overrides.json`).

## Review table stepper (CRP-518, CRP-525)
See [App 3, Review Tables](App%233-ReviewTables/Implementation.md).
