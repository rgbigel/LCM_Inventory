---
CRP-ID: BUG-502
column_name: details
title: "do: a timeout pauses and asks the operator; a timed-out sync call leaves no orphan processes"
---
Carried from BUG-496: when a sync command runs longer than -timeout, the daemon kills only its direct child; a grandchild keeps running and holds the answer back. Operator 2026-12-30 (general preference): on a timeout the wait is not stopped immediately; it pauses until the operator decides to wait no longer. Stopping then ends the whole process tree.
