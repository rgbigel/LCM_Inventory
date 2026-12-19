# Specification: BUG-420

Module: docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Specification BUG-420.md  
Purpose: Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings  
Path: LCM_Inventory/docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Specification BUG-420.md  
Authors: Rolf, Claude  
Version: 10.8  
Status: In Review  
Date: 2026-12-19 20:18:37

```yaml
CRP-ID: BUG-420
Title: Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings
Scope: LCM_Inventory
Baseline-Version: 10.8
Author: Rolf, Claude
Date: 2026-12-19 20:18:37
Status: In Review
Plan-State: in_review
Progress-State: verification
Priority: 5
App-ID: None
```

---

## 1. Executive Summary & Intent
Found at the CRP-419 completion 2026-12-19: Sync-LcmCatalogMacros.ps1 joins the lines of macro-definitions.md with CRLF before writing, so every sync converts the rule file to CRLF (newline-lf policy, BUG-365: Markdown LF). The completion normalizes the file to LF before staging; the adapter hash taken after the sync no longer matched and the LCM_AI rule drift check refused the commit until the hash was taken again.

## 2. Gate 0 Contract

### Target State

`Sync-LcmCatalogMacros.ps1` writes `macro-definitions.md` with LF line endings on every sub-action (Sync, Add, Update,
Retire), finds its blocks also in a file that still has CRLF, and a repeated sync leaves the file unchanged.

### Invariants and Exit Criteria

- Managed and manual macros keep their content; the existing tests stay green.
- Exit: tests for LF on every write, Update in a CRLF file and a repeated sync; the unfixed version fails the LF
  condition; the live sync leaves no CR and keeps the rule drift check clean after a second sync.

### Explicit Non-Goals

- Other writers of rule files; the content of the managed section.

## 3. Found While Fixing

- The sync was not idempotent: the text after the managed section kept its trailing empty lines and every run added
  one more line at the end of the file (fixed here: the document ends with exactly one LF; the live rule file lost
  7 trailing empty lines once, `macro-definitions.md` 10.8.7).
