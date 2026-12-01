---
CRP-ID: BUG-365
column_name: details
title: "Line Ending Convergence Across Workspace"
---
Line endings flip-flop: canonical rule newline-crlf says CRLF, operator Option B (2026-11-16, CRP-332 0a) says LF except *.cmd/*.bat, .gitattributes in 6 repos force eol=crlf, VS Code files.eol CRLF, Claude hook converts to CRLF. Fix: rule text to Option B, align all enforcers, one-time conversion of all text files under D:\Git_Repositories. Operator 2026-11-19: DO IT IMMEDIATELY, no gate.
