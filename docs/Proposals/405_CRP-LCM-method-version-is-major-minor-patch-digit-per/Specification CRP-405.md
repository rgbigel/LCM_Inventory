# Specification: CRP-405

Module: docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Specification CRP-405.md  
Purpose: LCM method version is major.minor; patch digit per component within the release  
Path: LCM_Inventory/docs/Proposals/405_CRP-LCM-method-version-is-major-minor-patch-digit-per/Specification CRP-405.md  
Authors: Rolf, Claude  
Version: 10.8.5  
Status: Pushed  
Date: 2026-12-13 16:29:20

```yaml
CRP-ID: CRP-405
Title: LCM method version is major.minor; patch digit per component within the release
Scope: LCM_AI
Baseline-Version: 10.8.5
Author: Rolf, Claude
Date: 2026-12-13 16:29:20
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 7
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-13: the LCM method version is governed by its first two digits only (now 10.8). All parts of LCM_* share M.m; the patch digit is per component and may differ within M.m; individual changes (tools included) raise only the patch digit of the changed component until a new release. Exempt: scratch, administrative data, temporary tests and prototypes.
- Review: this Specification only (Plan and Walkthrough follow after Gate 1).

### Origin
- 2026-12-13 00:00:00, during BUG-404: the LCM_AI version gate (`LcmPackageVersion.psm1`) required the main documents to declare the maximum component version; Claude first lowered components to 10.8.4, the operator corrected to "always maximum" (LCM_AI committed at 10.8.5, `3c080bc`), then considered a single version for all LCM_* parts, and revised it to the intent above: changing every header on each change has too much impact.

### Measurement 2026-12-13 00:00:00 (header `Version:` lines in the first 30 lines, git-tracked, without data, scratch, logs, docs/Proposals, templates)

| Repository | Major.minor values (count) |
|:---|:---|
| LCM_AI | 10.2 (65), 10.6 (29), 10.3 (10), 10.8 (10), 10.7 (9), 6.0 (8), 1.0 (2), 2.18 (1) |
| LCM_Inventory | 10.2 (184), 10.7 (25), 10.8 (10), 10.0 (2), 1.0 (2) |
| LCM_Shared | 10.2 (15), 10.8 (1) |
| LCM_Supervision | 10.0 (3), 10.8 (2) |
| LCM_Tools | 1.0 (11), 6.0 (8), 10.2 (6), 1.1 (2), 3.4 (2), 2.4 (1), 1.5 (1), 3.0 (1) |

About 400 components declare a major.minor other than the current method version 10.8.

## 2. Gate 0 Contract
### Target State
- The LCM method version is `M.m` (major.minor), now `10.8`; it is the only version of the methodology. `.agents/version.json` is its authority.
- Every versioned component of `LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`, `LCM_Tools` (docs, rules, tools, modules, scripts, configuration) declares `M.m.p` with the current `M.m`; `p` is the component's own patch digit and may differ between components.
- A committed change raises only the patch digit of each changed component (`+0.0.1`, once per commit cycle); tool changes count like any other component.
- Only a release changes `M.m` (`+0.1.0`), and with it every component's version, which becomes `M.m.0` (Q1 A); a major version (`+1.0.0`) resets minor and patch likewise.
- No version: scratch, administrative data (logs, ledgers and their projections, review receipts, RULE-EFF-001 artifacts), temporary tests and prototypes.
- Repositories outside the LCM core keep their own version (RULE-DOC-013, unchanged).

### Changes (candidate)
- Rules: RULE-REV-007, RULE-DOC-005, InvariantRules `single-commit-version-increment-invariant` state the method version `M.m`, the per-component patch digit and the exemptions in one wording; host adapters (`.claude/rules`), `AGENTS.md` quick reference, `docs/LCM-Rules-Cross-Reference.md` (RULE-AUTH-002).
- Gate: `LcmPackageVersion.psm1` checks every versioned component of the five repositories for `M.m` = `.agents/version.json`, instead of requiring the maximum patch digit in LCM_AI's main documents.
- Alignment: every component with another `M.m` brought to `10.8.p` (version alignment, RULE-REV-007 (4), rides with this CRP).

### Invariants and Exit Criteria
- The extended gate reports 0 components outside `10.8` in the five repositories; exempt paths are skipped.
- The revised rule texts and adapters agree (drift check `lcm_rule_drift.py` clean).

### Explicit Non-Goals
- No rewrite of unchanged components on an ordinary change; no version for exempt paths; no change to RULE-DOC-013 repositories.
- Default Non-Goal: Cause no havoc; ask rather than invent or infer, and avoid unnecessary complexity.

### Gate 1 Decisions (operator 2026-12-13: "Q1 A, Q2 A, doit 405")
- Q1 = A (release resets every patch digit: 10.8.x -> 10.9.0). Question was: Does a release (`+0.1.0`, e.g. 10.8 -> 10.9) reset every patch digit to 0 (10.9.0), or keep it (10.8.7 -> 10.9.7)? The current RULE-REV-007 keeps it.
- Q2 = A (major.minor set to 10.8, patch digit kept: 10.2.4 -> 10.8.4). Question was: Alignment of the ~400 divergent components: A) `M.m` set to 10.8 and patch digit kept (10.2.4 -> 10.8.4), B) all set to 10.8.0.
- Q3 (proposal, decided in review unless changed): `.agents/version.json` and the LCM_AI README state the method version `10.8`; the patch digits of LCM_AI's main documents follow their own changes like any component (the 10.8.5 of `3c080bc` stays valid within 10.8).
## 3. Implementation Notes (DOIT, 2026-12-13 00:00:00)
- `.agents/version.json` holds `"version": "10.8"` (Q3 as proposed); its five readers use the string or the major digit only (`Export-LCMRules.ps1`, `Invoke-LCM_Push.ps1` report text, `Invoke-LcmMajorCleanup.ps1` major, `ProposalManager.psm1` baseline, `Submit-ReviewResult.ps1` log text).
- Additional exemptions found: `.agents/ACTIVE_SESSION.md` (session state, administrative data); SemVer suffixes (`10.8.0-DEPRECATED`) are accepted; JSDoc (` * Version:`) and hash comment headers are component metadata.
- LCM_Supervision main documents carried the non-core form `Version: x (LCM Baseline: 10.0.0)`; LCM_Supervision is core, so the suffix was dropped (alignment).
- Header `Date:` fields of components whose only change is the version alignment were not touched (no content change; operator intent: limited impact).
- Documentation impact: none (LCM_Shared and LCM_Tools: version header alignment only, no functional change; the gate and the rule are documented in LCM_AI and LCM_Inventory main documents).