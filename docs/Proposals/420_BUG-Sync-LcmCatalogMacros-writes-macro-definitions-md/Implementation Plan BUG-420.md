# Implementation Plan: BUG-420 - Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings

Module: docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Implementation Plan BUG-420.md
Purpose: Concrete changes of BUG-420.
Path: LCM_Inventory/docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Implementation Plan BUG-420.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Implemented
Date: 2026-12-19 20:20:33

---

- `tools/Sync-LcmCatalogMacros.ps1` (10.8.2 -> 10.8.3; `$scriptVersion` aligned from 10.0.0): the 29 CRLF joins
  become LF; the file text is normalized to LF when read; Sync trims the text after the managed section and ends the
  document with exactly one LF.
- `tests/Sync-LcmCatalogMacros.Tests.ps1` (10.8.2): LF on every write, Update in a CRLF file, repeated sync.
- `LCM_AI/.agents/rules/macro-definitions.md` (10.8.7, effect of the fix: trailing empty lines removed), Claude
  adapter `macro-definitions.md` (10.8.10, cites 10.8.7), drift hashes.
- `docs/Implementation.md` (10.8.17): section 3.14 Catalog Macro Sync.
