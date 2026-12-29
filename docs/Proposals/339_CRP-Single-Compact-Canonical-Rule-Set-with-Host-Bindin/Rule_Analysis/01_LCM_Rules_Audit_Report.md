# LCM Governance Rules Audit Report (21 Canonical Rule Files)

Module: docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/01_LCM_Rules_Audit_Report.md  
Purpose: Discrepancy, duplication and cross-reference audit of the 21 canonical LCM rule files, the Gemini export and the cross-reference matrix, verified against the live workspace, as input to CRP-339.  
Path: LCM_Inventory/docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/01_LCM_Rules_Audit_Report.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-12 17:44:14

---

## 0. Provenance and Verification

- First version: Gemini, 2026-12-10 18:39:00, written against the Google Drive mirror (`LCM_Rules_Gemini_Export.md`, exported 2026-12-10 13:55:05; `LCM-Rules-Cross-Reference.md` 10.7.5).
- This version: Claude, 2026-12-12 00:00:00, every finding checked against the live files under `LCM_AI/.agents/rules/` (21 files), `LCM_AI/docs/LCM-Rules-Cross-Reference.md`, the root `AGENTS.md`, the export in the Drive mirror and the tool locations (Everything index, `rg`).
- Verdict per finding: `CONFIRMED` (evidence found as stated), `CORRECTED` (real, but stated wrongly; corrected text given), `REJECTED` (not supported by the files), `NOT CHECKED` (plausible, not verified line by line).
- Gemini's original is kept unchanged in the Drive mirror of this bundle (`Rule_Analysis/*.gdoc`).

---

## 1. Executive Summary

Four failure classes drive context size and agent confusion; all four are confirmed, with corrections:

1. **Incomplete Gemini export (CONFIRMED):** `LCM_Rules_Gemini_Export.md` holds 16 of 21 rule files (plus root `AGENTS.md` and `GEMINI.md`); missing: `GoalFirstDesignPolicy.md`, `AnalysisGovernancePolicy.md`, `DecisionCascadeGovernancePolicy.md`, `GoRules.md`, `DisplayStandardsPolicy.md`. Its header still says `Version: 10.0.0`. RULE-LCM-013 (`ProposalReviewFlowPolicy.md:327`) claims the export carries "21 files", so the rule text and the tool disagree.
2. **Unindexed and unnumbered rule IDs (CONFIRMED):** `RULE-EFF-010`, `RULE-ANA-000`, `RULE-ANA-007` .. `RULE-ANA-009` exist in the canonical files and appear neither in the cross-reference nor in `AGENTS.md`. `LCM-RULE-GO-001` appears only in the cross-reference and `AGENTS.md`, never in `GoRules.md`. `InvariantRules.md`, `PowerShellRules.md`, `CMDRules.md`, `JsonRules.md` and `macro-definitions.md` carry no `RULE-*` IDs.
3. **Cross-file duplication (CONFIRMED in kind, size NOT CHECKED):** the same invariant is restated in 2-4 files (section 4). The figure "35-40 % redundant volume" is an estimate, not a measurement.
4. **Contradictions and stale references (CONFIRMED with corrections):** see sections 3 and 5; three of Gemini's eight contradictions are stated inaccurately (C4, C5, C7), one stale-tool claim is wrong (`Dismount-MacriumCurrentBaseline.ps1` exists).

Measured sizes (2026-12-12 00:00:00): canonical rules 21 files; the always-loaded process and quality tiers total 219 KB; `ProposalReviewFlowPolicy.md` alone is 70.7 KB (Gemini: ~42 KB). CRP-339 exit criterion 1 (<= 60 KB always loaded) therefore needs about -73 %.

---

## 2. Missing Files and Unindexed Rule Identifiers

### 2.1 Files Omitted from `LCM_Rules_Gemini_Export.md` (CONFIRMED)

| # | Missing canonical file | Tier | Rule IDs inside | Impact |
| :--- | :--- | :--- | :--- | :--- |
| 1 | `GoalFirstDesignPolicy.md` | process | `RULE-GOAL-001` .. `005` | Gate 0 Contract invisible to Gemini-only sessions |
| 2 | `AnalysisGovernancePolicy.md` | process | `RULE-ANA-000` .. `009` | `ANALYZE` read-only lock, provenance tags, circuit breaker missing |
| 3 | `DecisionCascadeGovernancePolicy.md` | process | `RULE-DEC-001` .. `005` | Gate 2A and pre-push requalification missing |
| 4 | `GoRules.md` | lang | none (see 2.2) | Go coding standards missing |
| 5 | `DisplayStandardsPolicy.md` | lang | `RULE-DSP-001` .. `016` | UI tokens, Light Mode default, desktop dispatch missing |

### 2.2 Rule IDs Missing from `LCM-Rules-Cross-Reference.md` and `AGENTS.md` (CONFIRMED)

| Rule ID | Canonical file | Subject | Cross-reference / `AGENTS.md` |
| :--- | :--- | :--- | :--- |
| `RULE-EFF-010` | `MethodEfficiencyPolicy.md` | 5-stage diagnostic triage | absent / absent (cited by `RULE-LCM-033`) |
| `RULE-ANA-000` | `AnalysisGovernancePolicy.md` | Check 0 rule-baseline equivalence | absent / absent |
| `RULE-ANA-007` | `AnalysisGovernancePolicy.md` | Analysis artifact retention | absent / absent |
| `RULE-ANA-008` | `AnalysisGovernancePolicy.md` | Definitions vs runs, branch records | absent / absent |
| `RULE-ANA-009` | `AnalysisGovernancePolicy.md` | Run provenance and retention | absent / absent |
| `LCM-RULE-GO-001` | (none) | Go standards | present / present, but not in `GoRules.md` (v10.3.0) |

### 2.3 ID Placement (NEW, Claude)

Rule IDs are not placed uniformly, which matters for any mechanical ID check (`lcm_rule_drift.py`, planned `Test-LCMRuleHealth.ps1` coverage):

- As headings (`### RULE-...`): `ANA`, `DEC`, `DOC`, `DSP`, `EFF`/`ENV`, `GOAL`, `LCM`, `PS`, `REV`, `SUB`.
- Only inside prose or bullets: `AUTH` (4), `CTX` (6), `ELEV` (7), `LANG` (5), `PY` (10).
- No IDs at all: `InvariantRules.md` (23 named bullets, Gemini: 22), `PowerShellRules.md`, `CMDRules.md`, `JsonRules.md`, `GoRules.md`, `macro-definitions.md`.

---

## 3. Direct Contradictions and Semantic Collisions

| # | Subject | Source A | Source B | Verdict | Recommendation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| C1 | `ADMINMODE` overloaded | `RULE-REV-011`: user authorization state (`S-1-5-32-544`) gating rule commits | `ProposalReviewFlowPolicy.md:198` (flow switches under `RULE-LCM-007`): per-tool elevation design criterion | CONFIRMED | Keep `ADMINMODE` for `RULE-REV-011` only; call the per-tool flag by its store name `tools.admin` (`RULE-ELEV-001`). Semantic change: separate CRP or explicit CRP-339 line. |
| C2 | Bundle folder and file names | `ProposalReviewFlowPolicy.md:201-202` (`RULE-LCM-007`) and `:403`: `CRP-{ID:03d}-[Slug]/Implementation_Plan.md` / `CRP-<nnn>-[Slug]/` | `RULE-LCM-009` (`:281`), `RULE-LCM-011`: `<nnn>_<Kind>-[Slug]/`, `Specification <ID>.md` etc. since CRP-359 | CONFIRMED | Replace the old patterns by a reference to `RULE-LCM-009` (stale reference, fits CRP-339). |
| C3 | Analysis artifact location | `RULE-ANA-007` (`AnalysisGovernancePolicy.md:128`): keep in session workspace `files/` | `RULE-ANA-009`: runs in `LCM_Inventory/data/analysis/history/` | CORRECTED | Not a hard contradiction (session intermediates vs recorded runs), but `files/` is a host-specific, ephemeral location. State: intermediates may live in the host scratch area; anything needed later goes to `LCM_Inventory/data/analysis/` per `RULE-ANA-009`. Already recorded in the Claude adapter (FINDINGS F-31). |
| C4 | Session state register | `RULE-ANA-006` (`:114`): registers in `LCM_Inventory/data/session_state/active_session.json`, mirrored in `.agents/ACTIVE_SESSION.md` | `RULE-LCM-030`: `.agents/ACTIVE_SESSION.md` is the per-session authority, disk wins | CORRECTED | Gemini proposed dropping the JSON. The JSON exists and is the Control Hub feed (FINDINGS F-26 resolved). The real gap: two stores without a stated primary. Name `ACTIVE_SESSION.md` as authority and the JSON as tool-written projection. |
| C5 | Version string `v` prefix | `RULE-DSP-016` (`DisplayStandardsPolicy.md:156`): UI shows `v<Major>.<Minor>.<Patch>` | `RULE-DSP-016` (`:157`) forbids `10.0.0` as a "duplicate prefix artifact", while `:151-152`, `:164` use bare `10.0.0` as examples | CORRECTED | No conflict with `RULE-DOC-003` / `RULE-DOC-013` (headers vs UI display, different scope). The defect is internal to `RULE-DSP-016`: `:157` most likely means `vv10.0.0`; examples should read `v10.0.0`. |
| C6 | UI font family | `RULE-DSP-009` (`:115`): `Segoe UI Variable` / `Inter` | `RULE-DSP-001` (`:32-33`): `IBM Plex Sans`, `"Segoe UI"` | CONFIRMED | Replace `Inter` in `RULE-DSP-009` by `IBM Plex Sans` / `"Segoe UI"`. |
| C7 | Gate 2 direct acceptance | `ProposalReviewFlowPolicy.md:101-103` (`RULE-LCM-002` guardrail): on `accept` / `complete` from `in_progress` or `verified`, tooling promotes through `verified` -> `in_review` | `RULE-LCM-024`, `RULE-REV-010`: `verified` and Gate 2 need syntax gate and unit-test evidence in `Walkthrough` | CORRECTED | Gemini stated "directly to `completed`"; the rule promotes to `in_review` and then completes with a receipt. Remaining gap: the automatic pass through `verified` does not say that `RULE-LCM-024` evidence must already exist. Add that condition. |
| C8 | Push with minimal-test debt | `RULE-DEC-005` (`DecisionCascadeGovernancePolicy.md:72`): choice `[2] Circumvent / Force Push` with audit receipt | `RULE-LCM-006`: a deferred test failure aborts the push and spawns a BUG | CONFIRMED (tension) | `[2]` is an operator override with receipt, comparable to the `RULE-REV-001` exception (1). State this in `RULE-DEC-005` and that a known deferred test failure still aborts unless the operator forces. Semantic change: separate CRP or explicit CRP-339 line. |
| C9 | Export file count (NEW, Claude) | `RULE-LCM-013` (`ProposalReviewFlowPolicy.md:327`): export carries all 21 rule files | `Update-Gemini.ps1` output: 16 files | CONFIRMED | Fix the tool (section 6 step 1); the rule text is right. |

---

## 4. Cross-File Duplications

| # | Duplicated concept | Canonical home | Redundant copies (replace by reference) | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| D1 | PowerShell core rules | `PowerShellStandardsPolicy.md` (`RULE-PS-001` .. `025`) | `PowerShellRules.md` (bullet checklist) | NOT CHECKED item by item |
| D2 | Colon-safe interpolation | `RULE-PS-003` | `RULE-PS-015` (same file; headings `:43` and `:222` name the same subject) | CONFIRMED; merging retires an ID, which CRP-339 allows only by an explicit line |
| D3 | Pre-handoff syntax gate, zero-assumption testing | `InvariantRules.md` + `RULE-REV-010` | `RULE-LCM-024`, `RULE-PS-021`, `PowerShellRules.md` | NOT CHECKED |
| D4 | Comment and JSON metadata preservation | `RULE-DOC-009` | `InvariantRules.md` `comment-preservation`, `JsonRules.md` | NOT CHECKED |
| D5 | Header timestamp, one version increment per commit | `RULE-DOC-010`, `RULE-REV-007` | `InvariantRules.md` (two invariants) | NOT CHECKED; see also Claude FINDINGS F-18 (DOC-005 vs single-commit invariant) |
| D6 | Question-response, boundary ambiguity | `InvariantRules.md` | `RULE-LCM-028`, `RULE-LCM-029` | Direction CORRECTED: the Lifecycle rules already say "same as INVARIANT-RULES"; the invariant is the home, LCM-028/029 the pointers |
| D7 | Session 1 dispatch via `do.exe` / port 9876 | `RULE-ELEV-006` | `RULE-PS-011`, `RULE-DSP-008` | NOT CHECKED |
| D8 | 5-stage diagnostic triage | `RULE-EFF-010` | `RULE-LCM-033` (`:584`) | CONFIRMED |
| D9 | `LCM_*` proposals only in `LCM_Inventory` | `RULE-SUB-008` | `RULE-LCM-034` | CONFIRMED; Claude FINDINGS F-29 adds that both name a non-existent `LCM_SystemConfiguration` |
| D10 | Relief switch reset after push | `RULE-DEC-005` (4) | `RULE-LCM-003`, `RULE-LCM-006`, `RULE-REV-006` | NOT CHECKED |
| D11 | English and ASCII naming | `LanguagePolicy.md` | `InvariantRules.md` (`ascii-default`, `no-non-ascii-identifiers`, `english-default-language`) | NOT CHECKED; `InvariantRules.md` already defers to `LanguagePolicy` for English |
| D12 | "Cause no havoc" core invariant | `RULE-GOAL-002` | `RULE-DOC-003.1` | CONFIRMED (adapter text) |

---

## 5. Outdated Tool and Schema References

| Location | Reference | Verdict | Current state (2026-12-12 00:00:00) |
| :--- | :--- | :--- | :--- |
| `LCM_Rules_Gemini_Export.md` header | `Version: 10.0.0` | CONFIRMED | Active baseline `10.8.4` (`LCM_AI/.agents/version.json`); `Update-Gemini.ps1` should read it |
| `LCM-Rules-Cross-Reference.md` header | `Version: 10.7.5`, `Baseline: 10.6.4` | CONFIRMED | Baseline `10.8.4` |
| `LCM-Rules-Cross-Reference.md` | `Invoke-BeyondCompareReview.ps1` | CONFIRMED stale | not found; `Invoke-MacriumBcrReview.ps1` |
| `LCM-Rules-Cross-Reference.md` | `Dismount-MacriumCurrentBaseline.ps1` | REJECTED | exists: `LCM_Inventory/tools/Dismount-MacriumCurrentBaseline.ps1` (`RULE-REV-013` tool) |
| `LCM-Rules-Cross-Reference.md` | `WorkspaceCM.psm1`, `Invoke-WorkspaceAudit.ps1` | CONFIRMED stale | not found; `Invoke-LCM_Audit.ps1`; catalog module `LcmToolCatalog.psm1` |
| `LCM-Rules-Cross-Reference.md` | `tool_catalog.json` | CORRECTED | still the named transition fallback in `RULE-EFF-008`, `RULE-ELEV-001`; authority is `LCM_Inventory/data/tools/tools.db` |
| `LCM-Rules-Cross-Reference.md` | macro `ACCEPT` (3 hits) | CONFIRMED stale | `COMPLETE` |
| `LCM-Rules-Cross-Reference.md` | `Invoke-InteractiveDesktop.ps1` | CORRECTED | retired by `RULE-ELEV-006` but the file still exists in `LCM_Inventory/tools/`; removal is a separate item |
| `DocumentationStandardsPolicy.md` `RULE-DOC-007` (`:138-141`) | `data/catalog/apps.json`, `contracts.json` | CORRECTED | not yet replaced: CRP-398 T4 plans tables in `proposals.db`; until then `apps.json` is current |
| root `AGENTS.md` | troubleshooting note (`KillLogitech...`) | CONFIRMED | belongs in `.agents/ACTIVE_CONTEXT.md` per `RULE-LCM-030` |
| Gemini's matrix (doc 02) | `Flush-LcmLegacyLogs.ps1`, `CM_CONTROL_HUB_IMPLEMENTATION_0.html`, `Assert-DiskTargetSafety` | NEW (Claude) | not found in the workspace (`CM_CONTROL_HUB.html` exists); corrected in doc 02 |

---

## 6. Recommended Execution Sequence (mapped to CRP-339)

CRP-339 Gate 0 bounds what may be done inside it: rule IDs stay 1:1 (new or retired IDs only by an explicit line in the CRP), and any semantic change is a non-goal (separate CRP or explicit line). The review's steps sorted accordingly:

| Step | Content | Fits CRP-339? |
| :--- | :--- | :--- |
| 1 | `Update-Gemini.ps1`: export all 21 rule files, version from `.agents/version.json` (C9) | Yes: exit criterion 5 |
| 2 | Cross-reference and `AGENTS.md`: add `RULE-EFF-010`, `RULE-ANA-000`, `RULE-ANA-007` .. `009`; drop `LCM-RULE-GO-001`; fix stale tools (section 5); baseline 10.8.4 | Yes: exit criterion 5 |
| 3 | Stale references inside rules (C2, C6, section 5) | Yes: no meaning change |
| 4 | Compact rewrite, duplicates replaced by references (section 4), rationale to `LCM_AI/docs/Rules/<PolicyName>.md` | Yes: core of CRP-339 (plan steps 1-3) |
| 5 | Stable IDs for unnumbered files (`RULE-INV-*`, `RULE-GO-*`, `RULE-CMD-*`, `RULE-JSON-*`) | Only with an explicit CRP-339 line (new IDs) |
| 6 | Merge `RULE-PS-015` into `RULE-PS-003`; fold `PowerShellRules.md` into `RULE-PS-*` | Only with an explicit CRP-339 line (retired IDs) |
| 7 | C1, C4, C7, C8 (meaning changes) | No: separate CRP or explicit line |
| 8 | Generate `LCM-Rules-Cross-Reference.md` from the canonical files | Tooling change beyond export/health wiring: separate CRP |
