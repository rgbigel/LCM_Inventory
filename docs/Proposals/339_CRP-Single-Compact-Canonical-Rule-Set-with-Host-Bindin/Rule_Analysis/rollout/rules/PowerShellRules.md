---
name: PowerShellRules
description: Authoritative governance rule mirror for PowerShellRules
globs: "**/*.ps1, **/*.psm1, **/*.psd1"
paths: ["**/*.ps1", "**/*.psm1", "**/*.psd1"]
---
# File: PowerShellRules.md

Module: .agents/rules/PowerShellRules.md  
Purpose: Compact canonical rules of PowerShellRules (CRP-339); rationale: docs/Rules/PowerShellRules.md.  
Path: LCM_AI/.agents/rules/PowerShellRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.4  
Content-Since: 10.8.4  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **ps7-exclusive**, **intermediate-parity** (= RULE-PS-019).
- **inline-single-quotes** (= RULE-PS-016), **colon-safe-interpolation** (= RULE-PS-003/015).
- **mandatory-ast-syntax-gate**, **zero-assumption-testing** (= RULE-PS-021).
- **ascii-default**, **utf8-without-bom**, **newline-lf**, **no-non-ascii-identifiers** (= INVARIANT-RULES).
- **no-backticks** Backticks forbidden.
- **no-posix-backslash-escapes** (= RULE-PS-022), **null-on-left-in-comparisons** (= RULE-PS-023), **no-implicit-confirmation** (= RULE-PS-024).
- **no-interpolated-calls** No method calls inside interpolated strings.
- **assign-$_-first** (= RULE-PS-006), **no-hidden-state** No hidden pipeline or implicit variable use, **deterministic-output**.
