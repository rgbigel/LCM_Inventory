# Rationale: ReviewCommitGovernancePolicy

Module: docs/Rules/ReviewCommitGovernancePolicy.md  
Purpose: Rationale, history and examples of ReviewCommitGovernancePolicy (non-normative; the normative text is `.agents/rules/ReviewCommitGovernancePolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/ReviewCommitGovernancePolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/ReviewCommitGovernancePolicy.md`, the rule file decides.

---

---
name: ReviewCommitGovernancePolicy
description: Authoritative governance policy for Review-Gated Commits, Completion with Edits, and Forced Commit Overrides.
globs: "*"
---
# File: ReviewCommitGovernancePolicy.md

Module: ReviewCommitGovernancePolicy  
Purpose: Defines mandatory review-gated commit rules, review disposition handling, authorized bypass exceptions, audit logging, and single-session link reviews with relative workspace links.  
Path: .agents/rules/ReviewCommitGovernancePolicy.md  
Authors: Rolf, LCM_AI Governance, Claude  
Version: 10.8.9  
Content-Since: 10.8.9  
Status: Authoritative Policy  
Date: 2026-12-20 15:23:34

---

## 1. Governance Rules

### RULE-REV-001: Mandatory Review-Gated Commits & Gate 2 Non-Circumvention Invariant
1. **Mandatory Visual Review Gate (Gate 2)**: Every review-acceptance commit (`COMPLETE` / `Submit-ReviewResult.ps1`) of source code, configuration, tools, modules, or structural assets (`*.ps1`, `*.psm1`, `.vscode/settings.json`, `LCM_Inventory/*`, `docs/*`) in any LCM-governed repository requires a prior validated review disposition (`completed` or `completed_with_edits`) produced via the formal Beyond Compare 5 visual review gate (`BCR.cmd` / `Invoke-MacriumBcrReview.ps1`), with transparent link traversal via `FollowSymLinks` (`RULE-REV-008`). The gate may resolve an exact CRP/BUG, a repository, or a declared cohort; it must reject only unresolved or ambiguous scope.
2. **Strict Gate 2 Non-Circumvention Baseline**: Beyond Compare visual diff review is non-circumventable for code/tools/specs across all items by default. Even critical, urgent, or internally generated BUGs normally execute in `DOIT` mode (`always-proceed = $true`) without a Gate 1 planning pause, but halt at Gate 2 for operator review before reaching `completed`.
3. **Authorized Exceptions to Gating**:
   There are two (2) authorized exceptions to this rule:
   1. **Explicit Operator Directive (`IMMEDIATELY`, `FORCE`)**: The user can explicitly INSTRUCT (`IMMEDIATELY`, `FORCE`) to bypass review confirmation and advance directly into the Implementation Phase / review commit without confirming the visual review.
   2. **Critical Flow-Impeding BUG & Loop Breaker**: The system has detected a BUG that impedes the intended flow in a critical manner, especially when the task would lead to an unavoidable loop or recursion that the user cannot circumvent or fix. In this scenario, the system may proceed autonomously, engaging `-MinimalTests` to prevent cascading test recursions, but there `MUST BE NO MORE THAN TWO (2) ATTEMPTS` to resolve the issue before halting.
   - **Mandatory Audit Logging Invariant**: In either exception case, the fact, rationale, and specific trigger `MUST` be explicitly documented in the accompanying `BUG` or `CRP` proposal bundle and recorded in the Configuration Management ledger.
   - **Quality Gate, Syntax & Language Non-Bypass Invariant**: Taking an authorized exception to bypass manual visual review strictly waives only the interactive visual diff inspection step. It `MUST NEVER` bypass, waive, or relax syntax validation (PowerShell AST parser checks, Python compilation), language rules ([`LanguagePolicy.md`](LanguagePolicy.md) English invariant), or baseline repository readiness quality gates (`Test-RepoReadiness.ps1`). All modified files `MUST` compile cleanly with zero syntax errors and satisfy all language and formatting invariants prior to commit.
4. **Exemption Scope**: Generated artifacts, scratch content, data, logs, and routine test output
   defined in `RULE-EFF-001` are exempt from mandatory visual review gating. BCR may inspect
   them unfiltered on request and may emit helpful advisory findings, but those findings do not
   create a review gate.
5. **BCompare Materiality Authority**: Beyond Compare is the sole authority for whether a difference is material. The review launcher MUST enable its insignificant-difference controls. The left pane is a read-only baseline; the operator accepts or rejects the live right-pane worktree on review exit, and any live-pane edits are recorded as "accepted with changes". Raw-byte, Git-diff, line-ending, or whitespace comparisons MUST NOT create review candidates or obstruct review disposition.
6. **Non-Interactive / Headless Environment Fallback**: If Beyond Compare 5 or Session 1 interactive GUI execution is physically unavailable (e.g. running inside a headless CI/CD runner, container, or non-GUI remote SSH terminal), the agent `SHALL` present unified console diffs alongside the proposal's `Walkthrough.md` verification evidence for explicit terminal disposition before committing.
7. **Checkpoint Commits** (CRP-406 revision 1, operator 2026-12-15 00:00:00): A commit is a checkpoint of the disk state, not a review statement. A **checkpoint commit** (`Invoke-LCM_GoodNight.ps1`, the bookkeeping commit of `Invoke-LCM_Push.ps1`, administrative data per `RULE-EFF-002`) records the disk state of a repository so that nothing is forgotten; it needs no review disposition, makes no review statement, changes no lifecycle state and no version, and runs neither the review gate nor the version gate (declared to the hook by `LCM_COMMIT_KIND=checkpoint`; all other hook checks keep running, `--no-verify` is not used). Work that was unverified before a checkpoint commit stays unverified: review status lives in the ledger (`proposals.db`, review receipts), never in the commit history. Quality gates (syntax, readiness, tests) bind state transitions (`verified`, Gate 2, `COMPLETE`, `PUSH`), not checkpoint commits. Only the tools named here make checkpoint commits.

### RULE-REV-002: Completed with Edits Qualification
When a review outcome is recorded as `Completed with Edits` (or `Completed with Change`):
1. The modified codebase `MUST` execute and satisfy all repository quality gates (`Test-RepoReadiness.ps1`).
2. The modifications `MUST NOT` introduce rule violations, regression errors, or broken dependencies.
3. Upon satisfying all quality gates, the state `SHALL` be classified as fully `completed` and committed to Git.
4. When `-MinimalTests` is engaged under operator instruction or automated loop circumvention, the readiness gate executes fast-tier syntax and structure validation while bypassing heavy integration cascades; the resulting commit is recorded as `completed` with `"test_scope": "minimal"` per `RULE-LCM-023`.

### RULE-REV-003: Override & Force Authority for Rejected/Held States
If a review outcome is `rejected` or `held`:
1. Automated review-acceptance commit and push pipelines `MUST` halt immediately.
2. Committing or pushing changes in a rejected or deferred state `IS FORBIDDEN` unless explicitly commanded by the user with a forced override instruction (e.g., `-Force` parameter or unambiguous explicit override prompt). Checkpoint commits (`RULE-REV-001` item 7) stay allowed and leave the state `rejected` / `held` unchanged.

### RULE-REV-004: Precedence Over General Permission Rules
The review-gating rules (`RULE-REV-001` through `RULE-REV-003`) take strict precedence over any general "all commands are permitted" or automated background execution policies in effect across the workspace. The precedence governs review-acceptance commits; checkpoint commits (`RULE-REV-001` item 7) are not review actions.

### RULE-REV-005: Universal Audit & Change Request Traceability
Every review disposition (`completed`, `completed_with_edits`, `rejected`, `held`) `MUST` be recorded with an immutable timestamp, reviewer identity, repository HEAD SHA, and notes into:
1. `LCM_Inventory/logs/cm_activity.log` (Append-only CM audit ledger).
2. `LCM_Inventory/data/reviews/REVIEW-<Repo>-<Timestamp>.json` (Structured review evidence).
3. The active Change Request (CR) record in `LCM_Inventory/data/change_requests.json` and mirrored proposal Markdown files when modifying governed baselines.
4. The accepted Gate 0 Contract and the verification evidence for its exit criteria when the change is structural.

### RULE-REV-006: Mandatory Review Stop & Lifecycle Step Invariant
1. **Mandatory Review Stop**: Whenever an agent carries out a CRP or code modification reaching the visual review stage (Gate 2), the agent `MUST` launch `BCR.cmd` / `Invoke-MacriumBcrReview.ps1` and **immediately terminate the current response turn without making additional tool calls**.
2. **`Proceed` at Gate 2**: Upon operator submission of **`Proceed`** (or `Proceed <ID>`) after review inspection:
   - The proposal advances by exactly one status pulse: `in_review` $\rightarrow$ **`completed`**.
   - The local Git commit is created with the required SemVer increment per `RULE-REV-007`.
3. **`PUSH` (Publication Trigger)**:
   - `PUSH` is the only lifecycle command that may invoke a remote push.
   - It pushes only a fully preflighted cohort of `completed` proposals and `LCM_Inventory` in lockstep.
   - Uncommitted proposals remain strictly in their local state.
   - Enforces the Push Auto-Reset Invariant: both `LCM Mode` and `Testing Mode` unconditionally revert to `ON`.

### RULE-REV-007: Mandatory Automatic Semantic Version Increment per Change Invariant
1. **LCM Method Version Invariant** (CRP-405, operator 2026-12-13 00:00:00): The LCM method version is `M.m` (major.minor; authority `LCM_AI/.agents/version.json`, currently `10.8`); there are no sub-versions of the methodology. Every versioned component of the LCM core repositories (`LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Supervision_Inventory`, `LCM_Tools`: documents, rules, tools, modules, scripts, tests, configuration) `MUST` declare `M.m.p` with the current `M.m`; the patch digit `p` is the component's own and may differ between components. Version arithmetic:
   - **Major (`+1.0.0`)**: global platform transition governed by `RULE-DOC-005`; every component becomes `M+1.0.0` (e.g. `10.8.5` → `11.0.0`).
   - **Release (Minor `+0.1.0`)**: formal release boundary; every component becomes `M.m+1.0` - the release resets every patch digit to `0` (e.g. `10.8.7` → `10.9.0`).
   - **Commit (Patch `+0.0.1`)**: on the review-acceptance commit (`COMPLETE`), once per commit cycle, strictly for components that physically changed - tools included; unchanged components keep their patch digit; checkpoint commits (`RULE-REV-001` item 7) never increment. Individual changes never change `M.m`.
   - **Exempt (no version)**: scratch, administrative data (logs, ledgers and their projections, review receipts, `RULE-EFF-001` artifacts), temporary tests and prototypes, proposal bundles, templates (they carry the versions of scaffolded repositories), top-level format versions of configuration files (e.g. the VS Code tasks schema `2.0.0`).
   - **Outside the LCM core**: repositories carry their own version and reference the LCM baseline only (`RULE-DOC-013`).
   - **Enforcement**: `Assert-LcmPackageVersion` (`LCM_Inventory/modules/LcmPackageVersion.psm1`) blocks the review commit of an LCM core repository while any component declares another `M.m`.2. **Synchronized Artifact Updates**:
   - The incremented version `MUST` be updated in:
     - DOX metadata headers of modified scripts and modules (`Version: M.Y.Z`).
     - Tripartite specifications (`Architecture.md`, `Requirements.md`, `Implementation.md`).
     - Top-level `README.md` and repository manifests.
     - `LCM_Inventory/data/inventory.json` repository record.
   - Commit messages and review receipts `MUST` record the resulting semantic version (e.g. `feat(cm): ... [10.0.0]`).
3. **LCM_Inventory Operational Data Exemption**:
   - Routine data accounting mutations within `LCM_Inventory` (specifically `data/inventory.json`, `data/proposals/proposals.db`, `data/proposals/proposals.json`, `logs/cm_activity.log`, `docs/INVENTORY_DASHBOARD.md`, and `data/reviews/*`) occurring as a standard byproduct of reviews, audits, proposal lifecycle transitions, or push recording `SHALL NOT` increment `LCM_Inventory`'s semantic version.
   - Semantic version increments for `LCM_Inventory` apply strictly when source code (`tools/*.ps1`, `modules/*.psm1`), specifications (`docs/*.md`), or governance policies are modified.
4. **Version Alignment Exemption** (operator, 2026-11-17 00:00:00, BUG-342):
   - Corrections that only align declared versions (DOX `Version:` headers, tripartite specifications, `README.md` baseline lines, manifests) with the version that the CM consistency mechanism mandates (this rule, `RULE-DOC-005`, `Assert-LcmPackageVersion`) `MUST NOT` be registered as a CRP or BUG: the consistency mechanism already mandates them.
   - They are applied directly and ride with the review and commit of the change set that requires them (exception to `RULE-LCM-010` and `RULE-LCM-001`).

### RULE-REV-008: Transparent Single-Session Link Review (FollowSymLinks) and Relative Workspace Links
1. **Transparent Link Traversal**: Beyond Compare 5 review sessions `MUST` configure `<FollowSymLinks Value="True"/>` in `BCSessions.xml`, enabling Beyond Compare to traverse workspace links (such as `<repo>\.agents`) inline within the primary review session.
2. **Unified Single-Window Invariant**: Dual-session Beyond Compare review dispatch is retired. All repository review comparisons execute in a single Beyond Compare window without opening a separate link review instance.
3. **Baseline Model Hierarchy & Composite Local Baseline Identity**:
   - **Primary Model**: In accordance with `RULE-REV-014`, the authoritative primary baseline comparison for all reviews across the workspace is **BCR** (`BCR.cmd` / `Invoke-MacriumBcrReview.ps1`), which evaluates the live workspace root (`Git_Repositories`) against the workspace root on the mounted Macrium Reflect backup drive (`<MountedDrive>:\Git_Repositories`) using the operator-owned `_LCM` Beyond Compare profile.
   - **Fallback Model (Headless / Non-Macrium)**: Where Macrium Reflect image mounting is physically unavailable (e.g. headless CI/CD runner per `RULE-REV-001.6`), the left pane `MUST` be exported from the target repository's explicitly resolved local `BaseCommit`; it `MUST NOT` implicitly resolve, fetch, or substitute a remote reference. Where that commit exposes a link-backed path, the scratch tree `MUST` replace the link with a committed rules snapshot selected in this order: the target `BaseCommit`; the local committed link-authority snapshot at or immediately before the target commit timestamp; the nearest target-history ancestor whose Git tree contains the link path; then the local committed `HEAD` of the live link authority. The selected source repository, relative path, SHA, and selection source `MUST` be recorded alongside the target SHA. A target-history snapshot that predates the target commit by a later authority snapshot `MUST NOT` be selected.
4. **Historical Link Semantics**: The baseline `MUST` contain only files present in the selected committed rules snapshot. A file visible through the live link but absent from every available committed snapshot `MUST` remain absent on the left and appear as a live-only addition on the right; the launcher `MUST NOT copy` mutable working-tree authority content into a historical baseline.
5. **Identity and Cache Clarity**: The baseline cache identity and pane title `MUST` display the target local SHA, selected rules source, and selected rules SHA. A launcher `MUST NOT` invent or fall back to an unrelated version label when a real version artifact is unavailable.
6. **Exclusion Filter Alignment**: Review exclusion filter lists `MUST NOT` filter out `-.agents\rules\`, ensuring all governance rule diffs remain directly inspectable in the primary review pane.
7. **Relative Workspace Links (BUG-407)**: Every link inside the workspace (child `.agents`, `.githooks`, `.vscode`; root `.agents`, `.claude`, `.copilot`, `.githooks`, `.vscode`, `docs`, `.github\agents`; `LCM_AI\.copilot\Rules`) `MUST` be a directory symbolic link whose target is relative to the folder of the link (for example `<repo>\.agents -> ..\LCM_AI\.agents`), never an NTFS junction and never an absolute target. A mounted baseline image resolves a relative link inside the image, so the left pane shows the baseline behind every link; an absolute junction target resolves to the live workspace and makes every linked path compare live against live. Junctions cannot be created on a mounted image; symlinks can (Windows Developer Mode, no elevation). Converting a mounted baseline that still holds junctions replaces them by the same relative symlinks.
   - Tools that create workspace links `MUST` create relative symlinks (absolute only across drives); checks `MUST` accept junctions and symlinks and resolve a relative target against the folder of the link before comparing it.
   - Git sees a symlink as a file: ignore entries for links `MUST NOT` carry a trailing slash (`.agents`, not `.agents/`).

### RULE-REV-009: Review Discovery Disclosure and Durable Governance Closure
1. **Operator Visibility**: When an agent discovers that a review defect, tool repair, or validation result changes the durable review contract, it `MUST` tell the operator before claiming the implementation is complete. The disclosure `MUST` distinguish the implemented code change from the pending governance or documentation change.
2. **Same-Change-Set Policy Update**: Where the finding defines a recurring review behavior, the agent `MUST` update this policy in the same governed change set, including the exact invariant, evidence fields, and required tool behavior. A tool-only repair is incomplete until this policy update is present or the operator explicitly defers it.
3. **Synchronized Discovery Surface**: Any update under this rule `MUST` synchronize the root `AGENTS.md` rule index and `LCM_AI/docs/LCM-Rules-Cross-Reference.md` under `RULE-AUTH-002`.

---

### RULE-REV-010: Zero-Assumption Pre-Review Gate Verification Invariant
1. **Mandatory Mechanical Verification Before Review**: Before any proposal or change set is presented for Gate 2 visual review or commit gating, all modified or created files `MUST` have undergone mandatory mechanical syntax parsing per the `mandatory-pre-handoff-syntax-gate` in `InvariantRules.md` (PowerShell AST parser, Python compile, Go vet/build, JSON validation) and unit test execution (Pester).
2. **Prohibition of Unverified Readiness Claims**: An AI agent or developer `MUST NEVER` launch a Beyond Compare review session, claim review readiness, or solicit operator review disposition based on visual inspection alone without prior execution evidence recorded in `Walkthrough.md`.

### RULE-REV-011: ADMINMODE Rule-Change Authorization Invariant
1. **Authorization Source**: Rule changes require `ADMINMODE = true` for the current Windows user. Eligibility is membership in the Windows local Administrators group identified by SID `S-1-5-32-544`, independent of whether the current process is elevated.
2. **Hidden Operational State**: ADMINMODE state is not displayed by standard dashboards. It initializes on workspace open to `true` for an eligible user and `false` otherwise. `Make-Admin -Mode On|Off` may change it only for an eligible user.
3. **Non-Admin Denial**: A non-admin request to enable ADMINMODE leaves state unchanged and records an audit denial without interactive output.
4. **Commit Gate and Audit**: Before a CRP containing staged rule paths is committed, the review submission tool MUST enforce ADMINMODE and append the current user, SID, CRP identifier, and affected rule paths to the CM log. Administrator rights do not imply elevation, and elevation does not substitute for ADMINMODE.

---

### RULE-REV-012: Review Tool Window Non-Interference, Title Neutrality, Baseline Currency & Operator Pin Invariant
1. **Window Non-Interference**: Beyond Compare review launchers (`Invoke-MacriumDailyBcrBaseline.ps1`, `BCR.cmd`) `MUST NOT` enforce arbitrary single-window constraints (e.g. `Count -ne 1`), kill existing operator instances, or terminate processes with `MainWindowHandle: 0` while they are initializing. Operators own their desktop windows and sessions.
2. **Title Neutrality**: The launcher appends the review scope (`[CRP-xxx]`) only to the window it started or reuses, identified by its record (process ID, start time, window handle, mounted drive), never by a title search; it `MUST NOT` poll window titles in intrusive loops or kill instances whose titles deviate from automation expectations (CRP-346).
3. **Baseline Currency & Operator Pin Invariant** (revised by CRP-397, operator 2026-12-12 00:00:00): Baseline preparation tools `MUST NEVER` silently use an older image. Without an operator pin they use the newest completed `.mrimgx` on `B:\Backups\` (determined from the disk) and `MUST` notify the operator of the image date, file name and drive when it is not from the current day. The operator pins a baseline explicitly (`bcr -Drive <X:>` or `bcr -Image <file|yyyy-MM-dd>`); the pin `MUST` hold across every BCR, GoodMorning and mount step until `bcr -Unpin` or until its baseline is no longer mounted (system restart, operator dismount); an explicit pin is not silent reuse. Several baselines may be mounted side by side on the candidate drives (F: .. I:); tools `MUST NOT` dismount or remount a baseline (only the operator dismounts, RULE-REV-013); a newer image is mounted on a free drive, and when no candidate drive is free the tool stops and lists the mounted baselines. A baseline is identified solely by its content, the last entry of `LCM_Inventory/logs/cm_activity.log` inside the image, read from the mounted drive (mounts and unmounts outside LCM are recognised by it); a pinned baseline that is no longer mounted is mounted again when its image is known, else the pin is cleared with a notice; what LCM knows is kept in `LCM_Inventory/bcr_baselines.json`, current situation only; the only drive check is that its volume label equals that of `D:`.
4. **Prohibition of Baseline Re-Creation / Re-Launch & Sandbox Preservation**:
   - Automation and AI agents `MUST NEVER` re-launch a Beyond Compare review session while their recorded review window is open; they refresh its `_LCM` tab instead (Full Refresh), also after another baseline drive was selected. Tools never remount a baseline (CRP-397; before: remount only when the underlying image had physically changed). A window is the same review when its compare roots are `<drive>:\Git_Repositories` and `Git_Repositories`; the folder focused below the roots is irrelevant (CRP-346).
   - The comparison dynamically refreshes on filesystem change or manual operator reload, independent of individual CRP identifiers (window title differences are negligible).
   - **Operator Review Markers**: The operator utilizes file modifications and markers on the Left-Hand Side (LHS baseline) to track review progress; introducing a new baseline or remounting wipes out these markers.
   - **Sandbox State Preservation**: In sandbox environments (where a simulated drive mirrors `D:` with link adjustments), re-allocating or remounting the baseline causes catastrophic loss of the sandbox state.

---

### RULE-REV-013: Baseline Modification Detection & Interactive Dismount Choice Guardrail
1. **Pre-Dismount Content Audit**: Before detaching, dismounting, or reallocating an active baseline candidate drive (`F:` through `I:`), automation and dismount tools `MUST` inspect the mounted repositories for active modifications, untracked files, or operator review markers (`git status --porcelain`).
2. **Interactive Operator Choice**: If modifications are detected:
   - Dismount tools `MUST NOT` abort silently or detach without consent.
   - When run in an interactive session, the tool `MUST` present a high-visibility warning listing the affected repositories and file counts, and prompt the operator for an explicit choice (`[Y] Dismount and discard changes / [N] Cancel`).
   - When run in automated or non-interactive contexts, the tool `MUST` fail closed unless an explicit `-Force` / `-DiscardChanges` parameter is supplied.
3. **Explicit Override Authority**: The operator retains full authority to proceed with dismounting (for example, when a fresh Macrium backup is ready to be attached) by selecting `[Y]` or passing `-Force`.

---

### RULE-REV-014: Prohibition of Ad-Hoc / Git-Based BCompare Invocations & Exclusivity of BCR Invariant
1. **Absolute Prohibition of Ad-Hoc BCompare Invocations**: Direct execution of `BCompare.exe`, custom diff scripts, or Git-based comparisons against branches, remote tracking heads (e.g. `origin/main`, GitHub base), or isolated single-repository subtrees (such as `LCM_AI` alone) is **STRICTLY PROHIBITED AND INVALID**. Under no circumstances may an AI agent or automated script craft or execute a bespoke BCompare command line.
2. **Exclusivity of BCR**: The **ONLY** valid and authorized method to perform baseline comparisons across the workspace is **`BCR`** (`BCR.cmd` / `Invoke-MacriumBcrReview.ps1` / `Invoke-MacriumDailyBcrBaseline.ps1`).
3. **Workspace-Wide Root Scope**: Baseline reviews must execute against the workspace root (`<MountedDrive>:\Git_Repositories` vs `Git_Repositories`) using the operator-owned `_LCM` Beyond Compare profile, guaranteeing that all repositories (`LCM_AI`, `LCM_Inventory`, `LCM_Tools`, etc.), tools, rules, and specifications are fully visible in one unified review session.
4. **Unmounted Baseline Handling**: If today's Macrium Reflect backup is not yet mounted, automation and AI agents `MUST NOT` substitute a Git-based baseline or narrow the comparison. The agent must invoke the governed `BCR` workflow to mount the backup or halt and await operator mount confirmation.
