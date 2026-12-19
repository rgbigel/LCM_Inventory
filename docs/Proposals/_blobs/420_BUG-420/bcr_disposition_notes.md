---
CRP-ID: BUG-420
column_name: bcr_disposition_notes
title: "Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings"
---
BUG-420: Sync-LcmCatalogMacros.ps1 writes macro-definitions.md with LF on every sub-action, reads CRLF files as LF and ends the document with one LF (repeated sync unchanged); Sync-LcmCatalogMacros 10.8.3, macro-definitions.md 10.8.7. With it, CRP-412 work in progress rides along (operator 2026-12-19): lcm_rule_drift.py Content-Since check and fill, tests, RULE-DOC-003 item 3 with adapter, cross-reference and root AGENTS.md.
