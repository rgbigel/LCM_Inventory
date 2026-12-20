---
name: GoRules
description: Automated code generation and refactoring rules for Go source files.
globs: "**/*.go"
paths: ["**/*.go"]
---
# File: GoRules.md

Module: .agents/rules/GoRules.md  
Purpose: Compact canonical rules of GoRules (CRP-339); rationale: docs/Rules/GoRules.md.  
Path: LCM_AI/.agents/rules/GoRules.md  
Authors: Rolf, Claude (Anthropic)  
Version: 10.8.2  
Content-Since: 10.8.2  
Status: Authoritative  
Date: 2026-12-20 15:45:06

---
- **GO-1 Header** Every `.go` file starts, before `package`, with the `/* === ... === */` block: FILE NAME, PACKAGE, DESCRIPTION, AUTHOR (`<author name>`), DATE CREATED, LAST MODIFIED, VERSION (`<MAJOR.MINOR.PATCH>`), GO VERSION (1.22+), ENCODING (UTF-8, no BOM), CHANGE LOG (`<YYYY-MM-DD> - <VERSION>: ...`).
- **GO-2.1 Errors** Never discard errors from I/O, OS, process or network calls; wrap with `fmt.Errorf("<context>: %w", err)`; never use results or defer cleanup before `err == nil`; no `panic()` outside package init.
- **GO-2.2 Resources** No `defer` inside loops; exit-time arguments in `defer func() { ... }()`.
- **GO-2.3 Memory/Types** Never `&item` of a range variable (use `&items[i]`); JSON arrays from `make([]T, 0)`; types with `sync.Mutex`/`RWMutex` use pointer receivers.
- **GO-2.4 Windows** Paths via `filepath.Join`; commands via `exec.CommandContext(ctx, name, args...)`; UTF-8 without BOM.
- **GO-2.5 Indentation** Hard tabs as enforced by `gofmt`; takes precedence over the 2-space default (language deference).
- Syntax gate (INVARIANT-RULES): `go vet` / `go build`.
