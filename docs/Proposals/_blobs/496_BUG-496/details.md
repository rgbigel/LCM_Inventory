---
CRP-ID: BUG-496
column_name: details
title: "do.exe: start an inactive daemon and repeat the call; report a timeout as timeout, not unreachable"
---
Operator 2026-12-30: when the DO daemon is not active, do not circumvent by running locally; start the daemon and repeat the action. Observed 2026-12-30 13:17: do.exe -elevated -sync answered "unreachable (context deadline exceeded)" although the daemon (PID 9912) was online and had started the command (Set-ExtVolumeLabel); a repeat must therefore happen only when the daemon did not receive the call (connect failure), never after a timeout. src/do/client.go:130-151.
