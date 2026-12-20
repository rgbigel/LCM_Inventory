---
name: DocumentationStandardsPolicy
description: Authoritative documentation standard mandating tripartite repository specifications (Architecture, Requirements, Implementation) and DOX header invariants.
globs: "*"
---
# File: DocumentationStandardsPolicy.md

Module: .agents/rules/DocumentationStandardsPolicy.md  
Purpose: Compact canonical rules of DocumentationStandardsPolicy (CRP-339); rationale: docs/Rules/DocumentationStandardsPolicy.md.  
Path: LCM_AI/.agents/rules/DocumentationStandardsPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.9  
Content-Since: 10.8.9  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-DOC-001** Every governed repo has `docs/Architecture.md` (end-user view, topology, Mermaid, entrypoints), `docs/Requirements.md` (normative constraints, prerequisites, MUST/MUST NOT), `docs/Implementation.md` (modules, cmdlets, signatures, schemas, test traceability).
- **RULE-DOC-002** No conceptual bleed: code paths and signatures only in Implementation; Requirements = what, Implementation = how; top-level `README.md` is the executive summary and index.
- **RULE-DOC-003** General docs begin with the DOX header (`# Title`, Module, Purpose, Path, Authors, Version `M.Y.Z`, Status, Date). Rule files: YAML frontmatter (`name`, `description`, `globs`; path-scoped files also `paths:` with the same patterns, RULE-AUTH-004), then the DOX header. Rule files carry `Content-Since: <M.m.p>` after `Version:` (version since which the rule text is unchanged; set by `lcm_rule_drift.py`: text change -> Version, header-only change -> kept; untraced history `<= <version> (history before the move not traced)`).
- **RULE-DOC-003.1** Proposal/specification contracts follow GoalFirstDesignPolicy; docs keep traceability to the accepted Gate 0 target; the binding core invariant "Cause no havoc: ask rather than invent or infer, and avoid unnecessary complexity" applies.
- **RULE-DOC-004** Repos that deploy payloads keep `install/Installation.md` (7 phases: prerequisites, layout, preflight, deployment, verification, servicing, rollback/uninstall); complex installs may use numbered sub-documents; no `README.md` in `install/`; foreign repos only as prerequisite assertions.
- **RULE-DOC-005** A new major version (`+1.0.0`) resets minor and patch to 0 for all modules, specs, scripts and manifests (`NewVersion = M.0.0`, e.g. 10.2.5 -> 11.0.0; per RULE-REV-007); release `+0.1.0` moves every LCM core component to `M.m+1.0` (patch reset); review-acceptance commit `+0.0.1` only for changed components (never checkpoint commits), never a change of the method version `M.m` (CRP-405, RULE-REV-007). Global baseline references (`.vscode/settings.json`, `.github/agents/Config.json`, agent profiles, DOX headers) point to the active baseline (outside the LCM core in the form of RULE-DOC-013); common governance lives in `.agents/rules/`, subsystem specifics in repository `docs/`.
- **RULE-DOC-006** At major release M flush transient logs, scratch and `Deletions/` older than M-2; never prune permanent evolution history (`{nn}_{Era}-Evolution/`, `{nn}_{Subject}_{MilestoneType}.md`, `Classification: permanent-evolution-history`).
- **RULE-DOC-007** Optional `App: #` slicing with consistent sections across all three docs; split layout `docs/App#<N>-<Slug>/` directly under `docs/`; index table in root Architecture; Constituent Manifest Table per App; `App:` header annotation; App catalog = tables `apps` / `app_constituents` of LCM_Inventory `proposals.db`; cross-App only via registered contracts (table `app_contracts`); submodules are an App form; consolidation only by operator decision.
- **RULE-DOC-008** No spec/architecture document may be replaced, condensed or lose sections without operator approval; outdated content is updated in place with a status line; removals of more than a few lines are proposed first and named in the commit message; superseded content stays reachable.
- **RULE-DOC-009** Zero comment destruction across all file types incl. `*.go`; in-place correction allowed; JSON comment keys preserved; gates (`Test-LCMIncrementalGovernance.ps1`, `LCM_QualityGates.psm1`, `Test-ReviewCommitGate.ps1`) fail on deleted comment lines.
- **RULE-DOC-010** Any create/modify of a governed doc (`*.md`, `*.json`) updates its header `Date:` to the exact current `YYYY-MM-DD HH:mm:ss`; one version increment per commit cycle.
- **RULE-DOC-011** Components changed under a CRP/BUG/FIX record `Implementation Choices (<CRP-ID>):` or `Rationale:` in the header; system/elevation/IPC code documents caveats in `.NOTES`/`Caveats:`; comment-based help stays in sync with signatures; spec decisions are absorbed into the tripartite docs before `COMPLETE`; (5) every review-acceptance commit (`COMPLETE`; not checkpoint commits, RULE-REV-001 (7)) that changes functional code carries the matching main-documentation change (Architecture, Requirements, Implementation, README, Installation, DataDesign; bundle = history; runtime such as `DoT/` and administration data are no documentation subjects; section-level detail); `COMPLETE` refuses otherwise unless a bundle states `Documentation impact: none (<reason>)` (`lcm_doc_check.py gate`); `lcm_doc_check.py audit` locates every documentation-code discrepancy (BUG-403).
- **RULE-DOC-012** Repos with structured persistent databases keep `docs/DataDesign-<Domain>.md` (or `DataDesign.md`): full DDL, types, keys, CHECK/unique/referential constraints, dual-state projection (`*.db` git-ignored, `*.sql` committed), indexes, views, tooling inventory.
- **RULE-DOC-013** Governed repositories outside the LCM core carry their own version for all components (a new repo `1.0.0`; never the LCM version); only the main docs (README, Architecture, Requirements, Implementation) reference the baseline: `Version: 1.0.0 (LCM Baseline: 10.8.4)`; a new LCM baseline changes only that reference; RULE-DOC-005 arithmetic applies to the LCM core.
