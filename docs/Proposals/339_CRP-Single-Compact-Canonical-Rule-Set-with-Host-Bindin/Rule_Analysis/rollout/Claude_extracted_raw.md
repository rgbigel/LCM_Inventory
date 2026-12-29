# Host Binding: Claude Code

Module: .agents/hosts/Claude.md  
Purpose: Host mechanics of Claude Code for the canonical rules, keyed by rule ID (CRP-339 target 4); loaded by Claude only (CLAUDE.md), never a rule file for other hosts.  
Path: LCM_AI/.agents/hosts/Claude.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---


## AnalysisGovernancePolicy

- **RULE-ANA-000** Adapter drift check: see FINDINGS F-45 / F-51.
- **RULE-ANA-001** `ANALYZE` = enter plan mode (read-only).
- **RULE-ANA-003** Use Grep/Glob `path` = component root and `head_limit` 3.
- **RULE-ANA-004** `IMPLEMENT` = plan approval / exit plan mode.
- **RULE-ANA-006** Claude does not write the JSON register.
- **RULE-ANA-007** `files/` = session scratchpad is ephemeral; durable artifacts go to `LCM_Inventory/data/analysis/` per ANA-009 (FINDINGS F-31).

## CMDRules

- **deterministic-output** INVARIANT-RULES lists `*.cmd` in the syntax gate, but no parser exists (FINDINGS F-36).

## DecisionCascadeGovernancePolicy

- **RULE-DEC-001** Quality audit runs without LEV (WORKPLAN D-06).

## DisplayStandardsPolicy

- **RULE-DSP-017** Claude does not publish LCM displays as claude.ai artifacts; displays are served via `127.0.0.1:9876`.

## DocumentationStandardsPolicy

- **RULE-DOC-003** Every file Claude produces carries a DOX header (WORKPLAN D-03). (Rule files deviating: FINDINGS F-33.)
- **RULE-DOC-010** translation finding: (Date format variance: FINDINGS F-35.)

## ElevationPolicy

- **RULE-ELEV-006** Claude's shell is un-elevated: always DO for admin tools.

## GoalFirstDesignPolicy

- **RULE-GOAL-002** Planning boundary = Claude plan mode: enter it for the `CRP` case above, present the Gate 0 Contract, implement only after approval; the operator may request plan mode any time.
- **RULE-GOAL-003** Sink: `translation/FINDINGS.md`.

## InvariantRules

- **boundary-ambiguity-alternatives-invariant** Lettered options in chat, at most 1-3 per turn (WORKPLAN D-08).
- **newline-lf** The PostToolUse hook `.claude/hooks/invoke_claude_eol_hook.py` applies it after every Write/Edit.
- **universal-header-modification-timestamp-invariant** Get the time from a tool call.
- **single-commit-version-increment-invariant** translation finding: (Conflict with RULE-DOC-005: FINDINGS F-18.)

## JsonRules

- **comment-preservation** Never hand-edit mechanical JSON artifacts (RULE-EFF-003). JSON data files being replaced by SQLite tables (`proposals.json`, `tool_catalog.json`) are fallback only; never rely on them (operator 2026-11-14 00:00:00).

## LanguagePolicy

- **RULE-LANG-005** Chat replies to the operator are not governed artifacts; this policy applies to everything Claude writes to disk.

## MethodEfficiencyPolicy

- **RULE-EFF-004** Per-tool prompts are governed by Claude permission settings (not configured yet; COVERAGE).
- **RULE-EFF-007** Operator 2026-11-14: where Claude's built-in tools are not suited, run `es.exe` (and every other named external tool) through DO: `LCM_Inventory\DoT\do.exe "<command>" -sync`. Built-in Glob/Grep only as escape hatch, with the reason stated (large performance cost).
- **RULE-EFF-009** Use the catalog and `-h`; reading source is allowed only when the source itself is the subject (BUG, analysis).

## PowerShellStandardsPolicy

- **RULE-PS-019** Applies to every command Claude sends through its PowerShell tool.

## ProposalReviewFlowPolicy

- **RULE-LCM-001** `proposals.sql` is dumped at push, not synchronous; Claude never edits the ledger by hand.
- **RULE-LCM-013** Claude pushes only via `PUBLISH` / `Invoke-LCM_Push.ps1`, never raw `git push` (hook candidate).
- **RULE-LCM-014** Gate 1 halt = remain in plan mode / end turn.
- **RULE-LCM-021** Bare words are typed as chat text; slash-command skills are a candidate (COVERAGE).
- **RULE-LCM-022** Use one `Edit`/`Write` per file per turn where possible; Claude cannot see editor review state (FINDINGS F-31).
- **RULE-LCM-030** `/goodmorning` runs `Invoke-LCM_GoodMorning.ps1 -Force -NoBaseline`; `/goodnight` closes Claude's block and runs `Invoke-LCM_GoodNight.ps1 [-Push]` only when the operator asks for the workspace GoodNight (CRP-350).

## PythonRules

- **RULE-PY-010** Ad-hoc: `& 'D:\Tools\Python314\python.exe' -I <script.py> <args>` (the registered `python`), logic in `.py` files in the scratchpad, no inline `-c`, no PowerShell logic around the call; the hook command in `.claude/settings.json` holds the literal path (bootstrap exception).
- **RULE-PY-010** Run Python with `-I` when reading untrusted data.

## RepositoryContextPolicy

- **RULE-CTX-001** (1) = `ide_opened_file` / `ide_selection` when attached.
- **RULE-CTX-005** Use `-Author Claude`.
- **RULE-CTX-006** Additionally read `.claude/translation/WORKPLAN.md` (CLAUDE.md section 4).

## ReviewCommitGovernancePolicy

- **RULE-REV-001** Claude commits and pushes only through the governed tools (`COMPLETE` / `Submit-ReviewResult.ps1`, `PUBLISH` / `Invoke-LCM_Push.ps1`), never raw `git commit` / `git push` (hook candidate).
- **RULE-REV-004** Includes Claude permission allowlists.
- **RULE-REV-014** Claude never composes a BCompare command line.

## RuleAuthority

- **RULE-AUTH-001** Annotations are marked `[Claude]`; Claude's adapter-specific drift check: `LCM_Inventory/tools/lcm_rule_drift.py` (inventory and tier, hash table `translation/CANONICAL_HASHES.md`, Source version, rule ID coverage; `--update-hashes` after a canonical change), run by `Submit-ReviewResult.ps1` for LCM_AI commits touching rule files (CRP-400; the former scratch `Test-ClaudeAdapterDrift.ps1` was lost); condition 5 met since 2026-11-14 00:00:00 (F-52 A).
- **RULE-AUTH-002** Claude does not edit `.agents/rules` on its own; when the operator sets a goal that includes a rule change (CRP/BUG), Claude edits the rules by instruction and updates the items above in the same change set (operator 2026-12-09 00:00:00). Unrequested findings go to `translation/FINDINGS.md`.
- **RULE-AUTH-004** Mirrored 1:1 by file name in `.claude/rules/{process,quality,lang}/`.
- **RULE-AUTH-004** No skill yet (COVERAGE).

## SubsystemGovernancePolicy

- **RULE-SUB-004** Claude never reads or prints `secrets.json` contents.
- **RULE-SUB-007** Home Assistant MCP access is read-only and stays so.

## macro-definitions

- **macro-definitions** A macro typed in chat is an operator instruction to run its primary target exactly as listed (via `LCM_Inventory\DoT\do.exe` when `Admin: true`); nothing else. GoodMorning and GoodNight are run by Claude only on explicit operator instruction (CRP-350).
- **macro-definitions** no copilot profile
- **macro-definitions** allowed, `-Author Claude`
- **macro-definitions** none; FINDINGS F-31
