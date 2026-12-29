# Rationale: DocumentationStandardsPolicy

Module: docs/Rules/DocumentationStandardsPolicy.md  
Purpose: Rationale, history and examples of DocumentationStandardsPolicy (non-normative; the normative text is `.agents/rules/DocumentationStandardsPolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/DocumentationStandardsPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/DocumentationStandardsPolicy.md`, the rule file decides.

---

---
name: DocumentationStandardsPolicy
description: Authoritative documentation standard mandating tripartite repository specifications (Architecture, Requirements, Implementation) and DOX header invariants.
globs: "*"
---
# File: DocumentationStandardsPolicy.md

Module: DocumentationStandardsPolicy  
Purpose: Defines mandatory tripartite repository documentation standards, audience scoping, and DOX metadata invariants across all governed repositories.  
Path: .agents/rules/DocumentationStandardsPolicy.md  
Authors: Rolf, LCM_AI Governance, Claude  
Version: 10.8.8  
Content-Since: 10.8.8  
Status: Authoritative Policy  
Date: 2026-12-20 15:23:34

---

## 1. Governance Rules

### RULE-DOC-001: Mandatory Tripartite Repository Specifications
Every LCM-governed repository `MUST` maintain three distinct core specifications in `<Repo>/docs/`:
1. **`Architecture.md` (End-User & Concept Perspective)**:
   - Describes the system "View" from an end-user / operator perspective.
   - User mental model, visual topology diagrams (Mermaid), CLI/API usage entrypoints, and external boundaries.
2. **`Requirements.md` (Technical Aspects of Design)**:
   - Describes normative technical constraints, prerequisites, and safety boundaries.
   - Environmental prerequisites (PowerShell 7, OS, Elevation Level), normative invariants (`MUST`/`MUST NOT`), error handling & security constraints.
3. **`Implementation.md` (Code Representation)**:
   - Describes how Architecture and Requirements are concretely realized in code and files.
   - Module & script inventory (`*.psm1`, `*.ps1`), exported cmdlets, parameter signatures, data models (`$schema`), and Pester test traceability.

---

### RULE-DOC-002: Distinct Audience Scoping & Separation of Concerns
- **No Conceptual Bleed**: Code-level file paths, function signatures, and internal parameters belong strictly in `Implementation.md`, not `Architecture.md`.
- **Requirements vs Implementation**: `Requirements.md` specifies *what* rules and constraints must be satisfied; `Implementation.md` catalogs *how* code and test files satisfy them.
- **Top-Level `README.md`**: Top-level `README.md` must serve as an executive summary and navigation index pointing directly to the three core tripartite specifications.

---

### RULE-DOC-003: DOX Metadata Header & Rule Frontmatter Invariant
1. **General Markdown Documents (`docs/`)**: Every general Markdown document `MUST` begin with a standardized DOX metadata header:
   ```markdown
   # <Document Title>

   Module: <Relative Path>  
   Purpose: <1-2 Sentence Summary of Purpose>  
   Path: <Canonical Path>  
   Authors: <Author Name / Engine>  
   Version: <MAJOR.MINOR.PATCH>
   Status: <Authoritative Standard | Reference | Policy>  
   Date: <YYYY-MM-DD>
   ```
2. **Governance Rule Documents (`.agents/rules/`)**: Governance rule files `MUST` utilize a hybrid structure to ensure compatibility with modern AI agent rule discovery engines and IDEs:
   - **Lines 1–5**: Mandatory YAML Frontmatter declaring rule metadata:
     ```yaml
     ---
     name: <RulePolicyName>
     description: <Concise description of governed domains and invariants>
     globs: "<Applicable file patterns or *>"
     ---
     ```
   - **Immediately below frontmatter**: The standardized DOX metadata header block per Section 1.
3. **Content-Since (rule files)**: Every governance rule file (`.agents/rules/*.md`) and every host adapter projection of it (e.g. `.claude/rules/**/*.md`) `MUST` carry the header line `Content-Since: <MAJOR.MINOR.PATCH>` directly after `Version:`. It names the version since which the rule text (the file without frontmatter and header) is unchanged; `Version:` keeps its meaning (`RULE-REV-007`).
   - The value is maintained by the rule drift check (`LCM_Inventory/tools/lcm_rule_drift.py`), never by hand: a change of the rule text sets it to the file's `Version`; a header-only change (Date, Version at a release) keeps it.
   - A rule text unchanged back to the first revision recorded in `LCM_AI` states that the earlier history is not traced: `Content-Since: <= <version> (history before the move not traced)`; a version is never guessed.

### RULE-DOC-003.1: Goal-First Proposal Contract Governance
Proposal and specification contracts are governed authoritatively by `GoalFirstDesignPolicy.md` (`RULE-GOAL-001` through `RULE-GOAL-005`). Tripartite documentation and proposal specifications MUST maintain complete traceability to the accepted Gate 0 target state. Ordinary evidently scoped work inherits the binding core invariant: **Cause no havoc: ask rather than invent or infer, and avoid unnecessary complexity.** This requirement complements, and does not replace, tripartite documentation or lifecycle review gates.

---

### RULE-DOC-004: Mandatory Universal `install/` Directory and `Installation.md` Runbook Standard
Every LCM-governed repository that deploys or installs operational payloads `MUST` maintain an `install/` directory at the repository root containing an authoritative lifecycle runbook:
1. **Primary Runbook (`install/Installation.md`)**:
   - Step-by-step procedural runbook conforming to the 7-phase procedural lifecycle:
     1. **Prerequisites & Environmental Dependencies**: OS requirements, PowerShell edition, elevation privilege, hardware interlocks, and external dependencies.
     2. **Target Destination Layout & Customization**: Target folder structure (e.g., `D:\Tools\<Component>`), separating top-level user entrypoints/wrappers from internal helper subfolders (`tools/`, `bin/`).
     3. **Preflight System Health Checks**: Verification of prerequisite drivers, running services, and path accessibility before staging.
     4. **Step-by-Step Deployment & Configuration**: Payload staging, file copying, permission hardening, environment variable and `$env:PATH` registration.
     5. **Post-Deployment Verification & Health Checks**: Verification commands, smoke tests, and contract confirmation.
     6. **Ongoing Servicing & Update Runbook**: Step-by-step update process for new versions and hotfixes.
     7. **Rollback & Uninstallation Procedures**: Clean reversal, process termination, service deregistration, and file removal.
2. **Sub-Phase Structure for Complex Installations**:
   - For complex multi-phase deployments, steps may be cleanly separated into numbered sub-documents in `install/` (e.g., `01-Prerequisites.md`, `02-Configuration.md`, `03-Deployment.md`), centrally indexed and orchestrated by `Installation.md`.
   - `install/` contains purely procedural runbooks and deployment scripts; it `MUST NOT` contain a `README.md`.
3. **Decoupled Cross-Repository Boundaries**:
   - External dependencies (such as `LCM_Shared` or `LCM_Inventory`) `MUST` be represented strictly as prerequisite assertions and linkage steps without duplicating foreign repository code or internals.

---

### RULE-DOC-005: LCM Major Version Alignment Invariant (`M.Y.Z`)
Whenever a new major LCM version $M$ (e.g. advancing from `9.x.x` to `10.0.0`) is established and pushed:
1. **Major Parity & Standard SemVer Reset**: In accordance with `RULE-REV-007` and standard SemVer arithmetic, advancing to a new major version ($+1.0.0$) resets minor ($Y$) and patch ($Z$) digits to `0` across all contained modules, specification documents, scripts, and configuration manifests ($10.2.5 \rightarrow 11.0.0$).
2. **Release & Commit Arithmetic** (CRP-405): The LCM method version is `M.m` (`RULE-REV-007` item 1); every component of the LCM core declares `M.m.p`.
   - **Minor Release Bumps**: Release increments ($+0.1.0$) move every component to `M.m+1.0`; the release resets the patch digit to `0`.
   - **Commit Bumps**: Patch increments ($+0.0.1$) apply strictly to components that actually changed, once per review-acceptance commit (`COMPLETE`; checkpoint commits (`RULE-REV-001` item 7) never bump); they never change `M.m`.
3. **Transformation Formula**: If a module or spec has version $X.Y.Z$ and the new LCM major version is $M$, the new version becomes:
   $$\text{NewVersion} = M.0.0$$
   *(Example: A module or spec at version `10.2.5` when major version 11 is established becomes `11.0.0`).*
4. **Baseline Synchronization**: All explicit global baseline references in configuration files (`.vscode/settings.json`, `.github/agents/Config.json`), agent profiles, and DOX headers `MUST` reference the current active LCM baseline; for governed repositories outside
   the LCM core the reference takes the form defined by `RULE-DOC-013` (the baseline is referenced, never adopted as
   the repository version). Common governance resides authoritatively in `.agents/rules/` and subsystem-specific configurations in repository `docs/`.

---

### RULE-DOC-006: Major Release Retention Horizon Policy & Evolution History Taxonomy
At the time of a major release push $M$ (e.g. `10.0.0` from `9.x`):
1. **2-Major-Release Retention Horizon ($M - 2$)**:
   - All transient operational logs (`tools/logs/*.log`, `LCM_Inventory/logs/*.log`), temporary scratch dumps (`scratch/`), and legacy deletion trees (`Deletions/`) from major releases older than 2 major versions ($\le M - 2$) `MUST` be completely flushed.
   - For major release $M=6$, all artifacts and deletion trees from major releases $\le 4$ are purged.
   - Transient logs within the active operational window ($M$ and $M-1$) are retained.
2. **Permanent Historical Evolution Logs Exemption**:
   - Logs documenting macro-architectural evolution milestones, lineage transitions, and continuous governance history `MUST NOT` be pruned.
3. **Standardized Evolution History Taxonomy**:
   - **Directory Naming**: `{Sequence:02d}_{Theme_or_Era}-Evolution/` (e.g., `01_Pre-AI-Evolution/`, `02_Method-and-Tooling-Evolution/`, `03_Propagation-and-Continuous-History/`).
   - **File Naming**: `{Sequence:02d}_{Subject}_{MilestoneType}.md` (where `MilestoneType` $\in$ `{Lineage, Governance, Milestones, Architecture, Ledger, Rollup}`).
   - **DOX Metadata Invariant**: All permanent evolution log documents `MUST` declare `Classification: permanent-evolution-history` and `Status: Authoritative Historical Ledger`.
   - **Automated Protection**: All directories matching `*-Evolution/` or files with `Classification: permanent-evolution-history` are unconditionally protected from deletion by cleanup engines and daemons.

---

### RULE-DOC-007: App-Centric Modular Tripartite Architecture & Constituent Manifest Standard
For governed repositories that scale beyond single-purpose scripts into multi-capability systems:
1. **Optional Modular Slicing (`App: #`)**:
   - Tripartite specifications (`Architecture.md`, `Requirements.md`, `Implementation.md`) `MAY` be partitioned into numbered `App: # - <Title>` sections (e.g. `App: 1 - CM Interactive Control Hub`).
   - Repositories not requiring modular slicing remain standard un-prefixed tripartite documents.
2. **Tripartite Slicing Consistency Invariant**:
   - When `App: N` is declared in `Architecture.md`, corresponding `## App: N` sections `MUST` exist in `Requirements.md` (normative constraints) and `Implementation.md` (code blueprint).
3. **Directory Separation Layout (`docs/App#<N>-<Slug>/`)**:
   - When directory separation is utilized (`-SplitDocs` or `Split-LcmAppDocs`), each App's tripartite specifications `MUST` be housed in a dedicated subdirectory located **directly under `docs/`**:
     `docs/App#<N>-<Slug>/` (e.g. `docs/App#1-SystemIdentityStateCaptureEngine/`).
   - Intermediate wrapper directories (such as `docs/apps/`) are strictly prohibited.
   - Each `docs/App#<N>-<Slug>/` folder `MUST` contain its dedicated `Architecture.md`, `Requirements.md`, and `Implementation.md`.
   - The root `Architecture.md` `MUST` maintain an authoritative **App Subsystems & Sliced Specifications Index Table** linking directly to each `docs/App#<N>-<Slug>/` tripartite document.
4. **Constituent Manifest Table Standard (`Implementation.md`)**:
   - Under each `## App: N` section (or inside each dedicated `docs/App#<N>-<Slug>/Implementation.md`), an authoritative **Constituent Manifest Table** `MUST` be maintained:
     `| Relative Path | Role / Layer | Primary Cmdlets / Entrypoints | Pester Test Suite |`
5. **Code DOX Header Annotation**:
   - Every script, module, or UI asset belonging to an App `MUST` declare `App: App: N - <Title>` in its standard DOX metadata header.
6. **Machine-Readable Registry (App catalog)**:
   - Repositories utilizing App slicing `MUST` be represented in the zero-drift machine-readable App catalog: the tables `apps` and `app_constituents` of `LCM_Inventory/data/proposals/proposals.db`, synchronized by scanning the tripartite documents and DOX headers (`Sync-LcmAppCatalog`).
7. **Inter-App Contract Governance (The "Glue")**:
   - Apps `MUST NOT` communicate via private internal functions or implicit global variables. All cross-App interactions `MUST` be governed by declared, registered Public Interface Contracts (Cmdlet Exports, JSON Schemas, REST DTOs, Event Broadcasts) cataloged in the table `app_contracts` of the App catalog.
8. **Submodules as an App form**: a git submodule is a normal form of the App method for subdividing a large set of functionality of a repository. Consolidating several repositories into one repository with an App per former repository is permitted, but `MUST` only be done by explicit operator decision.

### RULE-DOC-008: Specification Preservation Invariant
1. No specification or architecture document (`Architecture.md`, `Requirements.md`, `Implementation.md`, `docs/Architecture/*`) `MAY` be replaced, condensed or have sections removed without the explicit approval of the operator.
2. Content that is outdated is updated in place (names, paths, status), and a status line marks what no longer matches the live state. It is not deleted.
3. A change that removes or shortens more than a few lines of a specification `MUST` be proposed first, naming the sections affected, and `MUST` be listed in the commit message.
4. Superseding a document with a new one `MUST` keep the old content reachable (restored in place, or moved to a named retired location) in the same commit.

---

### RULE-DOC-009: Comment & Documentation Preservation Invariant (Zero Comment Destruction)
1. **First-Class Asset Equivalence**: Comments, docstrings, Comment-Based Help blocks, and explanatory notes are first-class intellectual property and architecture records equivalent to executable code across ALL sources and file types (`*.ps1`, `*.psm1`, `*.js`, `*.ts`, `*.py`, `*.json`, `*.md`, `*.html`, `*.css`, `*.cmd`, `*.bat`, `*.go`).
2. **Prohibition of Wholesale Deletion / Stripping**: No redesign, code modification, refactoring, structural cleanup, automated linting, code formatting, auto-repair, or optimization may silently delete, strip, or truncate comments. Wholesale stripping or removal of explanatory comments is strictly forbidden.
3. **In-Place Correction Permitted**: Editing comments to maintain factual accuracy, correcting outdated paths/versions/names, or expanding documentation is permitted and encouraged, but the explanatory context must be preserved, not removed.
4. **JSON Comment Preservation Invariant**: In `.json` files, comment keys (including `_comment`, `//`, `description`, `notes`, or metadata header properties) are semantic assets. All JSON processors, serialization routines, parsers, formatters, and migration engines MUST preserve these comment fields intact; stripping comments during deserialization/reserialization is strictly prohibited.
5. **Quality Gate Enforcement**: Universal and incremental governance gates (`Test-LCMIncrementalGovernance.ps1`, `LCM_QualityGates.psm1`, and `Test-ReviewCommitGate.ps1`) MUST audit change diffs for deleted comment lines without corresponding replacements and fail the gate whenever comment destruction is detected.

---

### RULE-DOC-010: Mandatory Modification Timestamp Update Invariant (Frozen Invariant)
1. **Universal Scope**: Under all circumstances, whenever any governed specification, proposal, plan, architectural document, or documentation asset (`*.md`, `*.json`) is created, revised, or modified, its header `Date:` / timestamp `MUST` be updated to the exact current timestamp (`YYYY-MM-DD HH:mm:ss`).
2. **Prohibition of Stale Modification Timestamps**: Modifying document body content while leaving a historical or registration-time timestamp unchanged is strictly prohibited.
3. **Diff Distinction Guarantee**: Every substantive change to a working document must produce an unambiguous timestamp advance in the header metadata, guaranteeing that live working tree copies can never be visually or programmatically conflated with earlier committed baselines or historical revisions.
4. **Single-Commit Version Increment Invariant**: Whenever a documentation asset, specification, or plan is modified under a CRP, BUG, or FIX, its version number `MUST` only be incremented **ONCE** across the cycle leading up to its associated review-acceptance commit (`COMPLETE`; bound to that commit, not to `push` and not to checkpoint commits (`RULE-REV-001` item 7)). It is incremented again `ONLY IF` modified again in a subsequent commit cycle after a commit occurs.

---

### RULE-DOC-011: Mandatory Implementation Choices, Rationale & Caveats Synchronization Invariant
1. **Implementation Choices & Rationale Synthesis**: Whenever a component (script, module, UI asset, or data schema) is created or modified under a CRP, BUG, or FIX, its DOX header block (`.DESCRIPTION` or YAML frontmatter) `MUST` include an `Implementation Choices (<CRP-ID>):` or `Rationale:` entry capturing the foundational architectural decisions, alternatives rejected, and "why" underlying the implementation, directly synthesized from the proposal's `Specification.md`.
2. **Operational Caveats & Boundaries (`.NOTES`)**: Scripts and modules executing system operations, elevation, hardware interlocks, or inter-process communication `MUST` document known runtime caveats, platform constraints, timeout behaviors, and failure modes in a dedicated `.NOTES` (PowerShell) or `Caveats:` section.
3. **Stale Comment & Description Scrubbing**: Modifying parameter signatures, defaults, validation attributes, or internal logic `MUST` be accompanied by a synchronized update to all related Comment-Based Help summaries, `.PARAMETER` documentation, and inline remarks. Leaving obsolete parameters, outdated ranges (e.g. claiming a hardcoded drive range when dynamic lists are used), or stale operational descriptions in comments is strictly prohibited.
4. **Tripartite Architecture Synchronization**: All architectural choices and normative rules defined in `Specification.md` `MUST` be absorbed into the governing repository's tripartite specifications (`docs/Architecture.md`, `docs/Requirements.md`, `docs/Implementation.md`) prior to CRP closure (`COMPLETE`).
5. **Main Documentation Follows Every Review-Acceptance Commit** (BUG-403, operator 2026-12-12 00:00:00; CRP-406 revision 1): Every review-acceptance commit (`COMPLETE`; not checkpoint commits (`RULE-REV-001` item 7)) that changes functional code (scripts, modules, assets) `MUST` carry the matching change of that repository's main documentation (Architecture, Requirements, Implementation, README, Installation, DataDesign), so the main documentation always describes what the code does; the proposal bundle is history, not documentation. Runtime artifacts (e.g. `DoT/` launchers) and administration data (inventory, ledger, logs, receipts, catalog exports) are not documentation subjects. The level of detail is that of the documents' sections, not an exhaustive per-line description. `COMPLETE` refuses a repository whose functional code changed without a main-document change unless a bundle document of the completed items states `Documentation impact: none (<reason>)` (`LCM_Inventory/tools/lcm_doc_check.py gate`; `-Force` continues with a warning). The documentation check (`lcm_doc_check.py audit`) `MUST` locate every discrepancy between main documentation and functional code (undocumented or changed after its description), also those not fixed yet.

---

### RULE-DOC-012: Data Design Specification Standard (`DataDesign-<Domain>.md`)
1. **Scope & Mandatory Applicability**: Any LCM-governed repository containing or managing structured persistent databases (e.g. SQLite, relational stores, indexed transactional ledgers) `MUST` maintain dedicated, domain-focused Data Design specifications in `<Repo>/docs/DataDesign-<Domain>.md` (e.g. `docs/DataDesign-Proposals.md`, `docs/DataDesign-Tools.md`). When only one primary database exists in a repository, `docs/DataDesign.md` `MAY` be used.
2. **Implementation Focus**: The Data Design document carries Implementation-level technical depth and rigorous code-level precision, focused specifically on database architecture, schema definitions, and data constraints.
3. **Mandatory Schema & Constraint Specification**:
   - Complete table creation DDL (`CREATE TABLE ...`).
   - Column types, nullability, default values, and primary/foreign keys.
   - Normative integrity constraints (`CHECK` expressions, unique constraints, referential integrity).
4. **Dual-State Projection Governance**:
   - Detailed specification of the Dual-State Projection Architecture separating binary runtime databases (`*.db`, git-ignored per `RULE-REV-001`) from human-readable text dumps (`*.sql`, committed).
   - Traceability of data synchronization between application JSON/REST structures and database tables.
5. **Views, Indexes & Tooling Inventory**:
   - Exhaustive catalog of performance B-Tree indexes and their targeted query patterns.
   - Formal definition of database views (`CREATE VIEW ...`) used by UI explorers and status dashboards.
   - Comprehensive table of operational tools, scripts, and test suites used to inspect, query, mutate, migrate, and synchronize the database.

---

### RULE-DOC-013: Repository Version and LCM Baseline Reference
1. **Own version line**: Every governed repository outside the LCM core (`LCM_AI`, `LCM_Inventory`, `LCM_Shared`,
   `LCM_Supervision`, `LCM_Supervision_Inventory`, `LCM_Tools`) carries its own `MAJOR.MINOR.PATCH` version for all its components (scripts,
   modules, tests, trampolines, configuration samples, `AGENTS.md`, documents). A new repository starts at `1.0.0`. The
   LCM version `MUST NOT` be used as the version of such a repository or of its components.
2. **Baseline reference in the main docs only**: The main documentation hierarchy (`README.md`, `docs/Architecture.md`,
   `docs/Requirements.md`, `docs/Implementation.md`) references the LCM baseline in its DOX header version field:
   `Version: 1.0.0 (LCM Baseline: 10.8.4)`. All other components carry the plain repository version (`Version: 1.0.0`).
3. **Increments**: The repository version is incremented for the repository's own changes (RULE-REV-007); a new LCM
   baseline changes only the `(LCM Baseline: ...)` reference. The major-version arithmetic of RULE-DOC-005 applies to the
   components of the LCM core.
4. **Examples**: `HaSSD06_Inventory/docs/Architecture.md` (`Version: 12.0.0 (LCM Baseline: 10.8.4)`);
   `Rename_ByContent` (all components `1.0.0`, main docs `1.0.0 (LCM Baseline: 10.8.4)`, CRP-396).
