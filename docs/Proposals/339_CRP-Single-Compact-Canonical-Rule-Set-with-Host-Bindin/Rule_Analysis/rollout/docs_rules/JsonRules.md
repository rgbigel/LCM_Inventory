# Rationale: JsonRules

Module: docs/Rules/JsonRules.md  
Purpose: Rationale, history and examples of JsonRules (non-normative; the normative text is `.agents/rules/JsonRules.md`, CRP-339).  
Path: LCM_AI/docs/Rules/JsonRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.0  
Status: Reference  
Date: 2026-12-20 15:45:06

> The text below is the canonical rule file as it stood before the compact rule set (CRP-339), kept unchanged: its rationale, history and examples stay reachable here (RULE-DOC-008 / RULE-DOC-009). Where it differs from `.agents/rules/JsonRules.md`, the rule file decides.

---

---
name: JsonRules
description: Authoritative rules for JSON data serialization, schemas, encoding, and formatting.
globs: "*.json"
---
# File: JsonRules.md

Module: JsonRules  
Purpose: Authoritative rules for JSON normalization, schema referencing, encoding, and indentation.  
Path: .agents/rules/JsonRules.md  
Authors: Rolf  
Version: 10.8.2  
Content-Since: 10.2.1  
Status: Authoritative Invariant Rule  
Date: 2026-12-19 20:30:54

---

## 1. Core JSON Invariants

### JSON-RULES
- **utf8-without-bom**: All JSON files must be encoded as UTF-8 without BOM.
- **indent-2**: JSON files must use clean 2-space indentation (e.g. `ConvertTo-Json -Depth 5`).
- **newline-lf**: JSON files end with LF (INVARIANT-RULES newline-lf, BUG-365).
- **schema-declaration**: JSON data files should include a `$schema` property referencing a valid draft schema when applicable.
- **ascii-default**: ASCII recommended for keys and identifiers; UTF-8 strings permitted for localized values.
- **deterministic-output**: Predictable, key-ordered serialization (`[ordered]@{ ... }`).
- **comment-preservation**: JSON comments or documentation properties (such as `_comment`, `//`, `description`, `notes`) are semantic assets. Parsing, modifying, or serializing JSON files MUST preserve all existing comment properties and documentation notes intact; stripping them during formatting or transformations is strictly forbidden.


