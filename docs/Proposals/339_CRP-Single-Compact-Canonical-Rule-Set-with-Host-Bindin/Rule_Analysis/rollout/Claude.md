# Host Binding: Claude Code

Module: .agents/hosts/Claude.md  
Purpose: Host mechanics of Claude Code for the canonical rules in `.agents/rules`, keyed by rule ID (CRP-339 target 4). Loaded by Claude Code through `CLAUDE.md` only; never a rule file for another host.  
Path: LCM_AI/.agents/hosts/Claude.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Authoritative  
Date: 2026-12-20 15:46:22

---

## Loading

- Claude Code reads the canonical rules through the relative symlink `LCM_AI/.claude/rules` -> `../.agents/rules`
  (root `.claude` -> `LCM_AI/.claude`); files without `paths:` load always, path-scoped files by `paths:`.
- This file is imported by the root `CLAUDE.md`. Claude's host workplan (decisions D-xx) is
  `LCM_AI/.claude/translation/WORKPLAN.md`, its findings register `LCM_AI/.claude/translation/FINDINGS.md`.

## Process

- **RULE-ANA-001** `ANALYZE` = enter plan mode (read-only). **RULE-ANA-004** `IMPLEMENT` = plan approval / exit plan mode.
- **RULE-ANA-003** Grep/Glob with `path` = component root and `head_limit` 3.
- **RULE-ANA-006** Claude does not write the JSON register.
- **RULE-ANA-007** The session scratchpad is ephemeral; durable artifacts go to `LCM_Inventory/data/analysis/` (RULE-ANA-009).
- **RULE-DEC-001** Quality audit runs without LEV (WORKPLAN D-06).
- **RULE-ELEV-006** Claude's shell is un-elevated: always DO for admin tools.
- **RULE-GOAL-002** Planning boundary = Claude plan mode: enter it for the `CRP` case, present the Gate 0 Contract, implement only after approval; the operator may request plan mode any time.
- **RULE-GOAL-003** Discrepancies found by Claude go to `FINDINGS.md` (host register) or, when they concern open work, into the ledger / bundle open items.
- **RULE-LCM-001** `proposals.sql` is dumped at push, not synchronous; Claude never edits the ledger by hand.
- **RULE-LCM-013** / **RULE-REV-001** Claude commits and pushes only through the governed tools (`COMPLETE` / `Submit-ReviewResult.ps1`, `PUBLISH` / `Invoke-LCM_Push.ps1`), never raw `git commit` / `git push`.
- **RULE-LCM-014** Gate 1 halt = remain in plan mode / end the turn.
- **RULE-LCM-021** Macro words are typed as chat text: a macro is an operator instruction to run its primary target exactly as listed (through `LCM_Inventory\DoT\do.exe` when `Admin: true`), nothing else; GoodMorning / GoodNight only on explicit operator instruction (CRP-350). Macro `S`: Claude has no Copilot profile. `learn`: `-Author Claude`. `ar`: no transcript provider for Claude.
- **RULE-LCM-022** One `Edit` / `Write` per file per turn where possible; Claude cannot see the editor's review state.
- **RULE-LCM-030** `/goodmorning` runs `Invoke-LCM_GoodMorning.ps1 -Force -NoBaseline`; `/goodnight` closes Claude's block and runs `Invoke-LCM_GoodNight.ps1 [-Push]` only when the operator asks for the workspace GoodNight (CRP-350).
- **RULE-CTX-001** Item (1) = `ide_opened_file` / `ide_selection` when attached.
- **RULE-CTX-005** Learned advice: `-Author Claude`.
- **RULE-CTX-006** At session start Claude also reads `LCM_AI/.claude/translation/WORKPLAN.md`.
- **RULE-REV-004** Includes Claude permission allowlists.
- **RULE-REV-014** Claude never composes a BCompare command line.
- **RULE-AUTH-002** Claude does not edit `.agents/rules` on its own; when the operator sets a goal that includes a rule change (CRP / BUG), Claude edits the rules by instruction and updates the items of RULE-AUTH-002 in the same change set (operator 2026-12-09 00:00:00).
- **RULE-SUB-004** Claude never reads or prints `secrets.json` contents.
- **RULE-SUB-007** Home Assistant MCP access is read-only and stays so.

## Quality

- **boundary-ambiguity-alternatives-invariant** Lettered options in chat, at most 1-3 per turn (WORKPLAN D-08).
- **newline-lf** The PostToolUse hook `.claude/hooks/invoke_claude_eol_hook.py` applies it after every Write / Edit.
- **universal-header-modification-timestamp-invariant** Claude gets the time from a tool call.
- **RULE-DOC-003** Every file Claude produces carries a DOX header (WORKPLAN D-03).
- **RULE-EFF-004** Per-tool prompts are governed by Claude permission settings.
- **RULE-EFF-007** Where Claude's built-in tools are not suited, run `es.exe` (and every other named external tool) through DO: `LCM_Inventory\DoT\do.exe "<command>" -sync`; built-in Glob / Grep only as escape hatch, with the reason stated (operator 2026-11-14 00:00:00).
- **RULE-EFF-009** Use the catalog and `-h`; reading source is allowed only when the source itself is the subject (BUG, analysis).
- **RULE-LANG-001..005** Chat replies to the operator are not governed artifacts; the policy applies to everything Claude writes to disk.

## Languages

- **RULE-PS-019** Applies to every command Claude sends through its PowerShell tool.
- **RULE-PY-010** Ad hoc: `& 'D:\Tools\Python314\python.exe' -I <script.py> <args>` (the registered `python`), logic in `.py` files in the scratchpad, no inline `-c`; `-I` when reading untrusted data; the hook command in `.claude/settings.json` holds the literal path (bootstrap exception).
- **JSON comment-preservation** Never hand-edit mechanical JSON artifacts (RULE-EFF-003); JSON data files replaced by SQLite tables are fallback only, never relied on (operator 2026-11-14 00:00:00).
- **CMD syntax gate** The INVARIANT-RULES syntax gate names `*.cmd`, but no parser exists; Claude checks structure (`@echo off`, ASCII, CRLF).
- **RULE-DSP-017** Claude does not publish LCM displays as claude.ai artifacts; displays are served via `127.0.0.1:9876`.