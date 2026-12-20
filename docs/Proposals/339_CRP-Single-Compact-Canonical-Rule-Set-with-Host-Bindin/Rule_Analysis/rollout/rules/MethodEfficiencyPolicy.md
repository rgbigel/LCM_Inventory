---
name: MethodEfficiencyPolicy
description: Authoritative method efficiency policy enforcing mechanical artifact auto-acceptance, zero-test cascades, DOIT mode velocity, search dispatch, and tool catalog discovery.
globs: "*"
---
# File: MethodEfficiencyPolicy.md

Module: .agents/rules/MethodEfficiencyPolicy.md  
Purpose: Compact canonical rules of MethodEfficiencyPolicy (CRP-339); rationale: docs/Rules/MethodEfficiencyPolicy.md.  
Path: LCM_AI/.agents/rules/MethodEfficiencyPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.7  
Content-Since: 10.8.7  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-EFF-001** Auto-accepted mechanical artifacts (no review gate): `**/data/artifacts/**`, `**/scratch/**`, `LCM_Inventory/data/inventory.json`, `LCM_Inventory/docs/INVENTORY_DASHBOARD.md`, `LCM_Inventory/data/baselines/*.json`, `LCM_Inventory/logs/*.log`, `*_Inventory/data/subsystem_inventory.json`, `*_Inventory/docs/SUBSYSTEM_DASHBOARD.md`, `*_Inventory/logs/*.log`, `*_Inventory/data/proposals/*.json`, `**/out/test_results.json`, routine test output, `.copilot/Logs/*.log`, `.agents/logs/*.log`.
- **RULE-EFF-002** Changes to those artifacts never trigger tests or validation cycles. Bookkeeping (these artifacts incl. SQL ledger projections `*_Inventory/data/**/*.sql`, and ledger consistency checks such as bundle presence) never aborts a commit, push or lifecycle step: warn and correct mechanically (BUG-349). Administrative data (these artifacts, SQL projections, proposal blobs) MUST be committed with every commit of its repository; no gate or hook may block it (BUG-395).
- **RULE-EFF-003** Never hand-edit `inventory.json`, `INVENTORY_DASHBOARD.md` or baseline snapshots; only CM tools (`Invoke-LCM_Audit.ps1`, `Create-LCM_Baseline.ps1`).
- **RULE-EFF-004** In DOIT mode execute tool operations and edits directly, without chat planning pauses or per-tool confirmations, up to Gate 2 (`BCR.cmd` / `Invoke-MacriumBcrReview.ps1`, RULE-REV-001/014; never past it); normal cycle via `Proceed` keeps interactive checkpoints; direct execution needs a Gate 0 Contract.
- **RULE-EFF-005** Gates run tiers in order (Structure -> Formatting -> GovernanceLinks -> ElevationConsistency -> DocumentationFabric -> PesterSuite) and abort on the first structural failure; never dispatch tests whose prerequisites (elevation, modules, workspace links) are known to be missing.
- **RULE-EFF-006** Reserved.
- **RULE-EFF-007** File-name search MUST use `es.exe` (preferably `LCM_Inventory/tools/Search-Everything.ps1`); direct `es.exe` allowed in interactive desktop sessions, not in Session 0 / scheduled tasks; wrapper fallback order `es.exe` -> Everything HTTP (8080) -> scoped `Get-ChildItem`; content search `es.exe content:` when the index is healthy, else `rg.exe`.
- **RULE-EFF-008** Tool discovery queries the authoritative catalog `LCM_Inventory/data/tools/tools.db` first (via `Show-ToolIntents.ps1`; `config/tool_catalog.json` transition fallback); no broad unindexed grep across `.ps1/.psm1/.cmd` for signatures. The enforcement section states the same.
- **RULE-EFF-009** Have an atomic goal before each tool call; resolve commands via `config/tool_intents.json`, the catalog or the database; never read tool source to discover how to run a tool; logs record name, arguments, outcome only.
- **RULE-ENV-003** No speculative `..` paths; anchor to `$PSScriptRoot`, `LCM_Inventory/DoT/` trampolines, or an explicit `Resolve-Path`/`Test-Path` preflight. References inside the git root never contain its absolute path (CRP-371): code derives the root from its own location (`$PSScriptRoot` / `__file__`) or, for payloads running outside the tree, from the machine variable `Git_Root`; DO commands are root-relative; docs root-relative, links relative to the document (between real locations); paths outside the root stay absolute; exceptions only as documented in `Test-LcmGitRootPaths.py` (readiness gate 3 fails otherwise); `data/`, `logs/`, `scratch/`, `out/`, bundles, `.copilot/History/` excluded.
- **RULE-EFF-010** On execution, daemon or UI-to-daemon failures run the 5-stage triage (context whodunit -> dispatch/transport on port 9876 -> handler execution -> procedural/lifecycle correctness -> architectural escalation: stop and report); no speculative loops, stop after attempt 2.
- Enforcement section: readiness runners treat logs/`out/` as non-invalidating; audit syncs may commit as `chore(audit)`/`chore(telemetry)`; direct execution mode applies under `DOIT` only - outside `DOIT`, Gate 1 pauses (RULE-LCM-014) and Gate 0 pauses (RULE-GOAL-002) stay binding.
