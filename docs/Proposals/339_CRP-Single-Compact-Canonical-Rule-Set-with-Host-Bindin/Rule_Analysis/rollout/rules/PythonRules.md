---
name: PythonRules
description: Authoritative workspace rules and invariants for Python scripting, clean formatting, AST compliance, and linter standards.
globs: "**/*.py"
paths: ["**/*.py"]
---
# File: PythonRules.md

Module: .agents/rules/PythonRules.md  
Purpose: Compact canonical rules of PythonRules (CRP-339); rationale: docs/Rules/PythonRules.md.  
Path: LCM_AI/.agents/rules/PythonRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.3  
Content-Since: 10.8.3  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **RULE-PY-001** No `f`-prefix on strings without placeholders (F541).
- **RULE-PY-002** Imports before any use of the imported module.
- **RULE-PY-003** No unused imports (F401). **RULE-PY-004** No unused local variables (F841).
- **RULE-PY-005** Windows CLI scripts call `sys.stdout.reconfigure(encoding='utf-8')` right after `import sys`.
- **RULE-PY-006** No unused exception variable names.
- **RULE-PY-007** Cross-repo paths resolved deterministically relative to `__file__`.
- **RULE-PY-009** 4 spaces per indentation level (PEP 8); takes precedence over the 2-space default (language deference).
- **RULE-PY-008** Generating HTML/JS/CSS/JSON/SQL/shell: double-brace escaping in f-strings, inject data via `json.dumps()`, string concatenation instead of JS template literals, validate emitted output before writing.
- **RULE-PY-010** Interpreter only from tools.db table `runtimes` (`Get-LcmRuntime.py`; PowerShell `Get-LcmRuntimePath`; trampolines carry the absolute path); never bare `python`/`py`/`python3`/`pyw`; `python-venv` only when its packages are needed.
- Gates: `flake8` zero `E9,F63,F7,F82,F401,F541,F841`; `py_compile` clean in `Test-RepoReadiness.ps1`.
