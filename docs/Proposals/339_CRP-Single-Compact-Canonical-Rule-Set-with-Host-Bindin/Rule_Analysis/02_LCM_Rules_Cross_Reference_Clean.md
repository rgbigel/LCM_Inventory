# Lifecycle Model (LCM) Complete Cross-Reference Matrix (All 21 Policies)

Module: docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/02_LCM_Rules_Cross_Reference_Clean.md  
Purpose: Cleaned cross-reference matrix of all 21 canonical LCM rule files with complete rule ID ranges and verified tool references; candidate content for LCM_AI/docs/LCM-Rules-Cross-Reference.md under CRP-339.  
Path: LCM_Inventory/docs/Proposals/339_CRP-Single-Compact-Canonical-Rule-Set-with-Host-Bindin/Rule_Analysis/02_LCM_Rules_Cross_Reference_Clean.md  
Authors: Rolf, Claude (Anthropic), Gemini  
Version: 10.8.4  
Status: Draft  
Date: 2026-12-13 16:38:35

**Governance Authority**: `LCM_AI`  
**Canonical Physical Hub**: `LCM_AI/.agents/rules/` (21 files, flat physical layout, three logical tiers per `RULE-AUTH-004`)  
**LCM Governance Baseline**: `10.8` (method version `M.m`, CRP-405)

---

## 0. Changes Against Gemini's Draft (2026-12-10 00:00:00)

- Paths relative to `Git_Repositories` (no `file:///d:/...` links; CRP-253 sandboxing).
- Tools checked for existence on 2026-12-12 00:00:00 (Everything index, `rg`). Removed or replaced: `Flush-LcmLegacyLogs.ps1` (not found), `CM_CONTROL_HUB_IMPLEMENTATION_0.html` (not found; `LCM_Inventory/data/artifacts/CM_CONTROL_HUB.html`), `Assert-DiskTargetSafety` (no definition found in `LCM_Inventory`, `LCM_Shared`, `HaSSD06_Inventory`; marked).
- `InvariantRules.md`: 23 named invariants (Gemini: 22).
- Row 3 bundle layout stated as `<nnn>_<Kind>-[Slug]/` per `RULE-LCM-009`; row 10 macro counts marked unverified.
- Tool owner given as repository-relative path where verified (`LCM_Inventory/...`, `LCM_Shared/...`, `HaSSD06_Inventory/...`).

---

## 1. Tier 1 - Process Governance (`process/`, always active)

| # | Canonical rule file | Rule identifiers | Domain | Scope | Core normative mandate | Enforcing tools and gates |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 1 | `RuleAuthority.md` | `RULE-AUTH-001` .. `004` (IDs in prose) | Governance hierarchy | Core governance | Single physical rule source `LCM_AI/.agents/rules/`, projected by junctions; sanctioned host adapters (`AGENTS.md`, `CLAUDE.md`, `GEMINI.md`) with baseline, 1:1 IDs and drift checks; same-change-set sync of quick reference, cross-reference and adapters; Goal-First alignment; tri-tier architecture. | `LCM_Inventory/tools/Test-LCMRuleHealth.ps1`, `LCM_Inventory/tools/lcm_rule_drift.py`, `LCM_Inventory/tools/lcm_junction_guard.py` |
| 2 | `GoalFirstDesignPolicy.md` | `RULE-GOAL-001` .. `005` | Goal-first design | Workspace-wide | Target state first; Gate 0 Contract (target state, invariants and exit criteria, explicit non-goals); discrepancies recorded, not patched; traceability of every step to a Gate 0 clause; lifecycle safeguards never bypassed. | `LCM_Inventory/modules/ProposalManager.psm1`; Gate 0 / Gate 1 |
| 3 | `ProposalReviewFlowPolicy.md` | `RULE-LCM-001` .. `034` | Proposal and review flow | Workspace and child repos | Proposal-first intake (`suggested`); flat lifecycle `suggested` -> `in_progress` -> `verified` -> `in_review` -> `completed` -> `pushed` (plus `held`, `withdrawn`, `rejected`, `superseded`); Gate 1 (specification acceptance) and Gate 2 (`BCR`); `Proceed` / `do` / `hold` / `continue` / `COMPLETE` / `PUBLISH` / `reinstate`; one open cohort, all-or-nothing; bundles `<nnn>_<Kind>-[Slug]/`; 2-attempt loop breaker; one edit per file per turn; `-MinimalTests`; App context (`Workon:`); host-neutral session continuity and GoodMorning/GoodNight (`030`); absorbed remarks (`031`); four-dimension fix completeness (`032`); `LCM_*` proposals only in `LCM_Inventory` (`034`). | `LCM_Inventory/modules/ProposalManager.psm1`, `ProposalSpecificationState.psm1`, `Invoke-ProposalAction.ps1`, `LCM_Inventory/tools/Complete-Review.ps1`, `Submit-ReviewResult.ps1`, `Invoke-LCM_Push.ps1` |
| 4 | `ReviewCommitGovernancePolicy.md` | `RULE-REV-001` .. `014` | Commit gating and BCR | Governed repos and root | Gate 2 BC5 visual review before every commit (exceptions: explicit `IMMEDIATELY`/`FORCE`, or critical loop within 2 attempts, both logged); dispositions recorded; LCM method version `M.m` for every LCM core component, patch digit per component, raised once per commit for changed components only, release resets it (`007`, CRP-405); `FollowSymLinks` single-window review (`008`); same-change-set rule closure (`009`); mechanical verification before review (`010`); `ADMINMODE` (`S-1-5-32-544`) for rule commits (`011`); no window interference, newest baseline (`012`); pre-dismount guard (`013`); `BCR` exclusivity (`014`). | `LCM_Inventory/tools/Invoke-MacriumBcrReview.ps1`, `Invoke-MacriumDailyBcrBaseline.ps1`, `Submit-ReviewResult.ps1`, `Dismount-MacriumCurrentBaseline.ps1` |
| 5 | `AnalysisGovernancePolicy.md` | `RULE-ANA-000` .. `009` | Analysis governance | Workspace and AI sessions | Check 0 rule-baseline equivalence (`000`); `ANALYZE` read-only lock (`001`); output contract with `[VERIFIED]`, `[INFERRED]`, `[GAP]` (`002`); search depth <= 2, max 3 matches (`003`); `IMPLEMENT` transition (`004`); circuit breaker `[ANALYSIS RESUMED]` (`005`); session state registers (`006`); artifact retention (`007`); definitions vs immutable runs `CON-nnn-Lnn-Rnnn` (`008`); runs in `LCM_Inventory/data/analysis/` (`009`). | `LCM_Inventory/modules/AnalysisGovernance.psm1`; Control Hub |
| 6 | `DecisionCascadeGovernancePolicy.md` | `RULE-DEC-001` .. `005` | Decision cascade and Gate 2A | Workspace and child repos | 3-stage gate (Stage 0 deterministic pre-gate -> Stage 1 `/v1/systemone` <= 1500 ms -> Stage 2 readiness) (`001`); confidence < 0.85 operator triage (`002`); Gate 2A documentation checkpoint before Gate 2B (`003`); Gate 2A bypass for low-significance or minimal-test cycles (`004`); zero-bypass Gate 2A at push, requalification DAG, relief switch reset (`005`). | `LCM_Inventory/tools/Invoke-LcmDecisionGate.ps1`, `Invoke-LCM_Push.ps1` |
| 7 | `RepositoryContextPolicy.md` | `RULE-CTX-001` .. `006` (IDs in prose) | Context scoping | Child repositories | Target repo detection (`001`); context priming via `inventory.json`, rules, `README.md`, open proposals (`002`); no workspace-wide recursive scans (`003`); LCM triad (`004`); learned advice lifecycle (`005`); GoodMorning only by operator or on operator instruction (`006`). | `Invoke-LCM_GoodMorning.ps1`, `LCM_Inventory/tools/Invoke-LearnedAdviceReview.ps1` |
| 8 | `ElevationPolicy.md` | `RULE-ELEV-001` .. `007` (IDs in prose) | Security and privileges | Workspace-wide | `Elevation:` declaration, `User` default (`001`); non-interactive self-elevation guard (`002`); privileged command anti-drift (`003`); elevated test runner (`004`); elevated consoles stay open (`005`); admin tools only via `LCM_Inventory/DoT/do.exe ... -elevated` and daemon `127.0.0.1:9876` (`006`); admin dependency disclosure (`007`). | `LCM_Inventory/DoT/do.exe`, `Assert-RepoElevationConsistency` (`LCM_Shared/tools/QualityGates/RepoQualityGates.psm1`), `Invoke-ElevatedTest.ps1` (per repo) |
| 9 | `SubsystemGovernancePolicy.md` | `RULE-SUB-001` .. `008` | Subsystem architecture | Subsystem repos (`HaSSD06`, ...) | Subsystem classification and tripartite docs (`001`); private `subsystem_inventory.json`, telemetry auto-accepted (`002`); disk safety interlocks by serial and model (`003`); JIT RAM-only write sessions, 5-stage mutation pipeline (`004`); log segregation and redaction (`005`); update gate with pre-update backup (`006`); internal registries read-only (`007`); `LCM_*` proposals, `DoT/`, `scratch/` only in `LCM_Inventory` (`008`). | `Assert-DiskTargetSafety` (definition not found, 2026-12-12 00:00:00), `HaSSD06_Inventory/tools/Invoke-HaUpdateGate.ps1`, `HaSSD06_Inventory/tools/Update-HaInventory.ps1` |
| 10 | `macro-definitions.md` | no IDs (`MACRO-DEFS`; counts not verified) | Operator macros | Chat and IDEs | Bare-word commands as primary syntax (`GoodMorning`, `GoodNight`, `learn`, `ToolExplorer`, `AnalyzeFailures`, `ShowFailureAnalysis`, `log`, `BCR`, `cohort`, `continue`, `COMPLETE`, `FixDocumentation`, `PUBLISH`, `ar`, `technical`, `user`, `S`, managed `Show*`); `@` as alias; `tsr` and `ACCEPT` retired. | `LCM_Inventory/DoT/*.cmd`, `Update-ToolCatalog.ps1` |

---

## 2. Tier 2 - Solution Quality and Documentation (`quality/`, always active)

| # | Canonical rule file | Rule identifiers | Domain | Scope | Core normative mandate | Enforcing tools and gates |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 11 | `InvariantRules.md` | no IDs (`INVARIANT-RULES`, 23 named invariants) | Core formatting and output | Workspace-wide | Question-response and boundary-ambiguity halts; determinism, reproducibility, no assumptions; zero-assumption testing and pre-handoff syntax gate; ASCII default with stated exceptions; 2-space indent (language rules take precedence); LF (CRLF only `*.cmd`, `*.bat`, ANSI `*.reg`, VBA exports); UTF-8 without BOM; comment preservation; no backtick continuations; header timestamp update; one patch increment per changed component and commit cycle, never a change of the method version `M.m`; response header `YYYYMMDD_HHMM` (Claude Code waived). | `LCM_AI/.githooks/pre-push`, `LCM_Inventory/tools/Repair-LcmLineEndings.py`, `LCM_Shared/tools/Test-RepoReadiness.ps1` |
| 12 | `DocumentationStandardsPolicy.md` | `RULE-DOC-001` .. `013` (incl. `003.1`) | Documentation standards | All `*.md`, `docs/`, `install/` | Tripartite docs with audience separation (`001`-`002`); DOX header and rule frontmatter (`003`); Goal-First traceability (`003.1`); 7-phase `install/Installation.md` (`004`); major and release arithmetic, release resets the patch digit (`005`, CRP-405); M-2 retention, evolution history protected (`006`); App slicing (`007`; catalog `data/catalog/apps.json` until CRP-398 T4); no doc loss without approval (`008`); zero comment destruction (`009`); timestamp update (`010`); `Implementation Choices` / `Caveats` (`011`); `DataDesign-<Domain>.md` with `.db`/`.sql` dual state (`012`); own versions for non-core repos with `(LCM Baseline: M.Y.Z)` (`013`). | `LCM_Inventory/tools/QualityGates/LCM_QualityGates.psm1`, `LCM_Inventory/tools/Test-LCMIncrementalGovernance.ps1`, `Assert-LcmPackageVersion` (`LCM_Inventory/modules/LcmPackageVersion.psm1`) |
| 13 | `LanguagePolicy.md` | `RULE-LANG-001` .. `005` (IDs in prose) | Language and naming | Workspace-wide | English for docs, code, comments, proposals, commit messages (`001`, `004`, `005`); other languages only for localization (`002`); English ASCII file and directory names (`003`). | `LCM_Inventory/tools/QualityGates/WorkspaceQualityGates.psm1`, `LCM_Shared/tools/Test-RepoReadiness.ps1` |
| 14 | `MethodEfficiencyPolicy.md` | `RULE-EFF-001` .. `010` (`006` reserved), `RULE-ENV-003` | Method efficiency and triage | CM telemetry, tools, agents | Mechanical artifacts auto-accepted (`001`); no test cascades, bookkeeping never aborts, administrative data committed with every commit (`002`); `inventory.json` and dashboards only via CM tools (`003`); DOIT velocity up to Gate 2 (`004`); gate tier order with short-circuit (`005`); search via `Search-Everything.ps1` / `es.exe`, content `es.exe content:` or `rg.exe` (`007`); tool discovery via `tools.db` (`008`); no source reading to find usage (`009`); 5-stage diagnostic triage (`010`); no speculative `..` paths (`ENV-003`). | `LCM_Inventory/tools/Search-Everything.ps1`, `Show-ToolIntents.ps1`, `LCM_Inventory/data/tools/tools.db` |

---

## 3. Tier 3 - Language Standards and Presentation (`lang/`, path-scoped, takes precedence over quality defaults)

| # | Canonical rule file | Rule identifiers | Domain | Scope | Core normative mandate | Enforcing tools and gates |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| 15 | `PowerShellStandardsPolicy.md` | `RULE-PS-001` .. `025` | PowerShell standards | `*.ps1`, `*.psm1`, `*.psd1` | `@(...)` under StrictMode (`001`); approved verbs (`002`); colon-safe `${var}:` (`003`, duplicated by `015`); Pester v5 `Should -*` (`004`); StrictMode Latest and `Stop` (`005`); `$_` hygiene (`006`); admin test skip (`007`); DOX header and version bump (`008`); second-precision logging, `[SUMMARY]` (`009`); `-h` and admin dependency disclosure (`010`); Session 1 dispatch via `do.exe` (`011`); no inline `(if ...)` (`012`); `Import-Module -Name` (`013`); inherited ACLs (`014`); single-quoted here-strings for `-Command` (`016`); shared reads, atomic `.tmp` writes (`017`); safe reparse-point delete (`018`); PS7 only (`019`); class pre-loading for AST parse (`020`); `ParseInput` gate (`021`); no POSIX backslash escapes (`022`); `$null` on the left (`023`); no `SupportsShouldProcess` (`024`); MAC modules <= 500 lines (`025`). | `Assert-PesterV5Syntax` (`LCM_Inventory/tools/QualityGates/LCM_QualityGates.psm1`), `Parser::ParseInput`, `LCM_AI/.githooks/pre-push` |
| 16 | `PowerShellRules.md` | no IDs (`POWERSHELL-RULES`) | PowerShell checklist | `*.ps1`, `*.psm1`, `*.psd1` | Condensed mirror of `RULE-PS-*` (PS7 only, inline single quotes, colon-safe interpolation, AST gate, no backticks, no POSIX escapes, `$null` left, no implicit confirmation, no interpolated calls, `$_` first, no hidden state); merge candidate in CRP-339 (needs an explicit line). | `LCM_Shared/tools/Test-RepoReadiness.ps1` |
| 17 | `PythonRules.md` | `RULE-PY-001` .. `010` (IDs in prose) | Python standards | `*.py` | No redundant f-strings (`001`); import order (`002`); no unused imports (`003`) or variables (`004`); UTF-8 stdout on Windows (`005`); clean `except` (`006`); `__file__`-relative paths (`007`); safe emission of other languages (`008`); 4-space indent (`009`); runtime from `tools.db` (`Get-LcmRuntime.py`) (`010`). | `py_compile`, `flake8`, `LCM_Inventory/tools/Get-LcmRuntime.py` |
| 18 | `GoRules.md` | no IDs (sections `1`, `2.1` .. `2.5`; `LCM-RULE-GO-001` exists only in this matrix and `AGENTS.md`) | Go standards | `*.go` | File header block (`1`); explicit error checks, `%w` wrapping, no `panic` in logic (`2.1`); no `defer` in loops (`2.2`); slice indexing, `make([]T, 0)` for JSON, pointer receivers on mutex structs (`2.3`); `filepath.Join`, discrete `exec.CommandContext` args, UTF-8 no BOM (`2.4`); tabs via `gofmt` (`2.5`). | `gofmt`, `go vet`, `go build` |
| 19 | `CMDRules.md` | no IDs (`CMD-RULES`) | Windows batch | `*.cmd`, `*.bat` | `@echo off`; explicit `errorlevel` checks; ASCII only; CRLF; deterministic output; 2-space blocks. | `LCM_Inventory/tools/Repair-LcmLineEndings.py`, `LCM_Shared/tools/Test-RepoReadiness.ps1` |
| 20 | `JsonRules.md` | no IDs (`JSON-RULES`) | Data serialization | `*.json` | UTF-8 without BOM; 2-space indent; LF; `$schema` where applicable; ASCII keys; ordered serialization; comment and metadata properties preserved. | `ConvertFrom-Json`, `LCM_Inventory/tools/Test-LCMIncrementalGovernance.ps1` |
| 21 | `DisplayStandardsPolicy.md` | `RULE-DSP-001` .. `016` | UI and display | `*.html`, `*.css`, `*.js`, desktop GUIs | IBM Plex Mono/Sans tokens (`001`); Light Mode default, `lcm_theme` sync (`002`); topbar, control row, status rail (`003`); sticky headers, selection bar (`004`); Lucide icons (`005`); table engine search (`006`); print and headless PDF (`007`); Session 1 dispatch, stale test-window cleanup sparing operator BC5 (`008`); WPF/WinForms dialogs (`009`, font conflict with `001`); single-instance tray (`010`); execution ledger timeline (`011`); console status tags, progress atom (`012`); keyboard shortcuts (`013`); Per-Monitor DPI V2, 1440 px (`014`); template vs data separation (`015`); dual version provenance (`016`, internal inconsistency on `v` prefix). | `LCM_Inventory/data/artifacts/CM_CONTROL_HUB.html`, `LcmTableEngine` (`LCM_Inventory/assets/lcm-table-engine.js`), `LCM_Inventory/modules/LcmProgressAtom.psm1`, `LCM_Inventory/DoT/do.exe` |

---

## 4. Rule Identifier Range Index

| Prefix | Canonical file | Valid range | Count | ID placement |
| :--- | :--- | :--- | :---: | :--- |
| `RULE-AUTH-*` | `RuleAuthority.md` | `001` .. `004` | 4 | prose |
| `RULE-GOAL-*` | `GoalFirstDesignPolicy.md` | `001` .. `005` | 5 | heading |
| `RULE-LCM-*` | `ProposalReviewFlowPolicy.md` | `001` .. `034` | 34 | heading |
| `RULE-REV-*` | `ReviewCommitGovernancePolicy.md` | `001` .. `014` | 14 | heading |
| `RULE-ANA-*` | `AnalysisGovernancePolicy.md` | `000` .. `009` | 10 | heading |
| `RULE-DEC-*` | `DecisionCascadeGovernancePolicy.md` | `001` .. `005` | 5 | heading |
| `RULE-CTX-*` | `RepositoryContextPolicy.md` | `001` .. `006` | 6 | prose |
| `RULE-ELEV-*` | `ElevationPolicy.md` | `001` .. `007` | 7 | prose |
| `RULE-SUB-*` | `SubsystemGovernancePolicy.md` | `001` .. `008` | 8 | heading |
| `RULE-DOC-*` | `DocumentationStandardsPolicy.md` | `001` .. `013` incl. `003.1` | 14 | heading |
| `RULE-LANG-*` | `LanguagePolicy.md` | `001` .. `005` | 5 | prose |
| `RULE-EFF-*`, `RULE-ENV-*` | `MethodEfficiencyPolicy.md` | `EFF-001` .. `010` (`006` reserved), `ENV-003` | 11 | heading |
| `RULE-PS-*` | `PowerShellStandardsPolicy.md` | `001` .. `025` | 25 | heading |
| `RULE-PY-*` | `PythonRules.md` | `001` .. `010` | 10 | prose |
| `RULE-DSP-*` | `DisplayStandardsPolicy.md` | `001` .. `016` | 16 | heading |
| no IDs | `InvariantRules.md`, `PowerShellRules.md`, `GoRules.md`, `CMDRules.md`, `JsonRules.md`, `macro-definitions.md` | named items only | 6 files | `InvariantRules.md`: 23 named invariants; others not counted |

Total numbered IDs: 174 in 15 files. Assigning IDs to the six unnumbered files (Gemini proposes `RULE-INV-*`, `RULE-GO-*`, `RULE-CMD-*`, `RULE-JSON-*`) creates new IDs and needs an explicit CRP-339 line (Gate 0 invariant "Rule IDs stay stable").
