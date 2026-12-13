---
CRP-ID: CRP-405
column_name: details
title: "LCM method version is major.minor; patch digit per component within the release"
---
Operator 2026-12-13: the LCM method version is governed by its first two digits only (now 10.8). All parts of LCM_* share M.m; the patch digit is per component and may differ within M.m; individual changes (tools included) raise only the patch digit of the changed component until a new release. Exempt: scratch, administrative data, temporary tests and prototypes.
