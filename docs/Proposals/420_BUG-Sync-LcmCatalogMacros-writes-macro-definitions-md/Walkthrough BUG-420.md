# Walkthrough: BUG-420 - Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings

Module: docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Walkthrough BUG-420.md
Purpose: Path taken and test evidence of BUG-420.
Path: LCM_Inventory/docs/Proposals/420_BUG-Sync-LcmCatalogMacros-writes-macro-definitions-md/Walkthrough BUG-420.md
Authors: Rolf, Claude
Version: 10.8.0
Status: Verified
Date: 2026-12-19 20:20:33

---

## 1. Path Taken

- Confirmed the cause stated after CRP-419: every write path of `Sync-LcmCatalogMacros.ps1` joined lines with
  CRLF (29 joins); Update and Retire also searched their old block with CRLF joins, so on an LF file they would have
  replaced nothing (the existing tests passed only because reading and writing were both CRLF).
- While verifying the live sync: the sync was not idempotent (one more empty line at the end per run); fixed in the
  same BUG (document ends with exactly one LF).

## 2. Test Evidence

| Check | Result |
|:---|:---|
| `Parser::ParseFile` script and test | 0 errors |
| `Sync-LcmCatalogMacros.Tests.ps1` | before 7/7 (no line-ending checks); after 10/10 (new: LF on every write incl. Update and Retire, Update in a CRLF file, repeated sync identical and no trailing empty line) |
| Unfixed version (`HEAD`) on an LF file, Add | CR left in the file: True; fixed version: False |
| Live sync of `macro-definitions.md` twice | no CR; second sync byte-identical; diff = 7 trailing empty lines removed |
| `lcm_rule_drift.py` after the hash update and after another sync | no drift |
