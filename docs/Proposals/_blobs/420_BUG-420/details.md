---
CRP-ID: BUG-420
column_name: details
title: "Sync-LcmCatalogMacros writes macro-definitions.md with CRLF line endings"
---
Found at the CRP-419 completion 2026-12-19: Sync-LcmCatalogMacros.ps1 joins the lines of macro-definitions.md with CRLF before writing, so every sync converts the rule file to CRLF (newline-lf policy, BUG-365: Markdown LF). The completion normalizes the file to LF before staging; the adapter hash taken after the sync no longer matched and the LCM_AI rule drift check refused the commit until the hash was taken again.
