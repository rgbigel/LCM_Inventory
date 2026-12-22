---
CRP-ID: BUG-433
column_name: details
title: "BUG: Daemon pages fail silently after a daemon restart (stale key, false help success)"
---
Operator 2026-12-22 (BUG-429 review): Tool Explorer, BCR item, Help shows nothing. Cause: the DO daemon makes a new key at every start (auth.go); a page opened before the restart (BUG-429 redeploy 12:3x) still sends the old key, so POST /execute is refused (DO log 13:40:17: 401 "browser request without a valid daemon key"). openToolHelp reports "Help opened" on any HTTP answer (no check of status), so the refusal is invisible. Target: a page that gets 401 from its daemon tells the operator to reload (or reloads its key); no page action reports success without a confirmed answer. Workaround: reload the page (F5).
