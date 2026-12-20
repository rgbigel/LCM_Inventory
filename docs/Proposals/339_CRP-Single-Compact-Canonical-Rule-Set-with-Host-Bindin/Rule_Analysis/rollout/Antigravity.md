# Host Binding: Antigravity

Module: .agents/hosts/Antigravity.md  
Purpose: Host mechanics of Antigravity (Gemini) for the canonical rules in `.agents/rules`, keyed by rule ID (CRP-339 target 4); referenced from `AGENTS.md`, never a rule file for another host.  
Path: LCM_AI/.agents/hosts/Antigravity.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Authoritative  
Date: 2026-12-20 15:47:23

---

## Loading

- Antigravity reads the canonical rules from `.agents/rules` (workspace root `.agents` -> `LCM_AI/.agents`):
  `globs: "*"` = always active; path-scoped files by `globs:` (workspace-relative `**/...` patterns). The key
  `paths:` is Claude Code's and is not meant for Antigravity; that Antigravity ignores it is checked in the operator's
  Gate 2 live test of CRP-339 (exit criterion 6).
- Entry point: root `AGENTS.md`. Rationale (non-normative): `LCM_AI/docs/Rules/<Policy>.md`.

## Rule Bindings

- **RULE-LCM-021** Antigravity bare-word macro syntax is primary; `@` is an alias.
- No further Antigravity-specific mechanics are recorded yet; entries are added here keyed by rule ID.