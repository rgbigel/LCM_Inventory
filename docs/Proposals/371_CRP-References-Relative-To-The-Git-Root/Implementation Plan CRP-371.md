# Implementation Plan: CRP-371 - References Relative To The Git Root

Module: docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Implementation Plan CRP-371.md  
Purpose: Concrete steps of CRP-371.  
Path: LCM_Inventory/docs/Proposals/371_CRP-References-Relative-To-The-Git-Root/Implementation Plan CRP-371.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8  
Status: In Progress  
Date: 2026-12-14 18:33:24

---

1. Widen `tools/Test-LcmGitRootPaths.py` to every repository below the root plus the root container files; exclusions `out/`, `.copilot/History/`, `testResults.xml`; documented `EXCEPTIONS`.
2. PowerShell (AST-based conversion): string literals -> root expression (`$PSScriptRoot` relative in the LCM core and HaSSD06 repositories, `$env:Git_Root` elsewhere; single-quoted values become concatenations, double-quoted strings get `$(...)`); comments -> root-relative text; manual: attribute arguments, single-quoted here-strings (Show-Rules HTML template gets a `{{GIT_ROOT_JS}}` placeholder), test fixture data root-relative.
3. Markdown / text: `file:///` links -> links relative to the document (between real locations); other mentions root-relative; bare root -> `Git_Repositories`.
4. Python (`_GIT_ROOT` from `__file__`), CMD (`%~dp0`), JS (root-relative DO commands), Go test (neutral sample root), JSON values root-relative, `.mcp.json` `${Git_Root}`; `Test-ExternalTools.ps1` resolves a root-relative coverage value.
5. T1 rule text in RULE-ENV-003 with adapter, quick reference, cross-reference, hashes; T3 readiness gate 3 fails on findings.
6. Prose "junction" -> "link" everywhere below the root (names, identifiers, data values and kind-specific statements stay).
7. Header pass (RULE-DOC-010, version gate): every changed file with a header gets one version increment per cycle (LCM core aligned to 10.8) and the current date; adapter Source lines follow the canonical rule versions.
8. Verify: check PASS, syntax of every changed file, version gate, drift, lifecycle, documentation audit, readiness, Pester, Go test.

Tools: one-off scratch scripts (`Convert-GitRootPathsPs.ps1`, `convert_gitroot_docs.py`, `reconvert_docs.py`, `realpath_links.py`, `convert_rest.py`, `prose_link.py`, `Convert-ProseLinkPs.ps1`, `bump_headers.py`, `sync_adapter_sources.py`; session scratchpad, not permanent tools).
