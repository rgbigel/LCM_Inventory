# Walkthrough: CRP-412 - Rule files state the LCM version since which their rule text is unchanged

Module: docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Walkthrough CRP-412.md
Purpose: Path taken and test evidence of CRP-412.
Path: LCM_Inventory/docs/Proposals/412_CRP-Rule-files-state-the-LCM-version-since-which-their/Walkthrough CRP-412.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Verified
Date: 2026-12-19 20:31:52

---

## 1. Path Taken

- Operator choice 2026-12-19 00:00:00 (next item: CRP-412); set to in_progress. ADMINMODE on (actor rgbig).
- The value is the file's own `Version` at the oldest revision with the same rule text (Specification: "names the LCM
  version since which the rule text is unchanged"; `Version` is the component version per RULE-REV-007).
- Header layouts changed over the history (HTML comment blocks, no `---` separator before 2026-11-14 00:00:00): `rule_body`
  skips them. Check of the most frequent boundary (0b5b6f2, 2026-11-14 00:00:00, an end-of-day commit): LanguagePolicy's rule
  text really changed there (rule IDs `RULE-LANG-001..005` added), no header artifact.
- Enforcement of a missing line only after the fill: otherwise the new check would have refused every LCM_AI commit
  until the fill, including the pending BUG-420.
- RULE-LCM-022: the fill touches both `macro-definitions.md` files, which carried the unreviewed BUG-420 change; the
  fill waited for its acceptance (operator 2026-12-19 00:00:00 "accept 420, then continue with the fill").
- Before the BUG-420 commit `--update-hashes` set Content-Since of the two DocumentationStandardsPolicy files (text
  changed by RULE-DOC-003 item 3) and the hash row, so the drift check of that commit passed.
- Line-break style: the inserted line takes the trailing blanks of the `Version:` line (Markdown header style).

## 2. Test Evidence

| Check | Result |
|:---|:---|
| `test_lcm_rule_drift.py` | 5/5 (rule text across header layouts, fill from a test history: text change in 7.0.0 then header-only change -> 7.0.0, unchanged to the first revision -> `<= 7.0.0 (...)`, maintenance against HEAD: header-only keeps, text change expects the Version and `--update-hashes` sets it, missing line only for new files) |
| flake8 gate set, `py_compile` | clean |
| `lcm_rule_drift.py --fill-content-since` | 42 files filled, 21 hash rows rewritten, no drift |
| `Test-LCMRuleHealth.ps1` | 11/11 repositories in compliance |
| Rules Explorer render | Current; the rule texts show the new header line |

## 3. Fill Report (Content-Since, evidence = oldest revision with the same rule text)

| File | Content-Since | Evidence |
|:---|:---|:---|
| `.agents/rules/AnalysisGovernancePolicy.md` | 10.8.2 | 39fdd83 2026-12-14 00:00:00 .agents/rules/AnalysisGovernancePolicy.md |
| `.agents/rules/CMDRules.md` | 7.0.0 | 70ae8c5 2026-08-29 .agents/rules/CMDRules.md |
| `.agents/rules/DecisionCascadeGovernancePolicy.md` | 10.8.2 | 39fdd83 2026-12-14 00:00:00 .agents/rules/DecisionCascadeGovernancePolicy.md |
| `.agents/rules/DisplayStandardsPolicy.md` | 10.8.1 | 832cbd4 2026-12-19 00:00:00 .agents/rules/DisplayStandardsPolicy.md |
| `.agents/rules/DocumentationStandardsPolicy.md` | 10.8.6 | 02b7578 2026-12-19 00:00:00 .agents/rules/DocumentationStandardsPolicy.md |
| `.agents/rules/ElevationPolicy.md` | 10.2.0 | 0b5b6f2 2026-11-14 .agents/rules/ElevationPolicy.md |
| `.agents/rules/GoalFirstDesignPolicy.md` | 10.2.1 | 0b5b6f2 2026-11-14 .agents/rules/GoalFirstDesignPolicy.md |
| `.agents/rules/GoRules.md` | 10.3.0 | 0b5b6f2 2026-11-14 .agents/rules/GoRules.md |
| `.agents/rules/InvariantRules.md` | 10.8.4 | bf841b0 2026-12-15 00:00:00 .agents/rules/InvariantRules.md |
| `.agents/rules/JsonRules.md` | 10.2.1 | a209685 2026-11-19 .agents/rules/JsonRules.md |
| `.agents/rules/LanguagePolicy.md` | 10.3.0 | 0b5b6f2 2026-11-14 .agents/rules/LanguagePolicy.md |
| `.agents/rules/macro-definitions.md` | 10.8.6 | 832cbd4 2026-12-19 00:00:00 .agents/rules/macro-definitions.md |
| `.agents/rules/MethodEfficiencyPolicy.md` | 10.8.5 | 0ecb194 2026-12-14 00:00:00 .agents/rules/MethodEfficiencyPolicy.md |
| `.agents/rules/PowerShellRules.md` | 10.2.2 | a209685 2026-11-19 .agents/rules/PowerShellRules.md |
| `.agents/rules/PowerShellStandardsPolicy.md` | 10.8.3 | bf841b0 2026-12-15 00:00:00 .agents/rules/PowerShellStandardsPolicy.md |
| `.agents/rules/ProposalReviewFlowPolicy.md` | 10.8.9 | 0327a65 2026-12-15 00:00:00 .agents/rules/ProposalReviewFlowPolicy.md |
| `.agents/rules/PythonRules.md` | 10.2.1 | a209685 2026-11-19 .agents/rules/PythonRules.md |
| `.agents/rules/RepositoryContextPolicy.md` | 10.8.3 | 0ecb194 2026-12-14 00:00:00 .agents/rules/RepositoryContextPolicy.md |
| `.agents/rules/ReviewCommitGovernancePolicy.md` | 10.8.7 | bf841b0 2026-12-15 00:00:00 .agents/rules/ReviewCommitGovernancePolicy.md |
| `.agents/rules/RuleAuthority.md` | 10.8.2 | 0ecb194 2026-12-14 00:00:00 .agents/rules/RuleAuthority.md |
| `.agents/rules/SubsystemGovernancePolicy.md` | 10.2.0 | 0b5b6f2 2026-11-14 .agents/rules/SubsystemGovernancePolicy.md |
| `.claude/rules/lang/CMDRules.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/lang/CMDRules.md |
| `.claude/rules/lang/DisplayStandardsPolicy.md` | 10.8.5 | 832cbd4 2026-12-19 00:00:00 .claude/rules/lang/DisplayStandardsPolicy.md |
| `.claude/rules/lang/GoRules.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/lang/GoRules.md |
| `.claude/rules/lang/JsonRules.md` | 10.6.5 | a209685 2026-11-19 .claude/rules/lang/JsonRules.md |
| `.claude/rules/lang/PowerShellRules.md` | 10.6.5 | a209685 2026-11-19 .claude/rules/lang/PowerShellRules.md |
| `.claude/rules/lang/PowerShellStandardsPolicy.md` | 10.8.7 | bf841b0 2026-12-15 00:00:00 .claude/rules/lang/PowerShellStandardsPolicy.md |
| `.claude/rules/lang/PythonRules.md` | 10.6.5 | a209685 2026-11-19 .claude/rules/lang/PythonRules.md |
| `.claude/rules/process/AnalysisGovernancePolicy.md` | 10.8.5 | 39fdd83 2026-12-14 00:00:00 .claude/rules/process/AnalysisGovernancePolicy.md |
| `.claude/rules/process/DecisionCascadeGovernancePolicy.md` | 10.8.5 | 39fdd83 2026-12-14 00:00:00 .claude/rules/process/DecisionCascadeGovernancePolicy.md |
| `.claude/rules/process/ElevationPolicy.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/process/ElevationPolicy.md |
| `.claude/rules/process/GoalFirstDesignPolicy.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/process/GoalFirstDesignPolicy.md |
| `.claude/rules/process/macro-definitions.md` | 10.8.9 | 832cbd4 2026-12-19 00:00:00 .claude/rules/process/macro-definitions.md |
| `.claude/rules/process/ProposalReviewFlowPolicy.md` | 10.8.10 | 0327a65 2026-12-15 00:00:00 .claude/rules/process/ProposalReviewFlowPolicy.md |
| `.claude/rules/process/RepositoryContextPolicy.md` | 10.6.4 | 6c75833 2026-11-20 .claude/rules/process/RepositoryContextPolicy.md |
| `.claude/rules/process/ReviewCommitGovernancePolicy.md` | 10.8.10 | bf841b0 2026-12-15 00:00:00 .claude/rules/process/ReviewCommitGovernancePolicy.md |
| `.claude/rules/process/RuleAuthority.md` | 10.8.6 | 39fdd83 2026-12-14 00:00:00 .claude/rules/process/RuleAuthority.md |
| `.claude/rules/process/SubsystemGovernancePolicy.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/process/SubsystemGovernancePolicy.md |
| `.claude/rules/quality/DocumentationStandardsPolicy.md` | 10.8.10 | 02b7578 2026-12-19 00:00:00 .claude/rules/quality/DocumentationStandardsPolicy.md |
| `.claude/rules/quality/InvariantRules.md` | 10.8.8 | bf841b0 2026-12-15 00:00:00 .claude/rules/quality/InvariantRules.md |
| `.claude/rules/quality/LanguagePolicy.md` | <= 10.6.4 (history before the move not traced) | 0b5b6f2 2026-11-14 .claude/rules/quality/LanguagePolicy.md |
| `.claude/rules/quality/MethodEfficiencyPolicy.md` | 10.8.6 | 0ecb194 2026-12-14 00:00:00 .claude/rules/quality/MethodEfficiencyPolicy.md |
