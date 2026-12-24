---
CRP-ID: BUG-447
column_name: details
title: "Readiness Check Walks Scratch Before Filtering It"
---
Publish of 2026-12-24 took 293 s for minimal changes; Test-GeneralReadiness.ps1 gates 2 and 3 list the whole repository recursively (about 71 s per listing, 49.9k files, 45k of them old Claude temp files in scratch) and only then drop scratch. Fix: list the files once and never enter excluded folders or links.
