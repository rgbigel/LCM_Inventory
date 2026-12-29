# Compact Canonical Rule Pilot Draft (CRP-339): High-Bloat Policies

Module: docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/03_CRP-339_Compact_Rules_Pilot_Draft.md  
Purpose: Compact, host-neutral MUST/MUST NOT pilot for ProposalReviewFlowPolicy.md, ReviewCommitGovernancePolicy.md and MethodEfficiencyPolicy.md per CRP-339 (one line per rule ID, rationale and history moved out), corrected for normative losses against the canonical text.  
Path: LCM_Inventory/docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/03_CRP-339_Compact_Rules_Pilot_Draft.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-12 17:44:14

---

> **Design note (CRP-339 pilot):** every rule ID of the baseline is kept 1:1. Narrative, code examples and CRP/BUG history move to `LCM_AI/docs/Rules/<PolicyName>.md`. Cross-file duplicates become references (`see RULE-*`). Host mechanics (the `[Claude]` notes of the Claude adapter, Antigravity specifics) are not part of these lines; they go to the host binding files (`LCM_AI/.agents/hosts/<Host>.md`, Specification target 4).

## 0. Review of Gemini's Pilot (Claude, 2026-12-12 00:00:00)

Sources compared: canonical `LCM_AI/.agents/rules/` (ProposalReviewFlowPolicy 10.3.5, ReviewCommitGovernancePolicy 10.3.2, MethodEfficiencyPolicy 10.2.3) and the Claude adapter projections of the same versions.

Update 2026-12-13 00:00:00 (Claude): RULE-REV-007 follows CRP-405 (LCM method version `M.m`, patch digit per component, release resets the patch digit; canonical ReviewCommitGovernancePolicy 10.8.4).

### 0.1 Normative losses and errors corrected

| Rule | Gemini pilot | Canonical meaning | Fix in section 1-3 |
| :--- | :--- | :--- | :--- |
| `RULE-LCM-001` | drops "no immediate file changes or commits"; drops "governed tools only" | both normative | restored |
| `RULE-LCM-002` | restates the state machine | rule is about automatic BCR at every review gate, exact target, cohort sync, at most one open cohort, implied cohort handling (CRP-346), `DOIT` never crosses Gate 2 | rewritten |
| `RULE-LCM-007` | `rejected` = roll back "uncommitted working-tree edits"; flow switches dropped | `rejected` rolls back to the pre-CRP baseline; the flow switch list is normative | corrected |
| `RULE-LCM-016` | `do` runs "to `verified`" | `do` = DOIT to Gate 2; `COMPLETE` on a `completed` item commits only the remaining repos | corrected |
| `RULE-LCM-030` | parts (5) state schema and (6) "never on the AI's own initiative" dropped; GoodNight closing line dropped | all normative | restored |
| `RULE-LCM-031` | part (4) dropped | continuity information removed only by explicit operator deletion or verified acceptance | restored |
| `RULE-REV-005` | drops CR record and receipt file pattern | `change_requests.json`, `REVIEW-<Repo>-<Timestamp>.json` | restored |
| `RULE-REV-007` | version-alignment exemption cited as `RULE-DOC-013` | exemption is `RULE-REV-007` (4) (BUG-342); `RULE-DOC-013` is about non-core repo versions | corrected |
| `RULE-REV-008` | typo `-.agents\rules\`; baseline hierarchy and fallback provenance dropped | Macrium primary, explicit local `BaseCommit` fallback, rules snapshot recorded | corrected |
| `RULE-REV-011` | drops `Make-Admin`, hidden state, audit of non-admin attempts | normative | restored |
| `RULE-REV-012` | "MUST mount today's newest" | remount or notify; never relaunch while the recorded window is open; refresh in place; same review = same compare roots | corrected |
| `RULE-REV-013` | invents `git status --porcelain`; drops `-DiscardChanges` | "modifications or markers" | corrected |
| `RULE-EFF-001` | list incomplete (`data/artifacts`, proposal JSON, host logs) and adds `*.sql` | `*.sql` projections belong to `RULE-EFF-002` | corrected |
| `RULE-EFF-006` | "see `RULE-EFF-004`" | reserved, no pointer | corrected |
| `RULE-EFF-007` | drops interactive vs Session 0 distinction and HTTP fallback | normative | restored |
| Header | `Authors: Rolf, LCM_AI Governance` / `LCM_AI Engine` | operator first, then the AI hosts that wrote the text | corrected |

### 0.2 Open for the format decision (Implementation Plan step 2)

1. Frontmatter: Specification target 3 requires `globs:` and `paths:` with the same patterns. Gemini wrote `globs: "*"` and `paths: "**/*"`, which are different patterns. For always-active files Claude Code loads a rule file without `paths:` unconditionally; whether to omit `paths:` there or to repeat `"*"` is a format decision.
2. Line length: several rules (`RULE-LCM-002`, `-030`, `RULE-REV-001`, `-008`) do not fit one line without losing normative parts; the pilot allows 2-3 sentences for those.
3. Authorship: the Specification assigns the pilot to Claude, starting from the Claude projection. This draft merges Gemini's text with that projection; both hosts are named.

---

## 1. Compact `ProposalReviewFlowPolicy.md` (`RULE-LCM-001` .. `RULE-LCM-034`)

```markdown
---
name: ProposalReviewFlowPolicy
description: Compact canonical lifecycle, gate, cohort, bundle and session-continuity rules.
globs: "*"
---
# File: ProposalReviewFlowPolicy.md

Module: ProposalReviewFlowPolicy  
Purpose: Compact normative rules for LCM proposal intake, lifecycle states, gates, cohorts, bundles and session continuity.  
Path: .agents/rules/ProposalReviewFlowPolicy.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-12 17:44:14

## Lifecycle

| state | actions | next |
|:---|:---|:---|
| `suggested` | edit, do, hold, withdraw, supersede | in_progress, held, withdrawn, superseded |
| `in_progress` | edit, verify, hold, reset, withdraw, supersede | verified, held, suggested, withdrawn, superseded |
| `verified` | bcr, reopen, hold, supersede | in_review, in_progress, held, superseded |
| `in_review` | complete, commit, reject, reopen, hold | completed, rejected, in_progress, held |
| `completed` | push, hold, reinstate | pushed, held, revision |
| `held` | continue, edit, withdraw | recorded `resume_state`, withdrawn |
| `pushed` | view, reinstate | revision |
| `withdrawn`, `rejected`, `superseded` | view | terminal |

## Rules

- **RULE-LCM-001**: In LCM mode every idea or question MUST become a `suggested` proposal only (no immediate file change or commit), registered in `LCM_Inventory/data/proposals/proposals.db` through the governed tools; structural CRPs and BUGs MUST have a Gate 0 Contract (`RULE-GOAL-002`) before the planning boundary.
- **RULE-LCM-002**: Every CRP/COH review gate MUST run BCR for the exact resolved target (one `CRP`/`BUG` or `COH-<prime>`, no fallback) and MUST NOT complete without a matching disposition or recorded authorized bypass; a cohort syncs all members first, fails closed per member, gets one BCR; at most one open cohort; `DOIT` MAY cross Gate 1, MUST NOT cross Gate 2; an implied cohort takes only `verified` / `in_review` items, `in_progress` items are put to the operator (`do` / ride as WIP / `hold`).
- **RULE-LCM-003**: `review_granularity` is `tight` (default, one stop per proposal; every push resets it) or `coarse` (one BC5 stop per batch); an open review window MUST be refreshed in place, never duplicated.
- **RULE-LCM-004**: Every governed repo and the root container MUST get BCR visual review (`FollowSymLinks`, single session) before commit; `LCM_Inventory` `data/`, `logs/`, `scratch/` evidence is exempt (peek only), `tools/`, `modules/`, `docs/`, `tests/`, `Cmd/` are not.
- **RULE-LCM-005**: After an accepted target-repo commit, `LCM_Inventory` MUST be updated and committed immediately; every `PUSH` MUST run a non-mutating lockstep preflight whose failure blocks the cohort.
- **RULE-LCM-006**: `LCM OFF` (back via `LCM ON`) and `Testing OFF` (deep tests deferred to pre-push; syntax and fast checks still run; a deferred failure aborts the push and spawns a BUG in DOIT) are the only relief switches; every push resets both to ON.
- **RULE-LCM-007**: Status MUST be single-dimensional (`state` + `state_reason`, flat states above); dispositions are markers (`BUG`, `held`, `approved`); flow switches: `-DOIT`, `-Force` (Gate 2 emergency, `RULE-REV-001`), `-Immediately` (recorded reason, ends at Gate 2), `-MinimalTests`, `-Coarse`/`-Tight`, `LCM OFF`, `Testing OFF`, `ADMINMODE` (per-tool elevation criterion; naming conflict with `RULE-REV-011`, see audit C1); `withdraw` makes zero reverts, `reject` rolls back to the pre-CRP baseline; plans and walkthroughs live in the bundle (`RULE-LCM-009`).
- **RULE-LCM-008**: A `BUG` MUST run in DOIT (bundle, implement, verify, no Gate 1 pause) and MUST halt at Gate 2 on `verified`; Gate 2 bypass only by explicit `IMMEDIATELY`/`FORCE` or the critical-loop exception within 2 attempts, justified in bundle and ledger.
- **RULE-LCM-009**: A CRP bundle MUST be `LCM_Inventory/docs/Proposals/<nnn>_CRP-[Slug]/` with `Specification <ID>.md`, `Implementation Plan <ID>.md`, `Walkthrough <ID>.md` (legacy names for bundles closed before CRP-359; resolver tries the new name first; `<nnn>` = ledger id, zero-padded >= 3) and metadata `CRP-ID`, `Title`, `Scope`, `Version`, `Affected-Repos`, `Status`, `Priority` (0-10), `App-ID`.
- **RULE-LCM-010**: A self-discovered defect in a permanent tool, script, module or UI MUST be registered as a BUG with bundle and fixed in DOIT (Gate 2 binding); no silent hotfix; version alignment corrections are never registered (`RULE-REV-007` (4)).
- **RULE-LCM-011**: A BUG bundle MUST be `docs/Proposals/<nnn>_BUG-[Slug]/` (shared counter) with frontmatter `Bug-ID`, `Scope`, `Version`, `Affected-Repos`, `Severity`, `Status`, `Root-Cause`.
- **RULE-LCM-012**: Every non-bug proposal MUST have a standalone specification linked by `bundle_id`; a missing specification or YAML block MUST NOT fail a transition (the tooling scaffolds and fills it); unresolvable conflicts halt for operator triage.
- **RULE-LCM-013**: Every `PUSH` MUST run `Update-Gemini.ps1` first (rules export of all 21 files, Drive mirror), commit the export changes, then push; a direct `git push` bypassing `Invoke-LCM_Push.ps1` is prohibited.
- **RULE-LCM-014**: A CRP is born `suggested`; at Gate 1 the bundle is scaffolded, registered and the plan presented, then work MUST halt unconditionally (no source, script, config or test change unless `IMMEDIATELY`/`FORCE`); `Proceed` -> `in_progress` with checkpoints, `do` -> `in_progress` + DOIT; only the specification needs formal acceptance, recorded in the ledger (operator, timestamp, path, scope).
- **RULE-LCM-015**: Intake `CRP:` -> `suggested`, halt at Gate 1; `BUG:` -> DOIT to Gate 2; priority 0-10 orders batches and never bypasses Gate 2.
- **RULE-LCM-016**: `Proceed` = exactly one state step; `do` = DOIT to Gate 2; `COMPLETE <item|repo|cohort|ALL>` = review completion and local commit of every changed governed repo (others as obligations, origin last; on a `completed` item only the remaining repos), list changed files and scope amendments first, never push; `PUSH` = completed cohort with `LCM_Inventory`, any missing, remote-less or not-ahead member blocks all, modes reset to ON.
- **RULE-LCM-017**: Implicit PROCEED only for a critical system or transport BUG that is within capability, needs no redesign and has net positive impact; after two failed attempts MUST halt, report raw evidence, mark the item and yield.
- **RULE-LCM-018**: Batches MUST be segmented so each item reaches a stable, verifiable state before the next.
- **RULE-LCM-019**: `Workon: A<#>` sets the inherited `app_id`, `Workon: Architecture`/`Base` clears it; `COMPLETE` absorbs decisions into the tripartite docs under `## App: #`; multi-App BUGs declare `primary_app`/`affected_apps` and complete only with all their tests green.
- **RULE-LCM-020**: Bundles stay in the working tree until push; on push `commit_sha` and `github_url` are recorded and the bundle directory is purged; retrieval from disk, `git show <sha>:<path>`, or legacy flat paths.
- **RULE-LCM-021**: Any tool, trampoline, alias or parameter change MUST update `macro-definitions.md` in the same increment; bare words are the primary syntax, `@` an alias; no obsolete primaries.
- **RULE-LCM-022**: One comprehensive edit per file per turn; a file with an unreviewed pending diff MUST NOT be edited again; `files.autoSave` stays off.
- **RULE-LCM-023**: `-MinimalTests` = one cycle of fast hygiene checks (AST, compile, UTF-8 and line endings, English), then auto-reset to full; recorded as `state: completed` with `test_scope: minimal` in the ledger, `cm_activity.log` and the review receipt.
- **RULE-LCM-024**: Before `verified`, Gate 2 or handoff every changed file MUST pass the syntax gate (`InvariantRules.md`) and relevant unit tests; no readiness claim from visual inspection.
- **RULE-LCM-025**: Bundles are absorbed into the baseline docs on push; further work reopens the same ID at `suggested`; a semantic specification change restarts affected CRPs at `suggested` with delta-only review and testing.
- **RULE-LCM-026**: Control Hub actions MUST target exactly one explicit `CRP`, `COH` or `workspace`; cohort actions evaluate all members before mutation (all-or-nothing); one open cohort; `-Force` and `-Immediately` stay distinct; UI parity including `Complete ITEM`.
- **RULE-LCM-027**: Changes MUST stay within the accepted Gate 0 clauses; deficient neighbours are used as-is or proposed separately; no speculative test cascades.
- **RULE-LCM-028**: A question is only answered (see `InvariantRules.md` question-response).
- **RULE-LCM-029**: An ambiguous boundary halts with alternatives and trade-offs (see `InvariantRules.md` boundary-ambiguity).
- **RULE-LCM-030**: (1) Session continuity is host-neutral in `.agents/` (`ACTIVE_CONTEXT.md`, `ACTIVE_SESSION.md`, `LEARNED_ADVICE.md`; per-CRP evidence only in bundles); host memory holds pointers only, disk wins; each host writes only its own session block; no concurrent host work. (2) After GoodNight the workspace is Quiescent and synthetic turns stay silent. (3) GoodNight ends with `Good Night completed at <ts>. Session is Quiescent.` (4) The first reply to GoodMorning states `Good Morning! Resuming from Good Night at <ts> (Gap: X.X h).`, reflects per-host activity and names attention items. (5) Session state schema: section 1 workspace tooling, section 2 one block per host with fixed fields (Status, ID, Last Activity, Current Task, Next Step, Open Operator Decisions, Attention Items), section 3 from the ledger; GoodMorning checks and starts the DO front-end. (6) GoodMorning and GoodNight run by the operator or on explicit operator instruction, never on the AI's own initiative.
- **RULE-LCM-031**: Absorbed items belong to the CRP: operator remarks quoted under `## Absorbed Operator Remarks` and removed from `ACTIVE_CONTEXT.md` immediately; learned advice marked `[RECOGNIZED: CRP-XXX]` (stays binding) and deleted only when a test, gate or rule guarantees it; continuity information is otherwise removed only by explicit operator deletion or on verified acceptance of a CRP/BUG.
- **RULE-LCM-032**: Never report FIXED without (a) code parsed or compiled, (b) tests 100 %, (c) rules, index and matrix synced, (d) UI/CLI/macro parity; repair the governing policy in the same change set; disclose every incomplete dimension.
- **RULE-LCM-033**: UI-to-daemon, transport and lifecycle errors follow `RULE-EFF-010`.
- **RULE-LCM-034**: See `RULE-SUB-008`.
```

---

## 2. Compact `ReviewCommitGovernancePolicy.md` (`RULE-REV-001` .. `RULE-REV-014`)

```markdown
---
name: ReviewCommitGovernancePolicy
description: Compact canonical BC5 review gating, commit, versioning and ADMINMODE rules.
globs: "*"
---
# File: ReviewCommitGovernancePolicy.md

Module: ReviewCommitGovernancePolicy  
Purpose: Compact normative rules for Gate 2 visual review, commit gating, version increments, baseline management and ADMINMODE authorization.  
Path: .agents/rules/ReviewCommitGovernancePolicy.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-12 17:44:14

## Rules

- **RULE-REV-001**: Every commit of code, config, tools, modules, structural assets or docs in a governed repo MUST have a prior BC5 Gate 2 disposition (`completed` / `completed_with_edits`) via BCR; Gate 2 is non-circumventable by default, also for BUGs in DOIT; exceptions only (1) explicit `IMMEDIATELY`/`FORCE` or (2) a critical flow-impeding BUG/loop under `-MinimalTests` within 2 attempts, both logged in bundle and CM ledger, never waiving syntax, language rules or `Test-RepoReadiness.ps1`; `RULE-EFF-001` artifacts are exempt; BCompare decides materiality (left pane read-only, live-pane edits = accepted with changes, raw-byte/EOL/whitespace diffs never count); headless fallback: unified console diff plus `Walkthrough` evidence.
- **RULE-REV-002**: `Completed with Edits` MUST pass `Test-RepoReadiness.ps1` without new violations and then counts as `completed` (under `-MinimalTests`: `test_scope: minimal`).
- **RULE-REV-003**: `rejected` or `held` MUST halt the pipelines; commit or push only with an explicit forced override.
- **RULE-REV-004**: `RULE-REV-001` .. `003` override any general "all commands permitted", auto-execute or background policy, including host permission allowlists.
- **RULE-REV-005**: Each disposition MUST be recorded (timestamp, reviewer, HEAD SHA, notes) in `LCM_Inventory/logs/cm_activity.log`, `LCM_Inventory/data/reviews/REVIEW-<Repo>-<Timestamp>.json`, the CR record `LCM_Inventory/data/change_requests.json` and, for structural changes, against the Gate 0 exit criteria.
- **RULE-REV-006**: On reaching Gate 2 the agent MUST launch BCR and end its turn without further tool calls; `Proceed` then = `in_review` -> `completed` with local commit and version per `RULE-REV-007`; `PUSH` is the only remote push.
- **RULE-REV-007**: The LCM method version is `M.m` (authority `LCM_AI/.agents/version.json`, now `10.8`); every versioned component of the LCM core (`LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Tools`, tools included) MUST declare `M.m.p`, `p` per component; a commit raises `p` once only for changed components and never changes `M.m`; a release (`+0.1.0`) moves every component to `M.m+1.0`, a major (`+1.0.0`) to `M+1.0.0`; exempt: scratch, administrative data, temporary tests and prototypes, proposal bundles, templates, top-level format versions; non-core repos per `RULE-DOC-013`; enforced by `Assert-LcmPackageVersion`; update DOX headers, specs, README/manifests; version in commit message and receipt; (4) version alignment corrections MUST NOT be registered as CRP/BUG and ride with the change set that needs them.
- **RULE-REV-008**: BC5 sessions MUST use `<FollowSymLinks Value="True"/>` in a single window; primary baseline = BCR, live `Git_Repositories` vs mounted Macrium image `<MountedDrive>:\Git_Repositories` (`_LCM` profile); fallback only where Macrium is unavailable = left pane from the explicit local `BaseCommit` with junction paths replaced by a recorded rules snapshot (repo, path, SHA, selection source); filters MUST NOT exclude `.agents\rules\`.
- **RULE-REV-009**: A finding that changes the durable review contract MUST be told to the operator before claiming completion, and this policy, `AGENTS.md` and the cross-reference updated in the same change set (`RULE-AUTH-002`).
- **RULE-REV-010**: No Gate 2 review or commit gating without prior mechanical parsing (`InvariantRules.md` syntax gate, incl. Go) and unit tests recorded in `Walkthrough <ID>.md`.
- **RULE-REV-011**: Rule changes require `ADMINMODE = true` (member of `S-1-5-32-544`, independent of elevation; hidden state; `Make-Admin -Mode On|Off` for eligible users only); non-admin attempts are audited; review submission enforces it for staged rule paths and logs user, SID, CRP, paths.
- **RULE-REV-012**: Review launchers MUST NOT kill or force-single operator BC windows or poll titles intrusively; MUST NOT silently reuse an older mounted baseline when a newer completed `.mrimgx` from today exists (remount, or notify date, file, drive); remount only when the image changed; never relaunch while the recorded review window is open (refresh its `_LCM` tab instead); same review = same compare roots.
- **RULE-REV-013**: Before dismounting a baseline drive (`F:` .. `I:`) mounted repos MUST be checked for modifications or markers; if found, interactive `[Y]/[N]`, non-interactive fail closed unless `-Force` / `-DiscardChanges`.
- **RULE-REV-014**: Ad-hoc `BCompare.exe` calls, custom diff scripts, Git-based or single-repo comparisons are prohibited; the only valid comparison is BCR at workspace root with the `_LCM` profile; if today's backup is not mounted, run BCR to mount or halt.
```

---

## 3. Compact `MethodEfficiencyPolicy.md` (`RULE-EFF-001` .. `RULE-EFF-010`, `RULE-ENV-003`)

```markdown
---
name: MethodEfficiencyPolicy
description: Compact canonical rules for mechanical artifacts, bookkeeping, DOIT velocity, gate order, search, tool discovery and diagnostic triage.
globs: "*"
---
# File: MethodEfficiencyPolicy.md

Module: MethodEfficiencyPolicy  
Purpose: Compact normative rules for auto-accepted artifacts, zero test cascades, DOIT execution, gate short-circuiting, indexed search, tool catalog discovery, path safety and 5-stage triage.  
Path: .agents/rules/MethodEfficiencyPolicy.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-12 17:44:14

## Rules

- **RULE-EFF-001**: Auto-accepted mechanical artifacts (no review gate): `**/data/artifacts/**`, `**/scratch/**`, `LCM_Inventory/data/inventory.json`, `LCM_Inventory/docs/INVENTORY_DASHBOARD.md`, `LCM_Inventory/data/baselines/*.json`, `LCM_Inventory/logs/*.log`, `*_Inventory/data/subsystem_inventory.json`, `*_Inventory/docs/SUBSYSTEM_DASHBOARD.md`, `*_Inventory/logs/*.log`, `*_Inventory/data/proposals/*.json`, `**/out/test_results.json`, routine test output, host log folders (`.copilot/Logs/*.log`, `.agents/logs/*.log`).
- **RULE-EFF-002**: Changes to those artifacts MUST NOT trigger tests or validation cycles; bookkeeping (those artifacts, SQL ledger projections `*_Inventory/data/**/*.sql`, ledger consistency checks) MUST NOT abort a commit, push or lifecycle step (warn and correct mechanically); administrative data MUST be committed with every commit of its repository, and no gate or hook may block it.
- **RULE-EFF-003**: `inventory.json`, `INVENTORY_DASHBOARD.md` and baseline snapshots MUST NOT be hand-edited; only `Invoke-LCM_Audit.ps1` and `Create-LCM_Baseline.ps1` write them.
- **RULE-EFF-004**: In DOIT, tool operations and edits run directly without planning pauses or per-tool confirmations up to Gate 2 BCR, never past it; the normal `Proceed` cycle keeps its checkpoints; direct execution needs a Gate 0 Contract.
- **RULE-EFF-005**: Gates MUST run tiers in order (Structure -> Formatting -> GovernanceLinks -> ElevationConsistency -> DocumentationFabric -> PesterSuite), abort on the first structural failure, and never dispatch tests whose prerequisites are known to be missing.
- **RULE-EFF-006**: Reserved.
- **RULE-EFF-007**: File-name search MUST use `es.exe` (preferably `LCM_Inventory/tools/Search-Everything.ps1`); direct `es.exe` only in interactive desktop sessions, not in Session 0 or scheduled tasks; wrapper fallback `es.exe` -> Everything HTTP (8080) -> scoped `Get-ChildItem`; content search `es.exe content:` when the index is healthy, else `rg.exe`.
- **RULE-EFF-008**: Tool discovery MUST query `LCM_Inventory/data/tools/tools.db` first (`Show-ToolIntents.ps1`; `config/tool_catalog.json` as transition fallback); no broad unindexed grep across `.ps1/.psm1/.cmd` for signatures.
- **RULE-EFF-009**: Each tool call needs an atomic goal; commands are resolved via `config/tool_intents.json`, the catalog or the database, never by reading tool source; logs record name, arguments, outcome only.
- **RULE-EFF-010**: Execution, daemon or UI-to-daemon failures MUST follow the 5-stage triage (context whodunit -> dispatch/transport on `127.0.0.1:9876` -> handler execution -> procedural/lifecycle correctness -> architectural escalation: stop and report); no speculative loops; stop after attempt 2.
- **RULE-ENV-003**: No speculative `..` paths; anchor to `$PSScriptRoot`, `LCM_Inventory/DoT/` trampolines, or an explicit `Resolve-Path` / `Test-Path` preflight.
- Enforcement: readiness runners treat logs and `out/` as non-invalidating; audit syncs may commit as `chore(audit)` / `chore(telemetry)`; direct execution applies under DOIT only, outside DOIT the Gate 1 (`RULE-LCM-014`) and Gate 0 (`RULE-GOAL-002`) pauses stay binding.
```

---

## 4. Size Measurement

| Policy file | Canonical (2026-12-12 00:00:00) | Claude projection | Gemini pilot | This pilot |
| :--- | :---: | :---: | :---: | :---: |
| `ProposalReviewFlowPolicy.md` | 70.7 KB | 15.7 KB | 8.6 KB | 10.5 KB |
| `ReviewCommitGovernancePolicy.md` | 21.4 KB | 6.3 KB | 3.9 KB | 4.8 KB |
| `MethodEfficiencyPolicy.md` | 12.6 KB | 4.5 KB | 3.1 KB | 3.8 KB |
| **Subtotal** | **104.7 KB** | **26.5 KB** | **15.5 KB** | **19.1 KB (-82 %)** |

- Gemini's "current size" column (~42 / ~22 / ~13 KB, -78 %) understated `ProposalReviewFlowPolicy.md` by 29 KB; values above are measured file sizes, the pilot sizes are the measured code blocks.
- This pilot (code blocks, frontmatter and header included) is 3.6 KB larger than Gemini's because of the restored normative parts, and 7.4 KB smaller than the Claude projection.
- Extrapolation for exit criterion 1 (<= 60 KB always loaded): the always-loaded tiers are 219 KB today; at the ratio of this pilot the target is reachable only if `macro-definitions.md` (24.5 KB) and `AnalysisGovernancePolicy.md` (15.7 KB) are compacted as strongly as the three pilot files.
