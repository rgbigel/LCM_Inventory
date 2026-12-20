# Rationale: LanguagePolicy

Module: docs/Rules/LanguagePolicy.md  
Purpose: Rationale, history and examples of LanguagePolicy (non-normative; the normative text is `.agents/rules/LanguagePolicy.md`, CRP-339).  
Path: LCM_AI/docs/Rules/LanguagePolicy.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/LanguagePolicy.md`, the rule file decides.

---

---
name: LanguagePolicy
description: Mandatory rule to enforce English language for all documentation, file names, code, and comments across all repositories.
globs: "*"
---
# File: LanguagePolicy.md

Module: LanguagePolicy  
Purpose: Authoritative rule enforcing English language usage across all workspace documentation, file names, and code.  
Path: .agents/rules/LanguagePolicy.md  
Authors: Rolf, LCM_AI Governance  
Version: 10.8.1  
Content-Since: 10.3.0  
Status: Authoritative Invariant Rule  
Date: 2026-12-19 20:30:54  

---

## 1. Core Language Rules

### LANGUAGE-POLICY-RULES
- **english-always** (`RULE-LANG-001`): Use English language always for all documentation, file names, code, comments, change proposals, and commit messages.
- **foreign-language-exception** (`RULE-LANG-002`): Non-English languages are permitted only when explicitly working on targeted foreign language localization or translation tasks.
- **english-filenames** (`RULE-LANG-003`): All file and directory names must use English, ASCII-only naming.
- **documentation-language** (`RULE-LANG-004`): All markdown (`.md`) documents, headers, and specifications must be written in English.
- **code-comments** (`RULE-LANG-005`): All source code comments and docstrings must be written in English.


