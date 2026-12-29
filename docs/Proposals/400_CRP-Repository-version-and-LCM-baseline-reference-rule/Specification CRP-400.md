# Specification: CRP-400

Module: docs/Proposals/400_CRP-Repository-version-and-LCM-baseline-reference-rule/Specification CRP-400.md  
Purpose: Repository version and LCM baseline reference rule  
Path: LCM_Inventory/docs/Proposals/400_CRP-Repository-version-and-LCM-baseline-reference-rule/Specification CRP-400.md  
Authors: Rolf, Claude  
Version: 10.8.4  
Status: Pushed  
Date: 2026-12-09 22:58:17

```yaml
CRP-ID: CRP-400
Title: Repository version and LCM baseline reference rule
Scope: LCM_AI, Git_Repositories (root AGENTS.md)
Baseline-Version: 10.8.4
Author: Rolf, Claude
Date: 2026-12-09 22:58:17
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 6
App-ID: None
```

---

## 1. Executive Summary & Intent

Operator 2026-12-09 00:00:00 (from CRP-396): the repository versioning convention goes into the relevant rule, because a memory
entry is not stable enough. Cause: in CRP-396 Claude set the new repository Rename_ByContent to the LCM version 10.8.4;
RULE-DOC-005.4 ("DOX headers MUST reference the current active LCM baseline") does not say how the baseline is
referenced and was read as "carry the LCM version".

- Review: this Specification and the rule text (section 3). No Implementation Plan (nothing beyond this Specification).
- Point for the operator: clause 3 of RULE-DOC-013 (a new LCM baseline changes only the reference; the RULE-DOC-005
  arithmetic applies to the LCM core) is Claude's derivation from "the LCM version is only referenced" and from the
  example HaSSD06_Inventory (12.0.0 with baseline 10.8.4). Confirm or correct it at the review.

## 2. Gate 0 Contract

### Target State

- T1 New rule `RULE-DOC-013` "Repository Version and LCM Baseline Reference" in
  `LCM_AI/.agents/rules/DocumentationStandardsPolicy.md` (10.3.1): own version line for every component of a governed
  repository outside the LCM core (new repository `1.0.0`, never the LCM version); only README, Architecture,
  Requirements and Implementation reference the baseline as `Version: 1.0.0 (LCM Baseline: 10.8.4)`.
- T2 `RULE-DOC-005.4` points to RULE-DOC-013 (one clause added, nothing removed).
- T3 Sync per RULE-AUTH-002: root `AGENTS.md` quick reference, `LCM_AI/docs/LCM-Rules-Cross-Reference.md`, Claude
  adapter `.claude/rules/quality/DocumentationStandardsPolicy.md`, adapter hash table; `GEMINI.md` files only point to
  the rules (no change); `Test-LCMRuleHealth.ps1` clean.
- T4 (operator 2026-12-09 00:00:00, option A) Permanent drift check `LCM_Inventory/tools/lcm_rule_drift.py` replacing the lost
  scratch `Test-ClaudeAdapterDrift.ps1`: (1) one adapter file per canonical file, in the RULE-AUTH-004 tier,
  (2) hash table equals the canonical files, (3) adapter `Source:` cites the canonical version, (4) every defined
  rule ID of a canonical file is in its adapter and every mentioned ID exists in the adapter; `--update-hashes`
  rewrites the hash table. Narrow trigger: `Submit-ReviewResult.ps1` runs it only for an LCM_AI commit whose staged
  manifest touches `.agents/rules/`, `.claude/rules/` or the hash table; drift refuses the commit. The RULE-AUTH-001
  [Claude] annotation names the tool. Retired with the adapter copy by CRP-339.

### Invariants and Exit Criteria

- New obligation under a new rule ID (operator decision 2026-11-19 00:00:00); existing rule text kept (RULE-DOC-008).
- Rule health clean; drift check exit 0 and its four planted faults each reported; Markdown gate (UTF-8 without BOM, LF,
  frontmatter).

### Explicit Non-Goals

- No retroactive change of other repositories' versions (they are corrected when touched).
- No change to the push hold of governed repositories outside the LCM core (BUG-389).
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

## 3. Rule Text (as applied)

```markdown
### RULE-DOC-013: Repository Version and LCM Baseline Reference
1. Own version line: Every governed repository outside the LCM core (LCM_AI, LCM_Inventory, LCM_Shared,
   LCM_Supervision, LCM_Tools) carries its own MAJOR.MINOR.PATCH version for all its components (scripts, modules,
   tests, trampolines, configuration samples, AGENTS.md, documents). A new repository starts at 1.0.0. The LCM version
   MUST NOT be used as the version of such a repository or of its components.
2. Baseline reference in the main docs only: README.md, docs/Architecture.md, docs/Requirements.md and
   docs/Implementation.md reference the LCM baseline in their DOX header version field:
   Version: 1.0.0 (LCM Baseline: 10.8.4). All other components carry the plain repository version.
3. Increments: the repository version is incremented for the repository's own changes (RULE-REV-007); a new LCM
   baseline changes only the (LCM Baseline: ...) reference. The major-version arithmetic of RULE-DOC-005 applies to the
   components of the LCM core.
4. Examples: HaSSD06_Inventory/docs/Architecture.md (12.0.0 with baseline 10.8.4); Rename_ByContent (CRP-396).
```

## Live Test

| # | Action | Expected | Gate 0 |
|:--|:--|:--|:--|
| 1 | Completion commit of CRP-400 in LCM_AI (rule files staged) | Review receipt lists "Rule drift check passed for N staged rule path(s) (CRP-400)" | T4 |
| 2 | Completion commit of CRP-400 in LCM_Inventory (no rule files) | No drift check line in that receipt | T4 |
