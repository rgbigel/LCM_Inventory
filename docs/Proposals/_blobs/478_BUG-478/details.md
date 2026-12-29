---
CRP-ID: BUG-478
column_name: details
title: "BUG: GoodNight reports a refused commit for a repository with nothing to stage"
---
Operator 2026-12-29 (fix the GoodNight root commit). The root repository records SystemConfiguration as a nested repository; GoodNight committed the root before it, add -A staged nothing, git commit exited 1 and the warning said hook or git refused.
