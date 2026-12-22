---
CRP-ID: BUG-438
column_name: details
title: "BUG: PUBLISH skips a governed repository without a remote and still marks its item pushed"
---
PUBLISH 2026-12-22 moved CRP-434 to pushed although its SystemConfiguration commit 94e4069 is on no remote: SystemConfiguration has no Git remote (git remote -v empty) and was neither pushed, listed as held, nor given a new remote; the push summary names 7 repositories without it. Rules: PUBLISH pushes every repository ahead, a missing remote is created first (operator rule; CRP-406 revision 3), an item is pushed only when all its repositories are on the remote. Target: SystemConfiguration (and every governed repository without a remote) gets its private remote and is pushed, or the item is not moved to pushed.
