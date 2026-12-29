# Rationale: MethodEfficiencyPolicy

Module: docs/Rules/MethodEfficiencyPolicy.md  
Purpose: Rationale, history and examples of MethodEfficiencyPolicy (non-normative; the normative text is `.agents/rules/MethodEfficiencyPolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/MethodEfficiencyPolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/MethodEfficiencyPolicy.md`, the rule file decides.

---

---
name: MethodEfficiencyPolicy
description: Authoritative method efficiency policy enforcing mechanical artifact auto-acceptance, zero-test cascades, DOIT mode velocity, search dispatch, and tool catalog discovery.
globs: "*"
---
# File: MethodEfficiencyPolicy.md

Module: MethodEfficiencyPolicy  
Purpose: Defines auto-acceptance, zero-test-trigger invariants, and method efficiency rules for generated inventory telemetry, logs, DOIT mode execution velocity, and tool discovery.  
Path: .agents/rules/MethodEfficiencyPolicy.md  
Authors: Rolf, LCM_AI Engine  
Version: 10.8.6  
Content-Since: 10.8.5  
Status: Authoritative Invariant Rule  
Date: 2026-12-19 20:30:54

---

## 1. Purpose & Motivation

In the Lifecycle Model (LCM), Configuration Management (CM) audits, baseline snapshots, test execution evidence, and governance logs are generated deterministically and mechanically by approved tooling.

To maximize **Method Efficiency** and eliminate ceremonial overhead, this policy establishes that purely mechanical, tool-produced artifacts must **never block workflows for manual review** and **must never trigger redundant test runs**.

---

## 2. Invariant Rules

### RULE-EFF-001 (Mechanical Artifact Auto-Acceptance)
Changes strictly modifying tool-generated evidence, audit databases, dashboard summaries, and logs are **automatically accepted** without requiring manual review gates. This applies to:
* Generated artifacts and scratch content (`**/data/artifacts/**`, `**/scratch/**`)
* `LCM_Inventory/data/inventory.json`
* `LCM_Inventory/docs/INVENTORY_DASHBOARD.md`
* `LCM_Inventory/data/baselines/*.json`
* `LCM_Inventory/logs/*.log`
* `*_Inventory/data/subsystem_inventory.json` (Subsystem Inventories e.g. `HaSSD06_Inventory`)
* `*_Inventory/docs/SUBSYSTEM_DASHBOARD.md`
* `*_Inventory/logs/*.log` and `*_Inventory/data/proposals/*.json`
* SQL ledger projections `*_Inventory/data/proposals/*.sql` and `*_Inventory/data/tools/*.sql` (exported from the tables; pushed in the final state of the tables, BUG-349)
* `**/out/test_results.json` and routine test output
* `.copilot/Logs/*.log` and `.agents/logs/*.log`

### RULE-EFF-002 (Zero-Test Cascade Invariant)
Modifications to the mechanical artifacts listed in `RULE-EFF-001` **MUST NEVER** trigger automated test runs, readiness test cascades, or validation cycles. Bookkeeping (these artifacts and ledger consistency checks such as bundle presence) **MUST NEVER** abort a commit, push or lifecycle step: inconsistencies are reported as warnings and corrected mechanically (operator 2026-11-17 00:00:00, BUG-349: "you can't change the bible using the bible"). Administrative data (these artifacts, the SQL ledger projections and the proposal blobs `docs/Proposals/_blobs/`) **MUST** be committed together with every commit of its repository; no gate or hook may block such a commit (operator 2026-12-09 00:00:00, BUG-395). These files are outputs/evidence of prior verification, not executable source code.

### RULE-EFF-003 (Machine-Only Mutation Authority)
Human operators and AI assistants `MUST NOT` hand-edit `inventory.json`, `INVENTORY_DASHBOARD.md`, or baseline snapshots. They must be modified solely by designated CM tools (`Invoke-LCM_Audit.ps1`, `Create-LCM_Baseline.ps1`).

### RULE-EFF-004 (DOIT Mode & Autonomous Execution Velocity Standard)
1. **DOIT Mode Execution**: When a proposal is in **`DOIT` Mode** (`always-proceed = $true`) — which occurs automatically upon `BUG` birth or when explicitly triggered on a `CRP` via the `do` command — AI pair-programming agents `SHALL` execute tool operations, script commands, and file edits directly under `always-proceed` and `allow` policies without introducing interactive chat planning pauses or per-tool confirmation prompts.
2. **Universal Gate 2 Review Boundary**: Execution velocity under `DOIT` mode proceeds continuously until the downstream Gate 2 Review stage (`BCR.cmd` / `Invoke-MacriumBcrReview.ps1`) is reached per `RULE-REV-001` and `RULE-REV-014`. Even critical, urgent, or internally generated BUGs `MUST NOT` circumvent Gate 2 review.
3. **Normal Cycle Alignment**: For CRPs progressing under the Normal Review Cycle via `Proceed`, agents implement approved changes with interactive checkpoints whenever open questions, architectural alternatives, or user choices are encountered.
4. **Goal-First Efficiency**: Direct execution starts only after the active work has a Gate 0 Contract. This prevents repeated symptom-level loops; it does not add redundant tests or waive any existing gate.

### RULE-EFF-005 (Quality Gate Short-Circuiting & Negative-Outcome Prevention)
1. **Short-Circuit on Upstream Failure**: Multi-phase quality gates (`Test-RepoReadiness.ps1`, `Test-WorkspaceReadiness.ps1`) `MUST` execute tiered validations in prerequisite order (`Structure` $\rightarrow$ `Formatting` $\rightarrow$ `GovernanceLinks` $\rightarrow$ `ElevationConsistency` $\rightarrow$ `DocumentationFabric` $\rightarrow$ `PesterSuite`). If any structural tier fails, execution `MUST` abort immediately with a diagnostic message without executing downstream test suites.
2. **Zero Negative-Outcome Execution**: Agents and runners `MUST NEVER` dispatch tests or commands whose operational prerequisites (e.g. elevation, required modules, workspace links) are known to be absent.

### RULE-EFF-006 (Agent Direct Execution Alignment — Reserved)
Reserved for future use. See RULE-EFF-004 for current agent execution policy.

---

### RULE-EFF-007: Mandatory Search Dispatch Standard
- File-name searches **must** use Everything's `es.exe` CLI, preferably through `Search-Everything.ps1` (`LCM_Inventory/tools/Search-Everything.ps1`). `es.exe` is resolved from PATH (the Everything directory is a Machine PATH entry set by `Set-GitRoot.ps1` from `LCM_AI/docs/Requisites/external-tools.json`).
- Direct `es.exe` execution is **allowed from interactive desktop sessions** (agents, operator shells). It remains **prohibited in Session 0 and scheduled-task contexts**, where Everything's IPC is not authorized; those contexts use the wrapper, which falls back automatically.
- Transport order of `Search-Everything.ps1`: (1) `es.exe`, (2) the Everything HTTP REST API (port 8080, only if the operator enabled it), (3) a scoped `Get-ChildItem` scan. Failure of one transport never fails the operation.
- Content searches use `es.exe` with the `content:` filter when the Everything content index is healthy, otherwise `rg.exe` (installed machine-wide, see the Requisites manifest). Index changes are visible after a delay of usually under one second.
- The content-index settings in `Everything.ini` (indexing enabled, workspace folder covered, required file types covered) are verified by `Test-ExternalTools.ps1` as part of workspace readiness.

---
### RULE-EFF-008: Canonical Tool Discovery Standard
- Agents inspecting, modifying, or querying workspace tools or platform commands **must** query the authoritative tool catalog (`LCM_Inventory/data/tools/tools.db`, via discovery tools such as `Show-ToolIntents.ps1`; `config/tool_catalog.json` serves strictly as a transitional fallback) as the **authoritative single source of truth** before any filesystem traversal.
- Agents are **strictly prohibited** from executing broad, unindexed grep searches across `.psm1`, `.ps1`, or `.cmd` files to locate tool signatures or parameters when the tool catalog can satisfy the query.

---

### RULE-EFF-009: Anti-Code-Reading & Direct Goal Execution Invariant
- **Atomic Goal Precondition**: Agents must possess an explicit, atomic goal prior to invoking any tool. Every tool call must directly serve that discrete goal without wandering into exploratory parameter discovery.
- **Direct Intent Dispatch**: Command invocations must resolve directly via structured mappings (`LCM_Inventory/config/tool_intents.json`, the tool catalog, or the authoritative database).
- **Prohibition of Pre-Execution Code Reading**: Reading tool source code (`read_file`), executing `Get-Content` on tool scripts, or dumping script bodies into the conversation context to "discover" how to run a tool or its parameters is **strictly prohibited**.
- **Log Hygiene**: Execution logs and conversation traces must record only the tool name, arguments, and execution outcome—never the full source code of the executed tool.

---

### RULE-ENV-003: Zero Speculative Relative Pathing
- Speculative dot-traversal paths (such as `.\..lcm`, `..\..\`, or any path containing `..` without explicit validation) are **prohibited** in tool invocations and script references.
- Tool and script invocations **must** anchor strictly to one of:
  1. `$PSScriptRoot` for same-repository references.
  2. Registered trampolines in `LCM_Inventory/DoT/` for cross-repository dispatch.
  3. An explicit `Resolve-Path` / `Test-Path` pre-flight check before any path is consumed.
- **Git-Root-Relative References (CRP-371)**: A reference to anything inside the git root (the folder that holds the repositories) `MUST NOT` contain the absolute path of the root (drive and root folder name). Code derives the root at run time from its own location (`$PSScriptRoot` / `__file__`, anchored as above) or, for payloads that run outside the tree (installed copies of repositories outside the LCM core), from the machine variable `Git_Root`; commands dispatched through the DO daemon are root-relative (its working folder is the root); documentation writes root-relative paths (`LCM_Inventory/tools/<Tool>.ps1`) and links relative to the document, computed between the real (link-resolved) locations. Paths outside the root (machine tools such as `D:\Tools\...`) stay absolute. Host configuration files whose program offers no root variable are documented exceptions of `LCM_Inventory/tools/Test-LcmGitRootPaths.py`; `Test-RepoReadiness.ps1` gate 3 runs it and fails on any other finding. Generated or historical data (`data/`, `logs/`, `scratch/`, `out/`, proposal bundles, `.copilot/History/`) is excluded.

---

### RULE-EFF-010: Diagnostic Triage Protocol & UI-to-Daemon Execution Mismatch Escalation Invariant
1. **Mandatory 5-Stage Diagnostic Sequence**: When an AI agent encounters command execution failures, daemon connection errors, or UI-to-daemon lifecycle discrepancies, it MUST execute the following 5-stage triage protocol sequentially before proposing or modifying any code:
   - **Stage 1 — Context Whodunit**: Resolve active repository scope, target item classification (`CRP` vs `COH`), caller identity, and administrative elevation state. Verify that the command is executing in the correct repository context.
   - **Stage 2 — Dispatch & Transport**: Inspect Port 9876 REST daemon socket connectivity, HTTP status codes, timeout thresholds, and payload serialization before investigating tool code.
   - **Stage 3 — Handler Execution**: Inspect process invocation, parameter validation, exit codes, and distinguish standard error (`stderr`) streams from business warnings or diagnostic output.
   - **Stage 4 — Procedural & Lifecycle Correctness**: Cross-check whether the attempted action is legally admissible under current state machine transition rules (`Test-LcmProposalLifecycleTransition`, Gate 1/Gate 2 requirements).
   - **Stage 5 — Architectural Escalation**: If the error stems from an architectural mismatch, policy contradiction, or invalid lifecycle state, the agent **MUST NOT** attempt speculative code repairs or enter loop states. The agent **MUST** stop, surface the structured 5-stage diagnostic receipt to the operator, and request architectural clarification.
2. **Prohibition of Speculative Looping**: In accordance with `RULE-LCM-017` (2-attempt loop breaker), entering recursive trial-and-error edits when a daemon action fails is strictly prohibited. The agent must yield control immediately after Attempt 2 with full diagnostic telemetry.

---

## 3. Enforcement & Governance Integration

- **Readiness Runners**: `Test-RepoReadiness.ps1` and `Test-WorkspaceReadiness.ps1` treat changes in log directories and `out/` as non-invalidating evidence and enforce short-circuiting on failure.
- **Git Commit Workflow**: Automated audit syncs and baseline captures may be committed and pushed directly as `chore(audit)` or `chore(telemetry)` without entering formal Change Request review loops.
- **Optional BCR Peek**: Exempt artifacts may be shown in an explicitly unfiltered BCR session on
  request. Any observation is advisory only and does not convert the exempt artifact into a
  mandatory review candidate.
- **Agent Execution Policy**: Under `DOIT` mode, agents must operate in direct execution mode; outside `DOIT`, Gate 1 planning pauses (`RULE-LCM-014`) and Gate 0 target-state pauses (`RULE-GOAL-002`) remain binding until operator direction is received.
- **Search Enforcement (RULE-EFF-007)**: All agents and tooling must use `es.exe` (directly or through `Search-Everything.ps1`) for file-system searches; `rg.exe` is the fallback content-search tool when the Everything content index is unavailable.
- **Tool Discovery Enforcement (RULE-EFF-008)**: The authoritative SQLite tool catalog (`data/tools/tools.db`, via discovery tools such as `Show-ToolIntents.ps1`; `config/tool_catalog.json` serves strictly as transitional fallback) is the first-query target for all tool and command discovery; broad unindexed filesystem scans are prohibited.
- **Path Safety Enforcement (RULE-ENV-003)**: All path constructions must be grounded via `$PSScriptRoot`, registered trampolines, or explicit pre-flight resolution; speculative traversal is prohibited.
- **Diagnostic Triage Enforcement (RULE-EFF-010)**: AI assistants must execute 5-stage triage on daemon or execution failures and halt immediately at Stage 5 upon detecting architectural or state mismatches.



