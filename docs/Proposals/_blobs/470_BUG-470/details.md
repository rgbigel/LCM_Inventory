---
CRP-ID: BUG-470
column_name: details
title: "Review completion must ignore the git index"
---
After a failed commit the staged deletions made the next accept fail (CRP-458 / 468). Operator 2026-12-27: staging is a git aspect to be ignored; the disk rules.
