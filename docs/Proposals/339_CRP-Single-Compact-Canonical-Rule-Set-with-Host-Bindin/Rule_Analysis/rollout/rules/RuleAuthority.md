---
name: RuleAuthority
description: Authoritative governance hierarchy, single source of truth, and mandatory rule matrix synchronization policy.
globs: "*"
---
# File: RuleAuthority.md

Module: .agents/rules/RuleAuthority.md  
Purpose: Compact canonical rules of RuleAuthority (CRP-339); rationale: docs/Rules/RuleAuthority.md.  
Path: LCM_AI/.agents/rules/RuleAuthority.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.4  
Content-Since: 10.8.4  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-AUTH-001** `LCM_AI\.agents\rules\` is the single rule text for every AI host (Claude Code, Antigravity, Gemini, VS Code, Cursor); no fork, copy or projection without an approved CR. Hosts read it directly (Claude Code through the relative symlink `.claude/rules`, the other hosts through `.agents`); host mechanics live only in one binding file per host, `LCM_AI/.agents/hosts/<Host>.md`, keyed by rule ID and never loaded as rules by another host; rationale, history and examples live non-normative in `LCM_AI/docs/Rules/<Policy>.md`. Every host follows the host-neutral session continuity of RULE-LCM-030 (`.agents/ACTIVE_SESSION.md`, `ACTIVE_CONTEXT.md`, `LEARNED_ADVICE.md`); host memory holds pointers only.
- **RULE-AUTH-002** A rule change or new rule MUST, in the same change set, update: `AGENTS.md` quick reference; `LCM_AI/docs/LCM-Rules-Cross-Reference.md`; the host binding files (`.agents/hosts/<Host>.md`) and host entry points (`CLAUDE.md`, `AGENTS.md`, `GEMINI.md`) where they name the rule; `Content-Since` of the changed file (`lcm_rule_drift.py --update-hashes`); and verify link visibility (`.agents` and `.claude/rules` relative symlinks, RULE-REV-008 (7)) with `LCM_Inventory/tools/Test-LCMRuleHealth.ps1`.
- **RULE-AUTH-003** Gate 0 Contract and traceability are defined only by GoalFirstDesignPolicy; no other rule may redefine a conflicting target state or bypass.
- **RULE-AUTH-004** Tri-tier rule architecture (logical tiers in the one folder `.agents/rules/`): process (always active: RuleAuthority, GoalFirstDesignPolicy, ProposalReviewFlowPolicy, ReviewCommitGovernancePolicy, AnalysisGovernancePolicy, DecisionCascadeGovernancePolicy, RepositoryContextPolicy, ElevationPolicy, SubsystemGovernancePolicy, macro-definitions); quality (always active: InvariantRules, LanguagePolicy, DocumentationStandardsPolicy, MethodEfficiencyPolicy); lang (path-scoped; language rules take precedence over generic quality defaults: PowerShellStandardsPolicy/PowerShellRules, PythonRules, GoRules, CMDRules, JsonRules, DisplayStandardsPolicy). Always-active files carry `globs: "*"` and no `paths:`; path-scoped files carry `globs:` and `paths:` with the same workspace-relative patterns (`**/...`; no drive, absolute or repository prefix), so every host and every opened root loads them alike.
- `@RULEAUTH` activates and validates this policy.
