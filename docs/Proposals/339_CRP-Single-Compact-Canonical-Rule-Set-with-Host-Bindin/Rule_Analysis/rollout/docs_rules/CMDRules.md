# Rationale: CMDRules

Module: docs/Rules/CMDRules.md  
Purpose: Rationale, history and examples of CMDRules (non-normative; the normative text is `.agents/rules/CMDRules.md`, CRP-339).  
Path: LCM_AI/docs/Rules/CMDRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/CMDRules.md`, the rule file decides.

---

---
name: CMDRules
description: Authoritative rules for Windows Command Prompt (CMD/Batch) script generation and normalization.
globs: "*.cmd,*.bat"
---
# File: CMDRules.md

Module: CMDRules  
Purpose: Authoritative rules for CMD batch generation, echo control, error levels, and normalization.  
Path: .agents/rules/CMDRules.md  
Authors: Rolf  
Version: 10.8.1  
Content-Since: 7.0.0  
Status: Authoritative Invariant Rule  
Date: 2026-12-19 20:30:54

---

## 1. Core CMD & Batch Rules

### CMD-RULES
- **echo-control**: Always begin batch scripts with `@echo off`.
- **errorlevel-handling**: Always verify command outcomes using `if errorlevel 1` or `%ERRORLEVEL%` checks.
- **ascii-default**: CMD batch scripts must strictly use ASCII-only character sets.
- **newline-crlf**: All `*.cmd` and `*.bat` files must end with CRLF line endings.
- **deterministic-output**: Identical input $\rightarrow$ identical output.
- **indent-2**: 2-space indentation for logical blocks and parenthesized expressions.


