---
name: JsonRules
description: Authoritative rules for JSON data serialization, schemas, encoding, and formatting.
globs: "**/*.json"
paths: ["**/*.json"]
---
# File: JsonRules.md

Module: .agents/rules/JsonRules.md  
Purpose: Compact canonical rules of JsonRules (CRP-339); rationale: docs/Rules/JsonRules.md.  
Path: LCM_AI/.agents/rules/JsonRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.3  
Content-Since: 10.8.3  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **utf8-without-bom**, **newline-lf**, **indent-2** (2-space, e.g. `ConvertTo-Json -Depth 5`).
- **schema-declaration** Data files should declare `$schema` when applicable.
- **ascii-default** ASCII keys/identifiers; UTF-8 string values allowed.
- **deterministic-output** Key-ordered serialization (`[ordered]@{}`).
- **comment-preservation** `_comment`, `//`, `description`, `notes` survive every parse/serialize.
- Syntax gate: `ConvertFrom-Json`.
