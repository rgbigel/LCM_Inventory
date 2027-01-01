---
CRP-ID: BUG-526
column_name: details
title: "BUG: LCM version lines in the session files are not checked against version.json"
---
ACTIVE_SESSION.md and ACTIVE_CONTEXT.md still stated LCM 10.8 after version.json moved to 11.0; no tool checks these lines. Fix: GoodNight checks and corrects them before its checkpoint commit. New item because: Operator instruction 2027-01-01: register as own BUG and close it immediately.
