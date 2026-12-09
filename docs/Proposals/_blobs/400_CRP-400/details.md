---
CRP-ID: CRP-400
column_name: details
title: "Repository version and LCM baseline reference rule"
---
Operator 2026-12-09 (from CRP-396): put the repository versioning convention into the relevant rule (memory is not stable enough). Convention: every component of a governed repository outside the LCM core carries the repository's own version (a new repository starts at 1.0.0); the LCM version is only referenced, and only in the main docs (README.md, docs/Requirements.md, docs/Architecture.md, docs/Implementation.md): Version: 1.0.0 (LCM Baseline: 10.8.4). Example HaSSD06_Inventory/docs/Architecture.md. Placement: new RULE-DOC-013 (operator decision 2026-11-19: new obligations get new rule IDs) plus a pointer in RULE-DOC-005.4, whose "DOX headers MUST reference the current active LCM baseline" was read as "carry the LCM version"; sync per RULE-AUTH-002.
