---
CRP-ID: BUG-455
column_name: details
title: "Completion fails when the origin repository has only excluded changes"
---
Complete-Review.ps1 counts the origin repository as changed on any git status output; with only excluded files and the item's code already committed, COMPLETE throws 'no committable changes' (seen with CRP-442, operator 2026-12-26, option A).
