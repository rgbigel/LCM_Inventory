# Specification: CRP-339

Module: docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Specification CRP-339.md  
Purpose: Replace the per-host rule projections by one compact canonical rule set in `LCM_AI/.agents/rules` (one MUST/MUST NOT line per rule, rationale and examples moved to `docs/`), loaded directly by every AI host, with host mechanics confined to one binding file per host.  
Path: LCM_Inventory/docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Specification CRP-339.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.7.4  
Status: Pushed  
Date: 2026-12-20 15:57:51

```yaml
CRP-ID: CRP-339
Title: Single Compact Canonical Rule Set with Host Bindings
Scope: LCM_AI
Target Scope: LCM_AI/.agents/rules (21 files), LCM_AI/docs (rule rationale), LCM_AI/.agents/hosts (new), LCM_AI/.claude (adapter retired to a junction), AGENTS.md, CLAUDE.md, LCM_AI/docs/LCM-Rules-Cross-Reference.md, rule export and health tools
Affected Version Range: 10.7.4
Impacted Repositories: [LCM_AI, LCM_Inventory, Git_Repositories]
Baseline-Version: 10.7.4
Author: Rolf, Claude
Date: 2026-12-20 15:57:51
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 8
App-ID: None
```

---

## 0. Registration Note

Created and registered by Claude (WORKPLAN D-29) on the operator's decision of 2026-11-16 00:00:00 (convergence question, option A): "keeping the rules short is something both .claude and .agents would profit from"; the low-quality parts of the canonical rules move into the docs. Fallback on trouble: daily Macrium backups, then Git.

## 1. Problem (measured 2026-11-16 00:00:00)

| | Files | Size | Loaded always |
|:---|---:|---:|---:|
| `LCM_AI/.agents/rules` (canonical) | 21 | 264 KB | 14 files, 206 KB (~50k tokens) |
| `LCM_AI/.claude/rules` (Claude projection) | 21 | 71 KB | 57 KB (~14k tokens) |

- The canonical files mix normative statements with rationale, history and examples; their size is the reason a condensed per-host projection exists.
- The projection causes the convergence overhead: baseline pinning, hash register (`CANONICAL_HASHES.md`), re-mapping, drift checks, the `translation/` folder, 43 `[Claude]` annotations scattered over 21 files, and paraphrase risk (two texts for one rule).
- Rule fixes are asymmetric: only one host edits `.agents/rules`.

## 2. Gate 0 Contract (RULE-GOAL-002)

- **Target State**:
  1. `LCM_AI/.agents/rules` is the only rule text for every AI host: each rule is one compact normative line (MUST / MUST NOT, rule ID kept), host-neutral.
  2. Rationale, history, examples and explanations live in `LCM_AI/docs/` (proposal: `docs/Rules/<PolicyName>.md`), linked by rule ID; nothing normative there.
  3. Each canonical file carries both frontmatter keys: `globs:` (Antigravity) and `paths:` (Claude Code) with the same patterns.
  4. Host mechanics live in one binding file per host, keyed by rule ID, same structure for all hosts (proposal: `LCM_AI/.agents/hosts/Claude.md`, `LCM_AI/.agents/hosts/Antigravity.md`); referenced from the host entry point (`CLAUDE.md`, `AGENTS.md`), not loaded as rules by the other host.
  5. `LCM_AI/.claude/rules` is a junction to `LCM_AI/.agents/rules` (no copy); `.claude/` keeps only host plumbing (settings, hooks, skills) that calls shared LCM tools.
- **Invariants**:
  - No normative content is lost: a mapping table (old section -> compact rule line or docs location) is part of the Walkthrough; RULE-DOC-008 removal approval is given by this contract, RULE-DOC-009 comment preservation applies to the moved text.
  - Rule IDs stay stable (1:1); no new or retired rule without an explicit line in this CRP.
  - Rule changes under ADMINMODE (RULE-REV-011) and BCR (RULE-REV-001); same route for every host.
  - Binding core invariant: "Cause no havoc: ask rather than invent or infer, and avoid unnecessary complexity."
- **Exit Criteria**:
  1. Always-loaded canonical rule text <= 60 KB (target; operator may adjust after the pilot).
  2. Every rule ID of the current baseline is present exactly once in `.agents/rules`; mapping table complete.
  3. Fresh session tests: Antigravity loads the rules unchanged in behaviour; Claude (`claude -p`) loads the always-on rules and a path-scoped language rule through the junction.
  4. `CANONICAL_HASHES.md`, the drift check and the Claude projection files are retired; `translation/` holds nothing that is still needed.
  5. `AGENTS.md` quick reference, `LCM-Rules-Cross-Reference.md`, `Update-Gemini.ps1` export and `Test-LCMRuleHealth.ps1` match the new layout (RULE-AUTH-002).
  6. Antigravity loading (unknown `paths:` key, ignoring `.agents/hosts/`) is checked in the operator's Gate 2 live test; if Antigravity rejects or ignores the rules, the repair is decided in that review (operator 2026-11-16 00:00:00).
- **Explicit Non-Goals**: no change of rule meaning (any semantic change is a separate CRP or an explicit line here); no change of the lifecycle or tools beyond the export/health/loading wiring; no work before the open cohort (CRP-331..336) is completed.

## 3. Procedure

See `Implementation_Plan.md` (moved there 2026-11-16 00:00:00; the Specification states what, the plan how).

## 4. Open Points

- Location and naming of the rationale docs (`LCM_AI/docs/Rules/` proposed). DONE 2026-12-20: `LCM_AI/docs/Rules/<Policy>.md`.
- Who writes which part: pilot by Claude; canonical edits require ADMINMODE (operator account).
- `Update-Gemini.ps1` exports "21 files": does the Gemini mirror need the docs part too? DONE 2026-12-20: no; the rationale is non-normative, the export stays the 21 rule files.
- Hooks (operator Gate 2 review 2026-11-20 00:00:00, item 1: "should hooks not be consolidated so they also work in
  Antigravity?"): per target 5 every hook's logic becomes a shared LCM tool, the host hook file only a thin
  binding. Cases today: `.claude/hooks/invoke_claude_eol_hook.py` (line endings), `.claude/hooks/
  invoke_claude_session_title_hook.py` (BUG-384; the session title is a Claude Code feature, Antigravity has no
  known equivalent). Whether Antigravity offers hook points is checked in this CRP.

- Changes to carry into the compact rule set (Claude, 2026-12-13 00:00:00):
  - CRP-405 (operator 2026-12-13 00:00:00): `RULE-REV-007` item 1, `RULE-DOC-005` item 2 and the `single-commit-version-increment-invariant` now define the LCM method version `M.m` (patch digit per component, release resets it); the pilot line `RULE-REV-007` and the cross-reference rows (`Rule_Analysis/02`, `03`) are updated.
  - BUG-404 (operator 2026-12-13 00:00:00): every dot-folder of `LCM_AI` exists in another repository only as a directory junction to it, never as a physical copy; `.git` and `.github` belong technically to their own repository and are exempt. Today stated in `LCM_AI/docs/LCM-Onboarding-Architecture.md` (Phase 2) and `docs/Architecture.md` section 5, not yet in a rule; the compact set codifies it next to `RULE-AUTH-001` (single physical source, junction projection).

## 4a. Target 6 (accepted by the operator 2026-12-20 15:57:51: "continue with optimal choices"; proposed by Claude 2026-12-20 15:51:12, for the operator's acceptance)

Operator 2026-12-20: "after the new rules are in place, the current implicit rules in Claude Code memory are also
binding for Antigravity, meaning that the entire methodology is rule-based everywhere". The accepted targets 1-5 make
the rule *text* common; they do not move Claude's host memory. Proposed target 6: every binding entry of Claude's
memory (working agreements, operator decisions, corrections; about 50 entries) is moved into the canonical rules (a
rule line where it is normative) or into the accepted `LEARNED_ADVICE.md` (where it is guidance), host-neutral; the
Claude memory then holds pointers only (RULE-AUTH-001 / RULE-LCM-030 (1)). Exit: no memory entry carries a rule that
exists nowhere else; a fresh Antigravity session finds each of them in `.agents`.

## 5. Acceptance

- 2026-11-16 17:16:26: Specification ACCEPTED by the operator (Rolf) in the baseline review (Gate 0 / RULE-LCM-014). Ledger state stays `suggested` until `do` / `Proceed`; work starts after the open cohort is completed.
- 2026-12-20 15:38:55: format decision (Implementation Plan step 2) on the pilot ``Rule_Analysis/03_CRP-339_Compact_Rules_Pilot_Draft.md``: pilot format ACCEPTED with the size target <= 60 KB always loaded; dense rules may keep 2-3 sentences. Frontmatter: operator requirement "rule paths must be workspace based for all IDE and model variants (sandboxing)"; the key choice for always-active files is open until the operator confirms the explained option.
- 2026-12-20 15:51:12: operator: no `paths:` in always-active files; start the rollout. Rollout and switch done (Walkthrough).

## Open Items Carried By BUG-393 (2026-12-09 19:21:22)

- operator decision: lifecycle transition matrix (module, test and rule table differ in 10 transitions) (from BUG-364 section 3) [source: BUG-364 Specification BUG-364.md] DONE (already decided 2026-11-19 00:00:00, BUG-364 section 4: the rule table decides; the tables of CRP-398 T1 are generated from it; 2026-12-10 00:00:00)
