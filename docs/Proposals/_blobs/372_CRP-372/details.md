---
CRP-ID: CRP-372
column_name: details
title: "Canonical Rule Hashes Over Normalized Content"
---
Operator 2026-11-19 accepted: CANONICAL_HASHES.md hashes the normalized content of the 21 canonical rule files (line endings and trailing spaces ignored), so formatting-only changes no longer trigger a re-hash and a log entry; only content changes do. Applies to the Check 0 of /goodmorning and to the re-hash step; one shared Python helper instead of inline hashing.
