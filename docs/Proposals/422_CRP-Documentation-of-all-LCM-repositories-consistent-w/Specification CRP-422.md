# Specification: CRP-422

Module: docs/Proposals/422_CRP-Documentation-of-all-LCM-repositories-consistent-w/Specification CRP-422.md  
Purpose: Documentation of all LCM_* repositories consistent with the current code  
Path: LCM_Inventory/docs/Proposals/422_CRP-Documentation-of-all-LCM-repositories-consistent-w/Specification CRP-422.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: Pushed  
Date: 2026-12-22 12:19:09

```yaml
CRP-ID: CRP-422
Title: Documentation of all LCM_* repositories consistent with the current code
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-22 11:52:13
Status: Pushed
Plan-State: pushed
Progress-State: pushed
Priority: 9
App-ID: None
```

---

## 1. Executive Summary & Intent
Operator 2026-12-22: all governed LCM_* repositories (LCM_AI, LCM_Inventory, LCM_Shared, LCM_Supervision, LCM_Supervision_Inventory, LCM_Tools) documented first and consistent with the current code, in the order Implementation -> Architecture -> Requirements (RULE-DOC-001/002/011); nothing is reviewable that is not documented; may be split into reviewable parts if too big for one run.
Order (operator Q2 = A): document the current state first; model corrections (elevation, Tool Explorer audience) follow in separate CRPs; the admin model target (operator Q3) is decided only on this documented basis.
Known undocumented mechanisms (found 2026-12-22 00:00:00): (1) CRP-343 elevation: tools.admin levels 0 TBD / 1 granted / 2 controlled / 3 admin, tool_intents.elevated, elevation_policy.json export, DO daemon verifyLegalElevation fast/slow path and caller table, BUG-421 refusal and trampoline elevation branch (86 level-3 tools, 101 trampolines); the four levels never reached RULE-ELEV-001/003/006/007 (CRP-343 T6 not done). (2) Tool Explorer audience: column holds only User/Developer; the Internal selection is derived in lcm-tool-explorer.js from audience/category/group/domain starting with "intern" plus the Int. button.
Input: CRP-382 gap audit LCM_Inventory/data/analysis/doc-gap-audit-20261221.md (carried gaps CRP-419, CRP-410, CRP-261, CRP-320, BUG-351, CRP-211). Non-goal: no code or catalog change in this CRP.
- Operator 2026-12-22: Specification accepted ("accept 422, start with Part 1"), with the change that every deviation is
  linked into its own follow-up CRP and every part is a registered CRP, so that the follow-up is planned progress.
- Review: this Specification; Plan and Walkthrough of Part 1.

## 2. Gate 0 Contract

### Target State

T1 Every governed `LCM_*` repository (`LCM_AI`, `LCM_Inventory`, `LCM_Shared`, `LCM_Supervision`,
`LCM_Supervision_Inventory`, `LCM_Tools`) has `docs/Implementation.md`, `docs/Architecture.md` and
`docs/Requirements.md` (plus `DataDesign*.md` where a database exists, RULE-DOC-012) that describe the code as it
is on disk today: every tool, module, daemon, table and display that the code contains, with its decisions and
data flows, readable by the operator without reading code.

T2 Order of work per part: Implementation first (what the code does, traced to files), then Architecture (topology,
flows, diagrams), then Requirements (the normative what, MUST / MUST NOT), per RULE-DOC-001/002.

T3 The work is split into reviewable parts; each part is a registered CRP with one BCR review and one `COMPLETE`;
CRP-422 itself carries Part 1:

| Part | Scope | Content |
|:----:|:------|:--------|
| 1 (CRP-422) | `LCM_Inventory`: elevation and tool catalog | `tools.db` columns and their meaning (admin levels, audience, intents, atoms), Tool Explorer filter logic, trampoline generation, elevation policy export, DO daemon decision path and refusal (CRP-343, BUG-421) |
| 2 (CRP-423) | `LCM_Inventory`: lifecycle and ledger | `proposals.db`, proposal tools, BCR, `COMPLETE`, PUBLISH, GoodMorning / GoodNight, cohorts |
| 3 (CRP-424) | `LCM_Inventory`: displays and services | DO daemon endpoints, data service, standard displays, Control Hub, gap list of CRP-382 (CRP-419, CRP-410, CRP-261, CRP-320, BUG-351, CRP-211) |
| 4 (CRP-425) | `LCM_AI` | quality gates, templates, rule tooling, version authority |
| 5 (CRP-426) | `LCM_Shared`, `LCM_Supervision`, `LCM_Supervision_Inventory`, `LCM_Tools` | each repository completely (small code bases) |

Part 1 comes first because the elevation and audience corrections wait for it.

T4 Each part starts with an inventory: a list of every code unit in its scope against the place in the
documentation that describes it (described / missing / contradicting / deviation), kept as analysis evidence in
`LCM_Inventory/data/analysis/`. The documentation text closes the missing and contradicting entries; every
deviation entry names its follow-up CRP.

T5 Deviations: current behaviour that is wrong or unwanted is documented as it is and marked "current behaviour,
under review (CRP-<nnn>)"; each deviation is linked to exactly one follow-up CRP, registered as `suggested` in the
same turn it is found (or added to an existing follow-up CRP of the same mechanism), so that no deviation stays an
intention. Obfuscation is a deviation in its own right (operator 2026-12-22 00:00:00): wherever the Tool Explorer or one of
its sub-displays (ShowToolIntents, ShowAtoms, ShowToolIndex) shows a value derived from several columns or name
prefixes, a hidden filter or switch, or a word instead of the stored value, the place is documented and registered
as an open item of CRP-428, whose main deliverable is the transparent representation of the data design. Known at
acceptance:

| Deviation | Follow-up |
|:--|:--|
| Elevation decided per atom; `tools.admin` four levels (TBD / granted / controlled / admin) not in the rules; DO fast path elevates without checking the user's admin state; 86 level-3 tools really elevate since BUG-421 | CRP-427 |
| Tool Explorer "Internal" audience derived from four columns and a name prefix; `tools.audience` holds only User / Developer | CRP-428 |

### Invariants and Exit Criteria

- The documentation states the current behaviour, also where it is wrong or unwanted; such places are marked as
  findings ("current behaviour, under review (CRP-<nnn>)") and linked to their follow-up CRP (T5), never corrected
  here.
- Existing documentation is corrected in place; no section is removed or condensed without operator approval
  (RULE-DOC-008); removals are named in the commit message.
- Per part: the inventory shows no entry left as missing or contradicting; `lcm_doc_check.py audit` for the part's
  repositories is run and its remaining findings are listed with a reason; diagrams print in landscape (one chart per
  mechanism, left-to-right).
- Per part: DOX headers and versions per RULE-DOC-010 / RULE-REV-007; syntax gate for changed Markdown; BCR review by
  the operator before `COMPLETE`.
- CRP-422 completes with Part 1; Parts 2-5 complete as CRP-423 .. CRP-426.

### Explicit Non-Goals

- No change to code, catalog data (`tools.db` admin levels, audience values), elevation policy or rules: the
  corrections of the elevation model and the Tool Explorer audience are separate CRPs, decided on the documented
  basis (operator 2026-12-22 00:00:00, Q2 = A, Q3 open).
- No documentation of non-`LCM_*` repositories (`SystemConfiguration`, `HaSSD06`, `HaSSD06_Inventory`).
- No new documentation tooling; existing checks are used as aids only.
