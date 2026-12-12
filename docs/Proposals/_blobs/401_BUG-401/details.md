---
CRP-ID: BUG-401
column_name: details
title: "Google Drive mirror diverges from the workspace after GoodNight"
---
Operator 2026-12-12 (Q1 A): the Google Drive mirror D:\GDrive\LCM must equal the workspace after every GoodNight; it does not.
Causes (measured 2026-12-12): (1) Sync-LCMResearchSnapshot.ps1 copies only and never deletes: 18,483 of 20,779 GDrive files (89 %) have no source (17,231 in LCM_Inventory\scratch); (2) scope limited to root files, .agents, docs, LCM_Inventory, LCM_Supervision, LCM_AI; (3) extension filter skips .py, .go, .cmd, .psd1, .sql, .html, .js; (4) Export-LCMRules.ps1 hard-codes 16 of 21 rule files and prints Version 10.0.0 (RULE-LCM-013 requires 21).
Constraint: foreign files written into GDrive (Gemini .gdoc, INBOX) must survive any orphan cleanup.
