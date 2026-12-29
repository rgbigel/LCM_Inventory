# Walkthrough: CRP-339 - Single Compact Canonical Rule Set with Host Bindings

Date: 2026-12-20 15:51:12

## Path Taken

- 2026-12-12 00:00:00 / 13: pilot (`Rule_Analysis/03_CRP-339_Compact_Rules_Pilot_Draft.md`: Gemini draft reviewed, normative
  losses corrected), audit and cross-reference (`Rule_Analysis/01`, `02`).
- 2026-12-20: operator format decision (pilot format, 60 KB target, 2-3 sentences for dense rules, no `paths:` in
  always-active files; workspace-relative patterns for every IDE and model), then rollout and switch.
- Source of the compact text (decision without the operator): the maintained Claude adapter text of 2026-12-20 00:00:00 (drift
  checked against the canonical rules, current with CRP-416), without its `[Claude]` notes and translation
  references; the pilot of 2026-12-13 00:00:00 predates CRP-406 / CRP-412 / CRP-416, so it was the format reference, not the
  text source. Built in `Rule_Analysis/rollout/` (script-generated), then copied.
- No normative loss: the complete former canonical text of every file is kept unchanged in
  `LCM_AI/docs/Rules/<Policy>.md` below a non-normative header (RULE-DOC-008 removal approval by the Gate 0
  contract; RULE-DOC-009: no text dropped, only moved).
- Rule lines changed explicitly (consequence of targets 4 / 5 and exit criterion 4, the adapter model ends):
  `RULE-AUTH-001` (one rule text for every host, binding files, rationale docs; replaces "host adapters are
  sanctioned projections if ..."), `RULE-AUTH-002` (update binding files / entry points and Content-Since instead of
  adapters; check both links), `RULE-AUTH-004` (logical tiers in one folder; frontmatter rule), `RULE-ANA-000`
  (every host reads through links; no adapter comparison), `RULE-DOC-003` (frontmatter with `paths:` for
  path-scoped files; no "adapter projections").
- Language files: patterns now `**/...` in both keys (before `globs: "*.ps1, ..."` = root level only in the
  canonical files, `**/*.ps1` in the adapter).
- Host notes: 48 `[Claude]` notes extracted (raw list `Rule_Analysis/rollout/Claude_extracted_raw.md`), curated into
  `LCM_AI/.agents/hosts/Claude.md` (imported by `CLAUDE.md`). Not carried over, because the mechanics they
  describe are retired: adapter drift check / hash table / mirroring (RULE-AUTH-001, -004, RULE-ANA-000), "Source
  version" citation, `(COVERAGE)` skill / permission candidates (carried into `translation/FINDINGS.md` section
  "Enforcement Candidates"), FINDINGS references F-18 / F-31 / F-33 / F-35 / F-36 / F-45 / F-51 (kept in FINDINGS.md).
  `LCM_AI/.agents/hosts/Antigravity.md` created (RULE-LCM-021 bare-word syntax).
- `macro-definitions.md`: the managed `Show*` section (11.1 KB generated catalog index) is no longer part of the
  always-loaded rule; `Sync-LcmCatalogMacros.ps1` writes it into `docs/Rules/macro-definitions.md`.
- Switch: `LCM_AI/.claude/rules` (adapter folder) replaced by the relative symlink `..\.agents\rules`;
  `translation/CANONICAL_HASHES.md` and `COVERAGE.md` retired; `WORKPLAN.md`, `FINDINGS.md` and
  `NOTE-LineEndings.md` stay (Claude host workplan and register, still needed).
- Tools: `lcm_rule_drift.py` 10.8.6 (link mode: link check + Content-Since), `Sync-LcmCatalogMacros.ps1` 10.8.4
  (target), goodmorning skill (Check 0 through the drift check). Entry points: `CLAUDE.md`, root `AGENTS.md`,
  `LCM-Rules-Cross-Reference.md`, `LCM_AI/docs/Architecture.md`.

## Mapping Table (exit criterion 2)

| Policy | Tier | Old KB | New KB | Normative text | Former full text |
|:---|:---|---:|---:|:---|:---|
| `AnalysisGovernancePolicy.md` | always | 15,5 | 3,4 | `.agents/rules/AnalysisGovernancePolicy.md` | `docs/Rules/AnalysisGovernancePolicy.md` |
| `CMDRules.md` | path | 1,0 | 0,8 | `.agents/rules/CMDRules.md` | `docs/Rules/CMDRules.md` |
| `DecisionCascadeGovernancePolicy.md` | always | 8,0 | 2,2 | `.agents/rules/DecisionCascadeGovernancePolicy.md` | `docs/Rules/DecisionCascadeGovernancePolicy.md` |
| `DisplayStandardsPolicy.md` | path | 18,0 | 3,8 | `.agents/rules/DisplayStandardsPolicy.md` | `docs/Rules/DisplayStandardsPolicy.md` |
| `DocumentationStandardsPolicy.md` | always | 22,9 | 5,8 | `.agents/rules/DocumentationStandardsPolicy.md` | `docs/Rules/DocumentationStandardsPolicy.md` |
| `ElevationPolicy.md` | always | 8,9 | 2,9 | `.agents/rules/ElevationPolicy.md` | `docs/Rules/ElevationPolicy.md` |
| `GoalFirstDesignPolicy.md` | always | 3,9 | 2,2 | `.agents/rules/GoalFirstDesignPolicy.md` | `docs/Rules/GoalFirstDesignPolicy.md` |
| `GoRules.md` | path | 3,6 | 1,5 | `.agents/rules/GoRules.md` | `docs/Rules/GoRules.md` |
| `InvariantRules.md` | always | 9,1 | 4,5 | `.agents/rules/InvariantRules.md` | `docs/Rules/InvariantRules.md` |
| `JsonRules.md` | path | 1,4 | 0,9 | `.agents/rules/JsonRules.md` | `docs/Rules/JsonRules.md` |
| `LanguagePolicy.md` | always | 1,3 | 1,0 | `.agents/rules/LanguagePolicy.md` | `docs/Rules/LanguagePolicy.md` |
| `macro-definitions.md` | always | 27,5 | 4,5 | `.agents/rules/macro-definitions.md` | `docs/Rules/macro-definitions.md` |
| `MethodEfficiencyPolicy.md` | always | 13,6 | 4,5 | `.agents/rules/MethodEfficiencyPolicy.md` | `docs/Rules/MethodEfficiencyPolicy.md` |
| `PowerShellRules.md` | path | 3,9 | 1,2 | `.agents/rules/PowerShellRules.md` | `docs/Rules/PowerShellRules.md` |
| `PowerShellStandardsPolicy.md` | path | 27,4 | 4,9 | `.agents/rules/PowerShellStandardsPolicy.md` | `docs/Rules/PowerShellStandardsPolicy.md` |
| `ProposalReviewFlowPolicy.md` | always | 70,6 | 15,2 | `.agents/rules/ProposalReviewFlowPolicy.md` | `docs/Rules/ProposalReviewFlowPolicy.md` |
| `PythonRules.md` | path | 4,6 | 1,7 | `.agents/rules/PythonRules.md` | `docs/Rules/PythonRules.md` |
| `RepositoryContextPolicy.md` | always | 6,6 | 3,2 | `.agents/rules/RepositoryContextPolicy.md` | `docs/Rules/RepositoryContextPolicy.md` |
| `ReviewCommitGovernancePolicy.md` | always | 25,2 | 8,1 | `.agents/rules/ReviewCommitGovernancePolicy.md` | `docs/Rules/ReviewCommitGovernancePolicy.md` |
| `RuleAuthority.md` | always | 6,4 | 2,8 | `.agents/rules/RuleAuthority.md` | `docs/Rules/RuleAuthority.md` |
| `SubsystemGovernancePolicy.md` | always | 9,0 | 2,6 | `.agents/rules/SubsystemGovernancePolicy.md` | `docs/Rules/SubsystemGovernancePolicy.md` |

## Test Evidence (2026-12-20 15:51:12)

- Exit 1: always-loaded canonical text **62,9 KB** (before 226.5 KB; target 60 KB, **not reached**:
  2.9 KB over); path-scoped 14.9 KB (before 59.1 KB).
- Exit 2: 160 rule IDs defined in the old canonical files (HEAD), 0 missing, 0 defined more than once in the new set.
- Exit 3: `claude -p` fresh session: RULE-GOAL-004 and RULE-LCM-021 present at start, the binding note of RULE-PY-010
  present (import), RULE-PS-016 absent; after reading a `.ps1` file RULE-PS-016 present ("loaded by its paths:
  scope").
- Exit 4: adapter folder replaced by the link; hash table and coverage table retired; `lcm_rule_drift.py`: "[OK]
  .claude/rules is the link to .agents/rules (one rule set); Content-Since consistent"; its tests 5/5.
- Exit 5: `Test-LCMRuleHealth.ps1` exit 0 (LCM_AI in compliance); `Sync-LcmCatalogMacros.ps1 -SubAction Validate`:
  43 macros, no collisions; its tests 10/10; `AGENTS.md`, cross-reference updated; `Update-Gemini.ps1` exports
  `.agents/rules` unchanged in layout (runs at PUBLISH).
- Exit 6: Antigravity loading (`paths:` key, `**/` globs, `.agents/hosts` not loaded as rules): operator's Gate 2
  live test.

## Compaction Pass And Target 6 (2026-12-20 15:57:51; operator: "continue with optimal choices")

- Size to the accepted 60 KB target without changing rule meaning: short frontmatter descriptions (Antigravity loads
  always-active files by `globs: "*"`, not by description), `Module:` = module name, short `Purpose:`; pure
  history citations in parentheses removed (`(CRP-346)`, `(BUG-383)`, `(operator <date>)`; 25 places, 253 bytes;
  the history stays in `docs/Rules`); the host exemption of `timestamp-header-rule` moved to `hosts/Claude.md`;
  `RULE-LCM-009` names the bundle naming once (old names as the exception); the duplicate "`@tsr` retired" (kept in
  the macro table) and the history sentence on the 7 legacy Sync Points removed from the rule text; `RULE-AUTH-001`
  / `-004` (own new wording) tightened. Re-checked: 160 IDs, 0 missing; Content-Since consistent.
- Target 6: Claude's memory (52 entries) sorted: 34 host-neutral working agreements added to `.agents/LEARNED_ADVICE.md`
  through `Save-AllSessionMemory.ps1 -Learn` and accepted by the contributing host (`Invoke-LearnedAdviceReview.ps1
  -Accept`, RULE-CTX-005); 15 already codified (rules RULE-ENV-003, RULE-AUTH-001, RULE-CTX-005, RULE-REV-007,
  RULE-DOC-013; earlier Accepted advice; the completion gate) or Claude mechanics (`hosts/Claude.md`: Edit tool,
  timestamp header, rule edits by instruction); 49 memory files reduced to pointers; 3 pure references stay (workplan
  pointer, DO gateway reference, goals overview). The always-loaded rule text did not grow (advice is read at session
  start by every host, RULE-CTX-005).
- Found at `verify`: `lcm_lifecycle_tables.py` (CRP-398, the lifecycle tables are generated from the rule) parsed the former full text (section `### Reinstating`; first line with four arrows = main path) and stopped on the compact file, so every `verify` failed. Fixed inside this item: the revision route is read from the compact `reinstate` line (same states: `suggested`, `in_progress`), the main path is the arrow line that starts with `suggested` and reaches `pushed`. `--action check`: OK (rule table = rules in place = tables = code); `ProposalLifecycle.Tests.ps1` 52/52; `ControlHubLaunchFilters.test.cjs` 8/9 (known restore-test failure).

## Delta 2026-12-24 00:00:00 (operator, option A: memory into learned advice, Antigravity entry points)

- Target 6 (memory pointers only): the last two Claude memory notes with content (DO gateway, goals overview) reduced to pointers; the DO gateway facts became an Accepted LEARNED_ADVICE entry; all other memory files were already pointers (migrated 2026-12-20 00:00:00).
- Target 4 (host bindings): `LCM_AI/.agents/hosts/Antigravity.md` and root `AGENTS.md` now name the session continuity files (ACTIVE_SESSION, ACTIVE_CONTEXT, LEARNED_ADVICE), the `/learn` route and the pointers-only memory, as `CLAUDE.md` already does for Claude. No rule text changed.
- Learned advice removed by explicit operator deletion (RULE-LCM-031 (4)): the git bash entry (2026-11-17 00:00:00); operator 2026-12-24: Bash is not the standard shell.
