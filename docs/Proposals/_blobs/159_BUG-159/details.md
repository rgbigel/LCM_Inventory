---
CRP-ID: BUG-159
column_name: details
title: "[BUG] CM Control Hub Command Execution Output Capture & Automatic Ledger Re-Query Refresh"
---
Fixes CM Control Hub console command execution so that: 1) Daemon returns synchronous stdout/stderr/exit code from executed tools (e.g. Invoke-ProposalAction.ps1), 2) Control Hub displays full structured output, target status reached, and diagnostics/problems in Response Feed, and 3) Control Hub automatically re-queries GET /proposals and refreshes the table, cards, and badges immediately upon command completion without requiring manual browser restarts.
