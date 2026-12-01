---
CRP-ID: BUG-370
column_name: details
title: "Claude EOL Hook Swallows Errors Without A Trace"
---
invoke_claude_eol_hook.py swallows every error (except: pass) and ignores status failed from repair_file; errors stay invisible. Fix: log every error and failed result to LCM_Inventory/logs/claude-eol-hook.log, still exit 0. Operator 2026-11-19: required for Gate 2 acceptance.
